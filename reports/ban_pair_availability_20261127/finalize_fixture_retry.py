"""Record targeted reruns after correcting a top-five assumption in test fixtures.

Initial full-suite logs are preserved. Normal future verification uses verify.py.
"""
import hashlib
import json
import os
import re
import shutil
import sys
from verify import ROOT,OUT,run


if __name__=='__main__':
    python_log=(OUT/'python_tests.log').read_text(encoding='utf-8')
    browser_log=(OUT/'browser.log').read_text(encoding='utf-8')
    assert 'FAILED (errors=1)' in python_log and 'ERROR: test_contextual_ban_public_advice_exposes_blocked_partner_and_retains_base' in python_log
    assert '1 failed' in browser_log and '12 passed' in browser_log and 'ban-pairs.spec.ts' in browser_log
    code="import sys,unittest; sys.path.insert(0,'tests'); s=unittest.defaultTestLoader.loadTestsFromName('test_ui_api.DraftApiTests.test_contextual_ban_public_advice_exposes_blocked_partner_and_retains_base'); r=unittest.TextTestRunner(verbosity=2).run(s); sys.exit(not r.wasSuccessful())"
    run([sys.executable,'-c',code],ROOT,'python_fixture_retry.log')
    env={**os.environ,'DRAFT_UI_URL':'http://127.0.0.1:8367','DRAFT_UI_ARTIFACTS':'../reports/ban_pair_availability_20261127/browser'}
    run(['node','node_modules/@playwright/test/cli.js','test','ban-pairs.spec.ts',
        '--output=../reports/ban_pair_availability_20261127/browser-retry-results'],ROOT/'web','browser_fixture_retry.log',env)
    run([shutil.which('npm') or 'npm','run','build'],ROOT/'web','build.log')
    # verify.py checked pick baseline before starting the initial full suite;
    # recompute here so final checks are self-contained after that fixture error.
    import importlib.util
    spec=importlib.util.spec_from_file_location('pick_review',ROOT/'reports/ap_bot_priority_20261127/review.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    original=json.loads((ROOT/'reports/ap_bot_priority_20261127/before.json').read_text(encoding='utf-8'))
    assert module.collect()['baseline']==original['baseline']
    before=json.loads((OUT/'before.json').read_text(encoding='utf-8'))
    after=json.loads((OUT/'after.json').read_text(encoding='utf-8'))
    current={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in before['sha256']}
    assert before['sha256']==after['sha256']==current
    checks={'python':'PASS_AFTER_TARGETED_FIXTURE_RETRY','python_tests':int(re.search(r'Ran (\d+) tests',python_log).group(1)),
        'python_initial_fixture_errors':1,'python_corrected_fixture_retry_passed':1,
        'browser':'PASS_AFTER_TARGETED_FIXTURE_RETRY','browser_tests':13,'browser_initial_fixture_failures':1,
        'browser_corrected_fixture_retry_passed':1,'build':'PASS','controlled_ban_states':8,'pick_baseline_states':30,
        'pick_ranking_scores_unchanged':True,'unchanged_db_model_sha256':current,
        'fixture_correction':'Ashe is not necessarily in top five after a partner ban; inspect the manually chosen ban from pre-action history instead.'}
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print(json.dumps(checks,indent=2))
