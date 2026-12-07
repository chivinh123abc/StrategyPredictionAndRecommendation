"""Reuse frozen pick review without overwriting historical reports or rerunning tests."""
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
BASE=ROOT/'reports/ap_bot_priority_20261127'

if __name__=='__main__':
    spec=importlib.util.spec_from_file_location('pick_review',BASE/'review.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    original=json.loads((BASE/'before.json').read_text(encoding='utf-8'))
    after=module.collect()
    assert after['baseline']==original['baseline']
    assert after['db_sha256']==original['db_sha256']
    (OUT/'pick_regression.json').write_text(json.dumps({'states':len(after['baseline']),
        'rankings_and_scores_unchanged':True,'db_sha256':after['db_sha256']},indent=2),encoding='utf-8')
    print('PASS',len(after['baseline']),'frozen pick states: ranks and scores unchanged')
