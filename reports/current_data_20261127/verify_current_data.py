"""Local acceptance checks for the current-data revision; no training/network."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT),str(ROOT/'src'),str(ROOT/'src/06_machine_learning'),str(ROOT/'src/07_recommender')]
from draft_model import LolDraftPredictionSystem,load_pivoted_draft_data
from snowball_model import LolSnowballPredictionSystem,load_integrated_10min_dataset
from evaluate_models import verified_test
from matchup_evidence import MatchupExplanations


def main():
    before={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in [
        'data/database/lol_live_data.db','models/draft_model.pkl','models/snowball_model.pkl']}
    with (OUT/'python_tests.log').open('w',encoding='utf-8') as log:
        run=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,
            stdout=log,stderr=subprocess.STDOUT)
    log=(OUT/'python_tests.log').read_text(encoding='utf-8')
    assert run.returncode==0, log[-4000:]
    count=int(re.search(r'Ran (\d+) tests',log).group(1))
    with (OUT/'build.log').open('w',encoding='utf-8') as build_log:
        build=subprocess.run([shutil.which('npm') or 'npm','run','build'],cwd=ROOT/'web',
            stdout=build_log,stderr=subprocess.STDOUT)
    assert build.returncode==0, (OUT/'build.log').read_text(encoding='utf-8')
    result={'python_tests':count,'python_test_result':'PASS','web_build':'PASS',
        'browser_status':'pending','browser_tests':None,'models':{}}
    for name,cls,loader,target in [('draft',LolDraftPredictionSystem,load_pivoted_draft_data,'blue_win'),
                                   ('snowball',LolSnowballPredictionSystem,load_integrated_10min_dataset,'result')]:
        system=cls.load_model()
        frame,_,_=verified_test(system,loader(),target)
        result['models'][name]={'manifest_and_metrics':'PASS','test_rows':len(frame),'metrics':system.evaluation['test']}
    start=time.perf_counter()
    explanations=MatchupExplanations()
    result['rank_load_seconds']=round(time.perf_counter()-start,3)
    result['explanation_sources']=explanations.source_identity
    result['unknown_rank_games_excluded']=explanations.unknown_rank_games
    snapshot=ROOT/'reports/rank_snapshot_20261127'
    manifest=json.loads((snapshot/'manifest.json').read_text(encoding='utf-8'))
    assert all(hashlib.sha256((snapshot/p).read_bytes()).hexdigest()==digest
               for p,digest in manifest['files_sha256'].items())
    assert hashlib.sha256((ROOT/'data/database/ranked_evidence_report.db').read_bytes()).hexdigest()==manifest['private_db_sha256']
    result['snapshot_file_hashes']='PASS'
    with closing(sqlite3.connect((ROOT/'data/database/ranked_evidence_report.db').as_uri()+'?mode=ro',uri=True)) as conn:
        result['rank_games']=conn.execute('SELECT COUNT(DISTINCT match_id) FROM observations').fetchone()[0]
        result['rank_observations']=conn.execute('SELECT COUNT(*) FROM observations').fetchone()[0]
    assert result['rank_games']==manifest['games']==explanations.source_identity['rank_games']
    after={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in before}
    assert before==after, 'Canonical DB/model files were modified'
    result['unchanged_db_model_sha256']=after
    (OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
