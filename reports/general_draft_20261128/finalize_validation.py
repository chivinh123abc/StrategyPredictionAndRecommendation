"""Collect actual test summaries and evidence artifacts without rerunning tests."""
import json
from pathlib import Path
import re

OUT=Path(__file__).resolve().parent

def read(name):
    data=(OUT/name).read_bytes()
    return data.decode('utf-16' if data.startswith(b'\xff\xfe') else 'utf-8',errors='replace')

if __name__=='__main__':
    unit=read('unittest_after_fix.log');browser=read('browser.log');targeted=read('targeted_after_fix.log')
    assert unit.strip().endswith('OK') and targeted.strip().endswith('OK')
    count=re.search(r'Ran (\d+) tests in ([\d.]+)s',unit)
    passed=re.search(r'(\d+) passed \(',browser)
    assert count and passed
    pick=json.loads(read('pick_regression.json'));checks=json.loads(read('checks.json'));live=json.loads(read('live.json'))
    assert pick['rankings_and_scores_unchanged'] and checks['status']=='PASS'
    output={'python_tests':int(count[1]),'python_status':'PASS','python_seconds':float(count[2]),
        'browser_tests':int(passed[1]),'browser_status':'PASS','targeted_trace_and_pool_regression':'PASS',
        'frozen_pick_states':pick['states'],'new_replay_check':checks,'live_port':live['port'],
        'live_ban_evidence_candidates':live['ban_evidence_candidates'],
        'runner_note':'PowerShell formats native stderr as NativeCommandError and returned wrapper exit 1, but unittest final result is OK. Targeted regressions additionally ran with a Python runner and real exit 0; the first real failed full run is preserved separately.'}
    (OUT/'validation.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
    print(json.dumps(output))
