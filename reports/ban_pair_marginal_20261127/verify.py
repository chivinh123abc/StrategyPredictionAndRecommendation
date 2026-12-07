"""Validate the adopted policy; compare behavior, not pro wins or causal uplift."""
import argparse
import importlib.util
import json
import os
import re
import shutil
import statistics
import subprocess
import sys

from review import ROOT,OUT,fingerprints


def run(cmd,cwd,name,env=None):
    with (OUT/name).open('w',encoding='utf-8') as log:
        p=subprocess.run(cmd,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
    text=(OUT/name).read_text(encoding='utf-8')
    if p.returncode:raise RuntimeError(text[-8000:])
    return text


def compare():
    before=json.loads((OUT/'v3_replayed.json').read_text(encoding='utf-8'))
    after=json.loads((OUT/'after.json').read_text(encoding='utf-8'))
    assert before['sha256']==after['sha256']==fingerprints()
    assert before['cases'].keys()==after['cases'].keys()
    rows=[]
    for key,b in before['cases'].items():
        a=after['cases'][key];assert a['scope']==b['scope']
        old=b['ranking'];new=a['ranking']
        if a['ashe_pool_score'] is not None:assert a['ashe_pool_score']==a['ashe_base_score']
        for r in new:
            assert abs(r['enemy_pool_loss']-r['enemy_base_loss']-r['enemy_pair_loss'])<1e-12
        rows.append({'case':key,'old_top5':[r['champion'] for r in old[:5]],'new_top5':[r['champion'] for r in new[:5]],
            'old_ashe':next((r for r in old if r['champion']=='Ashe'),None),
            'new_ashe':next((r for r in new if r['champion']=='Ashe'),None),
            'base_before':b['ashe_base_score'],'v3_pool_score':b['ashe_pool_score'],'v4_pool_score':a['ashe_pool_score'],
            'seconds_before':b['elapsed_seconds'],'seconds_after':a['elapsed_seconds']})
    result={'controlled_states':len(rows),'states_changed_top5':sum(r['old_top5']!=r['new_top5'] for r in rows),
        'median_seconds_v3':statistics.median(r['seconds_before'] for r in rows),
        'median_seconds_v4':statistics.median(r['seconds_after'] for r in rows),
        'limits':'Controlled sensitivity panel; caching and run load affect timing. No win-rate/holdout improvement claim.',
        'cases':rows}
    (OUT/'comparison.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--browser',action='store_true')
    args=parser.parse_args();result={}
    if args.browser:
        env={**os.environ,'DRAFT_UI_URL':'http://127.0.0.1:8367','DRAFT_UI_ARTIFACTS':'../reports/ban_pair_marginal_20261127/browser'}
        log=run(['node','node_modules/@playwright/test/cli.js','test','ban-pairs.spec.ts','bot-role.spec.ts','draft.spec.ts','rank.spec.ts',
            '--output=../reports/ban_pair_marginal_20261127/browser-results'],ROOT/'web','browser.log',env)
        result.update(browser='PASS',browser_tests=int(re.search(r'(\d+) passed',log).group(1)))
    else:
        log=run([sys.executable,'-m','unittest','discover','-s','tests','-v'],ROOT,'python_tests.log')
        run([shutil.which('npm') or 'npm','run','build'],ROOT/'web','build.log')
        spec=importlib.util.spec_from_file_location('pick_review',ROOT/'reports/ap_bot_priority_20261127/review.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        original=json.loads((ROOT/'reports/ap_bot_priority_20261127/before.json').read_text(encoding='utf-8'))
        assert module.collect()['baseline']==original['baseline']
        comparison=compare()
        result.update(python='PASS',python_tests=int(re.search(r'Ran (\d+) tests',log).group(1)),build='PASS',
            controlled_states=comparison['controlled_states'],pick_baseline_states=30,pick_rankings_and_scores_unchanged=True)
    baseline=json.loads((OUT/'before.json').read_text(encoding='utf-8'))
    assert baseline['sha256']==fingerprints()
    path=OUT/'checks.json';old=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    result={**old,**result,'unchanged_db_model_sha256':fingerprints()}
    path.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
