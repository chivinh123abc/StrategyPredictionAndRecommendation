"""Descriptive K-Means and PCA on team averages from a single versioned catalog."""
import argparse
import hashlib
import json
import pickle
from pathlib import Path
import sys

from matplotlib.figure import Figure
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'src'))
from analysis_data import DB_PATH, load_clean_tables
from champion_profiles import BASE_STATS, CATALOG_PATH, catalog_data, team_profile

MODEL_PATH = ROOT/'models/team_base_stats_kmeans.pkl'
FIGURES_DIR = ROOT/'reports/champion_scope'
ROLES = ('top','jng','mid','bot','sup')


def compute_team_composition_vector(top, jng, mid, bot, sup):
    profile = team_profile([top,jng,mid,bot,sup])
    if 'error' in profile:
        raise ValueError(profile['error'])
    return [profile['mean_base_stats'][key] for key in BASE_STATS]


def load_all_team_compositions(db_path=DB_PATH):
    _, _, players = load_clean_tables(db_path)
    rows = []
    for (game,side), group in players.groupby(['gameid','side']):
        if len(group)!=5 or set(group.position)!=set(ROLES):
            continue
        lineup = group.set_index('position').loc[list(ROLES),'champion'].tolist()
        profile = team_profile(lineup)
        if 'error' not in profile:
            rows.append(dict(gameid=game,side=side,**profile['mean_base_stats']))
    return pd.DataFrame(rows)


class DraftArchetypeClusteringSystem:
    def __init__(self,n_clusters=4):
        self.n_clusters=n_clusters

    def fit_and_evaluate(self):
        data=load_all_team_compositions()
        self.scaler=StandardScaler().fit(data[list(BASE_STATS)])
        x=self.scaler.transform(data[list(BASE_STATS)])
        self.pca=PCA(n_components=2).fit(x)
        diagnostics=[]
        with threadpool_limits(limits=1):
            for k in sorted(set(range(2,9)) | {self.n_clusters}):
                model=KMeans(n_clusters=k,n_init=10,random_state=42).fit(x)
                diagnostics.append(dict(k=k,inertia=model.inertia_,silhouette=silhouette_score(
                    x,model.labels_,sample_size=min(2000,len(x)),random_state=42)))
                if k==self.n_clusters:
                    self.kmeans=model
        FIGURES_DIR.mkdir(parents=True,exist_ok=True)
        summary=dict(teams=len(data),catalog_version=catalog_data()[0].version,features=BASE_STATS,
                     selected_k=self.n_clusters,diagnostics=diagnostics,
                     centers=self.scaler.inverse_transform(self.kmeans.cluster_centers_).tolist(),
                     explained_variance=self.pca.explained_variance_ratio_.tolist())
        (FIGURES_DIR/'clusters.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
        fig=Figure(figsize=(10,4))
        axes=fig.subplots(1,2)
        axes[0].plot([r['k'] for r in diagnostics],[r['silhouette'] for r in diagnostics],marker='o')
        axes[0].set(xlabel='Số cụm',ylabel='Silhouette')
        coords=self.pca.transform(x)
        axes[1].scatter(*coords.T,c=self.kmeans.labels_,s=8,alpha=.35,cmap='viridis')
        axes[1].set(xlabel='PC1',ylabel='PC2',title=f'{len(data):,} đội hình')
        fig.tight_layout()
        fig.savefig(FIGURES_DIR/'team_clusters.png',dpi=160)
        self.save_model()
        return summary

    def save_model(self,path=MODEL_PATH):
        payload=dict(scaler=self.scaler,kmeans=self.kmeans,pca=self.pca,features=BASE_STATS,
                     catalog_hash=hashlib.sha256(CATALOG_PATH.read_bytes()).hexdigest())
        Path(path).write_bytes(pickle.dumps(payload))

    @classmethod
    def load_model(cls,path=MODEL_PATH):
        payload=pickle.loads(Path(path).read_bytes())
        if payload.get('features')!=BASE_STATS or payload.get('catalog_hash')!=hashlib.sha256(CATALOG_PATH.read_bytes()).hexdigest():
            raise ValueError('Mô hình phân cụm dùng bộ đặc trưng hoặc phiên bản danh mục khác.')
        obj=cls(payload['kmeans'].n_clusters)
        obj.scaler,obj.kmeans,obj.pca=payload['scaler'],payload['kmeans'],payload['pca']
        return obj

    def predict_archetype(self,top,jng,mid,bot,sup):
        profile=team_profile([top,jng,mid,bot,sup])
        if 'error' in profile:
            return profile
        frame=pd.DataFrame([profile['mean_base_stats']],columns=list(BASE_STATS))
        label=int(self.kmeans.predict(self.scaler.transform(frame))[0])
        return dict(profile,cluster_id=label+1,archetype_name=f'Cụm thông số cơ bản {label+1}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--train',action='store_true')
    mode.add_argument('--predict',action='store_true')
    for role in ROLES:parser.add_argument('--'+role)
    args=parser.parse_args()
    if args.train:
        result=DraftArchetypeClusteringSystem().fit_and_evaluate()
    else:
        lineup=[getattr(args,r) for r in ROLES]
        if not all(lineup):parser.error('Cần cung cấp đủ năm vị trí.')
        result=DraftArchetypeClusteringSystem.load_model().predict_archetype(*lineup)
    print(json.dumps(result,ensure_ascii=False,indent=2))
