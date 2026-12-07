"""Inventory explicit champion strings in runnable sources and notebook code cells."""
import ast
import json
from pathlib import Path
import re
import sys

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT/'src'))
from champion_profiles import catalog_data


def scan():
    catalog={k.casefold() for k in catalog_data()[1]}
    inventory={}
    for folder in ('src','web/src','notebooks','tests','web/e2e','scratch','reports'):
        files=[p for p in (ROOT/folder).rglob('*') if p.suffix in
               {'.py','.ts','.tsx','.sql','.ipynb'} and '__pycache__' not in p.parts]
        named={}
        for path in files:
            code=path.read_text(encoding='utf-8-sig')
            if path.suffix=='.py':
                values=[n.value for n in ast.walk(ast.parse(code)) if isinstance(n,ast.Constant)
                        and isinstance(n.value,str)]
            else:
                if path.suffix=='.ipynb':
                    code='\n'.join(''.join(c['source']) for c in json.loads(code)['cells'] if c['cell_type']=='code')
                values=re.findall(r"""['"]([^'"\n]+)['"]""",code)
            matches={t.strip().casefold() for v in values for t in v.split(',') if t.strip().casefold() in catalog}
            if matches:named[str(path.relative_to(ROOT))]=sorted(matches)
        inventory[folder]=dict(scanned=len(files),explicit_names=named)
    return inventory


if __name__=='__main__':
    inventory=scan()
    (OUT/'source_inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
    print({k:(v['scanned'],len(v['explicit_names'])) for k,v in inventory.items()})
