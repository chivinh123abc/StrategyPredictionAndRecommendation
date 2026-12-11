"""Chapter 4 comprehensive Machine Learning benchmark on clean LoL minute-10 data.

Uses the exact same group-safe chronological partition (split_groups) as snowball_model.py
so every Chapter 4 algorithm is compared fairly without data leakage:
  Part 1 — Classification (Predicting match win from minute-10 features):
    - Naive Bayes (GaussianNB)                        [Ch 4, Slides 27-32]
    - Decision Tree (criterion='entropy')             [Ch 4, Slides 58-61]
    - Support Vector Machine (Linear & RBF kernels)   [Ch 4, Slides 45-57]
    - BaggingClassifier                               [Ch 4, Slides 62-64]
    - RandomForestClassifier                          [Ch 4, Slides 65-67]
    - AdaBoostClassifier                              [Ch 4, Slides 71-73]
    - GradientBoostingClassifier                      [Ch 4, Slides 71-74]
    - StackingClassifier (NB + SVM + RF -> LogReg)    [Ch 4, Slides 68-70]
    - 5-fold GroupKFold Cross-Validation & GridSearchCV [Ch 4, Slides 9-10, 17-18]
    - Bias-Variance / Overfitting curve (max_depth 1..15) [Ch 4, Slides 11-16]
  Part 2 — Regression (Predicting match duration_min from minute-10 features):
    - Simple & Multiple Linear Regression             [Ch 4, Slides 33-38]
    - Polynomial Basis Function Regression (deg=2)    [Ch 4, Slides 39-41]
    - Ridge Regression (L2 regularization)            [Ch 4, Slides 42-43]
    - Lasso Regression (L1 regularization)            [Ch 4, Slides 42, 44]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.ensemble import (
    BaggingClassifier,
    RandomForestClassifier,
    AdaBoostClassifier,
    GradientBoostingClassifier,
    StackingClassifier,
)
from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge, Lasso
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GroupKFold, GridSearchCV, cross_val_score
from sklearn.metrics import accuracy_score, roc_auc_score, log_loss, f1_score, r2_score, mean_absolute_error, root_mean_squared_error

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "src" / "06_machine_learning")]
from analysis_data import DB_PATH, load_clean_tables, complete_10min
from snowball_model import load_integrated_10min_dataset, SnowballFeaturePipeline
from validation import split_groups, fingerprint

OUT_DIR = ROOT / "reports" / "course_coverage"
FIG_DIR = ROOT / "reports" / "figures"


def run_classification_benchmark() -> tuple[dict, pd.DataFrame]:
    df = load_integrated_10min_dataset(DB_PATH)
    parts, policies = split_groups(df, test_size=0.20)
    train_df = pd.concat([parts["train"], parts["calibration"]], ignore_index=True)
    val_df = parts["validation"].reset_index(drop=True)
    test_df = parts["test"].reset_index(drop=True)

    fe = SnowballFeaturePipeline()
    X_train = fe.fit_transform(train_df)
    X_val = fe.transform(val_df)
    X_test = fe.transform(test_df)
    y_train = train_df["result"].to_numpy(dtype=int)
    y_val = val_df["result"].to_numpy(dtype=int)
    y_test = test_df["result"].to_numpy(dtype=int)
    groups_train = train_df["gameid"].astype(str).to_numpy()

    # 1. GridSearchCV with 5-fold GroupKFold on Decision Tree & RBF SVM (Slides 10, 17-18, 54-56)
    gkf = GroupKFold(n_splits=5)
    dt_grid = GridSearchCV(
        DecisionTreeClassifier(criterion="entropy", random_state=42),
        param_grid={"max_depth": [2, 3, 4, 5, 6, 8]},
        cv=gkf, scoring="roc_auc", n_jobs=1,
    )
    dt_grid.fit(X_train, y_train, groups=groups_train)

    svm_grid = GridSearchCV(
        SVC(kernel="rbf", probability=True, random_state=42),
        param_grid={"C": [0.1, 1.0, 5.0]},
        cv=gkf, scoring="roc_auc", n_jobs=1,
    )
    svm_grid.fit(X_train, y_train, groups=groups_train)

    best_dt_depth = int(dt_grid.best_params_["max_depth"])
    best_svm_c = float(svm_grid.best_params_["C"])

    models = {
        "Naive Bayes (GaussianNB)": GaussianNB(),
        f"Decision Tree (Entropy, depth={best_dt_depth})": DecisionTreeClassifier(criterion="entropy", max_depth=best_dt_depth, random_state=42),
        "SVM (Linear, C=1.0)": SVC(kernel="linear", C=1.0, probability=True, random_state=42),
        f"SVM (RBF, C={best_svm_c})": SVC(kernel="rbf", C=best_svm_c, probability=True, random_state=42),
        "Bagging (DecisionTree)": BaggingClassifier(
            estimator=DecisionTreeClassifier(criterion="entropy", max_depth=5, random_state=42),
            n_estimators=50, random_state=42, n_jobs=1,
        ),
        "Random Forest (100 trees)": RandomForestClassifier(
            n_estimators=100, criterion="entropy", max_depth=6, random_state=42, n_jobs=1,
        ),
        "AdaBoost": AdaBoostClassifier(n_estimators=80, learning_rate=0.5, random_state=42),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=120, max_depth=3, learning_rate=0.05, random_state=42),
        "Stacking (NB + SVM + RF -> LogReg)": StackingClassifier(
            estimators=[
                ("nb", GaussianNB()),
                ("svm", SVC(kernel="rbf", C=best_svm_c, probability=True, random_state=42)),
                ("rf", RandomForestClassifier(n_estimators=80, max_depth=6, random_state=42, n_jobs=1)),
            ],
            final_estimator=LogisticRegression(max_iter=500),
            cv=3, n_jobs=1,
        ),
    }

    rows = []
    for name, clf in models.items():
        cv_auc = float(cross_val_score(clf, X_train, y_train, cv=gkf, groups=groups_train, scoring="roc_auc").mean())
        clf.fit(X_train, y_train)
        p_val = np.clip(clf.predict_proba(X_val)[:, 1], 1e-7, 1 - 1e-7)
        p_test = np.clip(clf.predict_proba(X_test)[:, 1], 1e-7, 1 - 1e-7)
        rows.append({
            "model": name,
            "cv5_roc_auc": round(cv_auc, 4),
            "val_accuracy": round(float(accuracy_score(y_val, p_val >= 0.5)), 4),
            "val_roc_auc": round(float(roc_auc_score(y_val, p_val)), 4),
            "test_accuracy": round(float(accuracy_score(y_test, p_test >= 0.5)), 4),
            "test_f1": round(float(f1_score(y_test, p_test >= 0.5)), 4),
            "test_roc_auc": round(float(roc_auc_score(y_test, p_test)), 4),
            "test_log_loss": round(float(log_loss(y_test, p_test)), 4),
        })

    # Reference existing XGBoost snowball model evaluation if present
    xgb_eval_path = ROOT / "models" / "snowball_model.evaluation.json"
    xgb_ref = None
    if xgb_eval_path.is_file():
        xgb_json = json.loads(xgb_eval_path.read_text(encoding="utf-8"))
        xgb_ref = {
            "model": "XGBoost CUDA (existing MR-07 reference)",
            "test_accuracy": round(float(xgb_json["test"]["accuracy"]), 4),
            "test_roc_auc": round(float(xgb_json["test"]["roc_auc"]), 4),
            "test_log_loss": round(float(xgb_json["test"]["log_loss"]), 4),
        }

    # 2. Bias-Variance / Overfitting curve (DecisionTree max_depth 1..15)
    depths = list(range(1, 16))
    tr_accs, val_accs, tr_aucs, val_aucs = [], [], [], []
    for d in depths:
        dt = DecisionTreeClassifier(criterion="entropy", max_depth=d, random_state=42).fit(X_train, y_train)
        tr_accs.append(float(accuracy_score(y_train, dt.predict(X_train))))
        val_accs.append(float(accuracy_score(y_val, dt.predict(X_val))))
        tr_aucs.append(float(roc_auc_score(y_train, dt.predict_proba(X_train)[:, 1])))
        val_aucs.append(float(roc_auc_score(y_val, dt.predict_proba(X_val)[:, 1])))

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8.2, 4.8), dpi=240)
    ax.plot(depths, tr_aucs, "-o", color="#2563eb", linewidth=2, label="Train ROC-AUC")
    ax.plot(depths, val_aucs, "-s", color="#dc2626", linewidth=2, label="Validation ROC-AUC")
    ax.axvline(best_dt_depth, color="#16a34a", linestyle="--", label=f"GridSearchCV best depth = {best_dt_depth}")
    ax.annotate("Vùng Underfitting\n(High Bias)", xy=(1.2, val_aucs[0]), xytext=(1.5, 0.65),
                arrowprops={"arrowstyle": "->", "color": "#475569"}, fontsize=8.5)
    ax.annotate("Vùng Overfitting\n(High Variance)", xy=(14, tr_aucs[-1]), xytext=(9.8, 0.88),
                arrowprops={"arrowstyle": "->", "color": "#475569"}, fontsize=8.5)
    ax.set(
        title="Đường cong Bias–Variance: Decision Tree (Entropy) theo độ sâu cây",
        xlabel="Độ sâu tối đa của cây (max_depth)",
        ylabel="ROC-AUC",
        xticks=depths,
    )
    ax.legend(frameon=True)
    ax.grid(True, alpha=0.35)
    fig.tight_layout()
    bv_fig = FIG_DIR / "fig_ch4_bias_variance.png"
    fig.savefig(bv_fig, dpi=240)
    plt.close(fig)

    res_df = pd.DataFrame(rows).sort_values("test_roc_auc", ascending=False).reset_index(drop=True)
    payload = {
        "data_fingerprint": fingerprint(df),
        "split_policy": policies,
        "train_rows": int(len(train_df)),
        "val_rows": int(len(val_df)),
        "test_rows": int(len(test_df)),
        "features": fe.feature_names,
        "gridsearch_cv5": {
            "decision_tree_best_max_depth": best_dt_depth,
            "decision_tree_best_cv_auc": round(float(dt_grid.best_score_), 4),
            "svm_rbf_best_C": best_svm_c,
            "svm_rbf_best_cv_auc": round(float(svm_grid.best_score_), 4),
        },
        "models": res_df.to_dict(orient="records"),
        "existing_xgboost_reference": xgb_ref,
        "bias_variance_curve": {
            "depths": depths,
            "train_roc_auc": [round(x, 4) for x in tr_aucs],
            "val_roc_auc": [round(x, 4) for x in val_aucs],
            "figure": str(bv_fig.relative_to(ROOT)).replace("\\", "/"),
        },
    }
    return payload, res_df


def run_regression_benchmark() -> tuple[dict, pd.DataFrame]:
    """Chapter 4 (Slides 33-44): Predict match duration_min from minute-10 economy/combat features."""
    _, matches, _ = load_clean_tables(DB_PATH)
    pro10 = complete_10min(matches)
    blue = pro10[pro10["side"] == "Blue"].copy()
    blue["duration_min"] = blue["gamelength"] / 60.0
    blue["abs_golddiffat10"] = blue["golddiffat10"].abs()
    blue["abs_xpdiffat10"] = blue["xpdiffat10"].abs()
    blue["abs_csdiffat10"] = blue["csdiffat10"].abs()
    blue["total_kills_10"] = blue["killsat10"] + blue["deathsat10"]

    feat_cols = ["abs_golddiffat10", "abs_xpdiffat10", "abs_csdiffat10", "total_kills_10", "golddiffat10", "xpdiffat10"]
    blue = blue.dropna(subset=feat_cols + ["duration_min", "date"]).sort_values(["date", "gameid"]).reset_index(drop=True)
    # Chronological 80/20 split by game date
    cut = int(len(blue) * 0.80)
    tr, te = blue.iloc[:cut], blue.iloc[cut:]
    X_tr, y_tr = tr[feat_cols].to_numpy(dtype=float), tr["duration_min"].to_numpy(dtype=float)
    X_te, y_te = te[feat_cols].to_numpy(dtype=float), te["duration_min"].to_numpy(dtype=float)

    regressors = {
        "Simple Linear Regression (|GoldDiff10|)": Pipeline([("sc", StandardScaler()), ("reg", LinearRegression())]),
        "Multiple Linear Regression (6 features)": Pipeline([("sc", StandardScaler()), ("reg", LinearRegression())]),
        "Polynomial Regression (degree=2)": Pipeline([("sc", StandardScaler()), ("poly", PolynomialFeatures(degree=2)), ("reg", LinearRegression())]),
        "Ridge Regression (L2, alpha=10.0, deg=2)": Pipeline([("sc", StandardScaler()), ("poly", PolynomialFeatures(degree=2)), ("reg", Ridge(alpha=10.0))]),
        "Lasso Regression (L1, alpha=0.15, deg=2)": Pipeline([("sc", StandardScaler()), ("poly", PolynomialFeatures(degree=2)), ("reg", Lasso(alpha=0.15, max_iter=5000))]),
    }

    rows = []
    lasso_zero_count = None
    lasso_total_terms = None
    for name, pipe in regressors.items():
        if name.startswith("Simple"):
            xtr, xte = X_tr[:, [0]], X_te[:, [0]]
        else:
            xtr, xte = X_tr, X_te
        pipe.fit(xtr, y_tr)
        pred_tr = pipe.predict(xtr)
        pred_te = pipe.predict(xte)
        if "Lasso" in name:
            coefs = pipe.named_steps["reg"].coef_
            lasso_zero_count = int(np.sum(np.abs(coefs) < 1e-8))
            lasso_total_terms = int(len(coefs))
        rows.append({
            "model": name,
            "train_r2": round(float(r2_score(y_tr, pred_tr)), 4),
            "test_r2": round(float(r2_score(y_te, pred_te)), 4),
            "test_rmse_min": round(float(root_mean_squared_error(y_te, pred_te)), 4),
            "test_mae_min": round(float(mean_absolute_error(y_te, pred_te)), 4),
        })

    # Baseline predicting training mean duration
    mean_pred = np.full_like(y_te, y_tr.mean())
    rows.append({
        "model": "Baseline (Mean Duration)",
        "train_r2": 0.0,
        "test_r2": round(float(r2_score(y_te, mean_pred)), 4),
        "test_rmse_min": round(float(root_mean_squared_error(y_te, mean_pred)), 4),
        "test_mae_min": round(float(mean_absolute_error(y_te, mean_pred)), 4),
    })

    reg_df = pd.DataFrame(rows)
    payload = {
        "target": "duration_min (Pro Blue-side unique games)",
        "features": feat_cols,
        "train_games": int(len(tr)),
        "test_games": int(len(te)),
        "lasso_zeroed_coefficients": lasso_zero_count,
        "lasso_total_coefficients": lasso_total_terms,
        "models": reg_df.to_dict(orient="records"),
        "limitation": "Minute-10 snowball explains part of game length variance, while late-game Baron/Elder fights remain unobserved at minute 10.",
    }
    return payload, reg_df


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clf_payload, clf_df = run_classification_benchmark()
    reg_payload, reg_df = run_regression_benchmark()
    clf_df.to_csv(OUT_DIR / "ch4_ml_classification.csv", index=False)
    reg_df.to_csv(OUT_DIR / "ch4_ml_regression.csv", index=False)
    full = {"classification_minute10": clf_payload, "regression_duration": reg_payload}
    (OUT_DIR / "ch4_ml_benchmark.json").write_text(json.dumps(full, indent=2, ensure_ascii=False), encoding="utf-8")
    print("=== CHAPTER 4 CLASSIFICATION (TEST SET) ===")
    print(clf_df.to_string(index=False))
    print("\n=== CHAPTER 4 REGRESSION: DURATION_MIN (TEST SET) ===")
    print(reg_df.to_string(index=False))


if __name__ == "__main__":
    main()
