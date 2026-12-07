import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent


def run(cmd,cwd,name,env=None):
    with (OUT/name).open('w',encoding='utf-8') as log:
        proc=subprocess.run(cmd,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
    output=(OUT/name).read_text(encoding='utf-8')
    if proc.returncode:raise RuntimeError(output[-7000:])
    return output


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--browser',action='store_true')
    browser=parser.parse_args().browser
    result={}
    baseline=json.loads((OUT/'before.json').read_text(encoding='utf-8'))
    if browser:
        env={**os.environ,'DRAFT_UI_URL':'http://127.0.0.1:8367','DRAFT_UI_ARTIFACTS':'../reports/ban_pair_availability_20261127/browser'}
        log=run(['node','node_modules/@playwright/test/cli.js','test','ban-pairs.spec.ts','bot-role.spec.ts','draft.spec.ts','rank.spec.ts',
            '--output=../reports/ban_pair_availability_20261127/browser-results'],ROOT/'web','browser.log',env)
        result.update(browser='PASS',browser_tests=int(re.search(r'(\d+) passed',log).group(1)))
    else:
        run([sys.executable,str(OUT/'review.py'),'after'],ROOT,'review.log')
        after=json.loads((OUT/'after.json').read_text(encoding='utf-8'))
        assert baseline['sha256']==after['sha256']
        rows=[]
        for name,case in after['cases'].items():
            old=baseline['cases'][name]['ranking'];new=case['ranking']
            rows.append({'case':name,'top5_before':[r['champion'] for r in old[:5]],
                'top5_after':[r['champion'] for r in new[:5]],
                'ashe_before':next((r['contextual_score'] for r in old if r['champion']=='Ashe'),None),
                'ashe_after':next((r['contextual_score'] for r in new if r['champion']=='Ashe'),None)})
        (OUT/'comparison.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
        spec=importlib.util.spec_from_file_location('pick_review',ROOT/'reports/ap_bot_priority_20261127/review.py')
        pick_review=importlib.util.module_from_spec(spec);spec.loader.exec_module(pick_review)
        original=json.loads((ROOT/'reports/ap_bot_priority_20261127/before.json').read_text(encoding='utf-8'))
        assert pick_review.collect()['baseline']==original['baseline']
        log=run([sys.executable,'-m','unittest','discover','-s','tests','-v'],ROOT,'python_tests.log')
        run([shutil.which('npm') or 'npm','run','build'],ROOT/'web','build.log')
        result.update(python='PASS',python_tests=int(re.search(r'Ran (\d+) tests',log).group(1)),build='PASS',
            controlled_ban_states=8,pick_baseline_states=30,pick_ranking_scores_unchanged=True)
    current={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in baseline['sha256']}
    assert current==baseline['sha256']
    path=OUT/'checks.json';old=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    result={**old,**result,'unchanged_db_model_sha256':current}
    path.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
