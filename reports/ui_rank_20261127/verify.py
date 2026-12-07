"""Acceptance checks for Rank UI; no collection, training, or DB mutations."""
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


def run(command,cwd,name,env=None):
    with (OUT/name).open('w',encoding='utf-8') as log:
        proc=subprocess.run(command,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
    if proc.returncode:
        raise RuntimeError((OUT/name).read_text(encoding='utf-8')[-7000:])
    return (OUT/name).read_text(encoding='utf-8')


def fingerprints():
    names=['data/database/lol_live_data.db','data/database/ranked_evidence_report.db',
           'models/draft_model.pkl','models/snowball_model.pkl']
    return {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in names}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--browser',action='store_true')
    parser.add_argument('--url',default='http://127.0.0.1:8367')
    args=parser.parse_args()
    path=OUT/'checks.json'
    result={}
    before=fingerprints()
    if args.browser:
        env={**os.environ,'DRAFT_UI_URL':args.url,'DRAFT_UI_ARTIFACTS':'../reports/ui_rank_20261127/browser'}
        output=run(['node','node_modules/@playwright/test/cli.js','test','rank.spec.ts','draft.spec.ts',
                    '--output=../reports/ui_rank_20261127/browser-results'],ROOT/'web','browser.log',env)
        result.update(browser='PASS',browser_tests=int(re.search(r'(\d+) passed',output).group(1)))
    else:
        output=run([sys.executable,'-m','unittest','discover','-s','tests','-v'],ROOT,'python_tests.log')
        result.update(python='PASS',python_tests=int(re.search(r'Ran (\d+) tests',output).group(1)))
        run([shutil.which('npm') or 'npm','run','build'],ROOT/'web','build.log')
        result['build']='PASS'
    after=fingerprints()
    assert before==after,'Canonical DB, Rank snapshot or model changed during checks'
    previous=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    result={**previous,**result,'unchanged_db_model_sha256':after}
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
