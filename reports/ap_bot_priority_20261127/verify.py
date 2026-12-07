"""Compare frozen review baseline and validate UI/role changes without training."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
from review import collect


def run(cmd,cwd,name,env=None):
    with (OUT/name).open('w',encoding='utf-8') as log:
        proc=subprocess.run(cmd,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
    if proc.returncode:raise RuntimeError((OUT/name).read_text(encoding='utf-8')[-7000:])
    return (OUT/name).read_text(encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--browser',action='store_true')
    args=parser.parse_args();result={}
    protected=['data/database/lol_live_data.db','data/database/ranked_evidence_report.db','models/draft_model.pkl','models/snowball_model.pkl']
    before_hash={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in protected}
    if args.browser:
        env={**os.environ,'DRAFT_UI_URL':'http://127.0.0.1:8367','DRAFT_UI_ARTIFACTS':'../reports/ap_bot_priority_20261127/browser'}
        output=run(['node','node_modules/@playwright/test/cli.js','test','bot-role.spec.ts','draft.spec.ts','rank.spec.ts',
            '--output=../reports/ap_bot_priority_20261127/browser-results'],ROOT/'web','browser.log',env)
        result.update(browser='PASS',browser_tests=int(re.search(r'(\d+) passed',output).group(1)))
    else:
        original=json.loads((OUT/'before.json').read_text(encoding='utf-8'))
        after=collect()
        assert after['baseline']==original['baseline'],'Ranking changed: require a separate scored evaluation'
        assert after['db_sha256']==original['db_sha256']
        (OUT/'after.json').write_text(json.dumps(after,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
        result.update(baseline_states=len(after['baseline']),rankings_and_scores_unchanged=True)
        output=run([sys.executable,'-m','unittest','discover','-s','tests','-v'],ROOT,'python_tests.log')
        result.update(python='PASS',python_tests=int(re.search(r'Ran (\d+) tests',output).group(1)))
        run([shutil.which('npm') or 'npm','run','build'],ROOT/'web','build.log');result['build']='PASS'
    after_hash={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in protected}
    assert before_hash==after_hash
    path=OUT/'checks.json';old=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    result={**old,**result,'unchanged_db_model_sha256':after_hash}
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
