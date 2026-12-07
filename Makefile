# GNU Make. Run in the project root; paths below are intentionally relative.
.DEFAULT_GOAL := help

ifeq ($(OS),Windows_NT)
VENV_PY := .venv/Scripts/python.exe
NPM := npm.cmd
else
VENV_PY := .venv/bin/python
NPM := npm
endif
BOOTSTRAP ?= python
export PYTHONUTF8 := 1
export PYTHONIOENCODING := utf-8
HOST ?= 127.0.0.1
PORT ?= 8000
TEST_PATTERN ?= test_*.py
QUERY ?= 4
LIMIT ?= 15
PLATFORMS ?= kr
MAX_REQUESTS ?= 600
MAX_MINUTES ?= 15
BLUE_TEAM ?= T1
RED_TEAM ?= Gen.G
REGION ?= WLDS
AS_OF ?= 2026-11-13
PATCH ?= 16.20
GAMES ?= 5
FIRST_PICKS ?= blue,red,blue,red,blue
SIM_OUTPUT ?= scratch/make-series
SNAPSHOT_DB ?= data/database/rank_manual_snapshot.db
SNAPSHOT_DIR ?= reports/rank_manual_snapshot

PIPE := src/01_data_pipeline
ML := src/06_machine_learning
REC := src/07_recommender

.PHONY: help setup venv install-python install-web build serve run api web-dev notebook +	test test-rank test-e2e check db-verify sync-pro import-pro collect-rank rank-export +	rank-freeze preprocess sql sql-export hypotheses figures analysis train train-draft +	train-snowball train-clusters evaluate-models evaluate-recommender simulate report

help:
	@echo Setup:       setup  venv  install-python  install-web
	@echo Application: run  build  serve  api  web-dev  notebook
	@echo Checks:      check  test  test-rank  test-e2e  db-verify
	@echo Collection:  sync-pro  import-pro  collect-rank  rank-export  rank-freeze
	@echo Analysis:    analysis  preprocess  sql  sql-export  hypotheses  figures
	@echo Models:      train  train-draft  train-snowball  train-clusters  evaluate-models
	@echo Draft:       simulate  evaluate-recommender  report
	@echo Examples:    make run PORT=8080   /   make sql QUERY=4 LIMIT=15
	@echo See README.md for requirements, outputs and browser-test setup.

setup: install-python install-web
venv: $(VENV_PY)

$(VENV_PY):
	"$(BOOTSTRAP)" -m venv .venv

install-python: venv
	"$(VENV_PY)" -m pip install -r requirements.txt -c requirements-runtime.lock.txt

install-web:
	$(NPM) --prefix web ci

build:
	$(NPM) --prefix web run build

run: build
	"$(VENV_PY)" -m uvicorn src.api.app:app --host "$(HOST)" --port "$(PORT)"

serve api:
	"$(VENV_PY)" -m uvicorn src.api.app:app --host "$(HOST)" --port "$(PORT)"

web-dev:
	$(NPM) --prefix web run dev

notebook:
	"$(VENV_PY)" -m jupyter notebook notebooks

test:
	"$(VENV_PY)" -m unittest discover -s tests -p "$(TEST_PATTERN)"

test-rank:
	"$(VENV_PY)" -m unittest discover -s tests -p "test_rank*.py"

# Playwright connects to an already running instance; override DRAFT_UI_URL if needed.
test-e2e: export DRAFT_UI_URL ?= http://$(HOST):$(PORT)
test-e2e:
	$(NPM) --prefix web run test:e2e

check: build test

db-verify:
	"$(VENV_PY)" $(PIPE)/load_esports_to_db.py --verify

sync-pro:
	"$(VENV_PY)" $(PIPE)/sync_google_drive.py

import-pro:
	"$(VENV_PY)" $(PIPE)/load_esports_to_db.py

collect-rank:
	"$(VENV_PY)" $(PIPE)/update_rank_evidence.py --platforms "$(PLATFORMS)" --max-requests "$(MAX_REQUESTS)" --max-minutes "$(MAX_MINUTES)"

rank-export:
	"$(VENV_PY)" $(PIPE)/update_rank_evidence.py --export-only

rank-freeze:
	"$(VENV_PY)" $(PIPE)/freeze_rank_evidence.py --backup "$(SNAPSHOT_DB)" --output "$(SNAPSHOT_DIR)"

preprocess:
	"$(VENV_PY)" src/02_preprocessing/cleaner.py

sql:
	"$(VENV_PY)" src/03_database_sql/execute_queries.py --query "$(QUERY)" --limit "$(LIMIT)"

sql-export:
	"$(VENV_PY)" src/03_database_sql/execute_queries.py --export

hypotheses:
	"$(VENV_PY)" src/04_hypothesis_testing/test_blue_side_advantage.py
	"$(VENV_PY)" src/04_hypothesis_testing/test_snowball_effect.py
	"$(VENV_PY)" src/04_hypothesis_testing/test_voidgrubs_vs_dragon.py

figures:
	"$(VENV_PY)" src/05_visualization/plot_eda_figures.py

analysis: preprocess sql-export hypotheses figures

train: train-draft train-snowball train-clusters
train-draft:
	"$(VENV_PY)" $(ML)/draft_model.py --train
train-snowball:
	"$(VENV_PY)" $(ML)/snowball_model.py --train
train-clusters:
	"$(VENV_PY)" $(ML)/cluster_archetypes.py --train

evaluate-models:
	"$(VENV_PY)" $(ML)/evaluate_models.py

evaluate-recommender:
	"$(VENV_PY)" $(REC)/evaluate_content_based.py
	"$(VENV_PY)" $(REC)/evaluate_recommender.py

simulate:
	"$(VENV_PY)" $(REC)/simulate_fearless_series.py --region "$(REGION)" --blue-team "$(BLUE_TEAM)" --red-team "$(RED_TEAM)" --as-of "$(AS_OF)" --patch "$(PATCH)" --games "$(GAMES)" --first-picks "$(FIRST_PICKS)" --ban-strategy contextual --output-dir "$(SIM_OUTPUT)"

# Recompute numerical evidence referenced by the final report.
report:
	"$(VENV_PY)" reports/draft_outcome/evaluate.py
	"$(VENV_PY)" reports/draft_outcome/response_trial.py
