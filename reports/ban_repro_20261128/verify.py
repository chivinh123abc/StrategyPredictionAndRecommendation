import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

from replay import ROOT,OUT,hashes,replay


def run(cmd,cwd,name,env=None):
    with (OUT/name).open('w',encoding='utf-8') as log:
        p=subprocess.run(cmd,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
    output=(OUT/name).read_text(encoding='utf-8')
    if p.returncode:raise RuntimeError(output[-8000:])
    return output


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--browser',action='store_true')
    args=parser.parse_args();result={}
    baseline=json.loads((OUT/'before.json').read_text(encoding='utf-8'))
    if args.browser:
        env={**os.environ,'DRAFT_UI_URL':'http://127.0.0.1:8367','DRAFT_UI_ARTIFACTS':'../reports/ban_repro_20261128/browser'}
        log=run(['node','node_modules/@playwright/test/cli.js','test','ban-standalone.spec.ts','ban-pairs.spec.ts','bot-role.spec.ts','draft.spec.ts','rank.spec.ts',
            '--output=../reports/ban_repro_20261128/browser-results'],ROOT/'web','browser.log',env)
        result.update(browser='PASS',browser_tests=int(re.search(r'(\d+) passed',log).group(1)))
    else:
        log=run([sys.executable,'-m','unittest','discover','-s','tests','-v'],ROOT,'python_tests.log')
        run([shutil.which('npm') or 'npm','run','build'],ROOT/'web','build.log')
        after=replay()
        (OUT/'after.json').write_text(json.dumps(after,ensure_ascii=False,indent=2),encoding='utf-8')
        old=next(s for s in baseline['states'] if s['turn']==5)['recommendations']
        new=next(s for s in after['states'] if s['turn']==5)['recommendations']
        assert old[0]['champion']=='Ashe' and new[0]['champion']!='Ashe'
        old_ashe=next(r for r in old if r['champion']=='Ashe');new_ashe=next(r for r in new if r['champion']=='Ashe')
        assert old_ashe['ban_priority']==new_ashe['ban_priority']
        assert new_ashe['ban_evidence']['requires_review']
        spec=importlib.util.spec_from_file_location('pick_review',ROOT/'reports/ap_bot_priority_20261127/review.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        original=json.loads((ROOT/'reports/ap_bot_priority_20261127/before.json').read_text(encoding='utf-8'))
        assert module.collect()['baseline']==original['baseline']
        result.update(python='PASS',python_tests=int(re.search(r'Ran (\d+) tests',log).group(1)),build='PASS',
            replayed_turns=[1,3,5],new_turn5_top=new[0]['champion'],ashe_raw_score_unchanged=True,
            ashe_turn5_rank=next(i+1 for i,r in enumerate(new) if r['champion']=='Ashe'),
            pick_baseline_states=30,pick_rankings_and_scores_unchanged=True)
    assert baseline['sha256']==hashes()
    path=OUT/'checks.json';old=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    result={**old,**result,'unchanged_db_model_sha256':hashes()}
    path.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
