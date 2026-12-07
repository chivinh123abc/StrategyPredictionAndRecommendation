"""Check deliverable links and read back the generated Word report."""
import json
from pathlib import Path
import re
from docx import Document

ROOT=Path(__file__).resolve().parents[2]
files=['reports/current_data_20261127/REPORT.md','reports/final_report/BAO_CAO_CUOI_KY.md',
       'reports/rank_snapshot_20261127/ANALYSIS.md','docs/HOAN_THIEN_TREN_DU_LIEU_HIEN_CO.md']
missing=[];count=0
for name in files:
    path=ROOT/name
    for link in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
        if link.startswith(('https:','http:','#')):
            continue
        target=link.split('#')[0]
        count+=1
        if not (path.parent/target).exists():
            missing.append(dict(file=name,target=target))
doc=Document(ROOT/'reports/final_report/BAO_CAO_CUOI_KY_PTIT.docx')
text='\n'.join([p.text for p in doc.paragraphs]+[c.text for table in doc.tables for row in table.rows for c in row.cells])
required=['2,029','940','196 unit tests PASS','5 kịch bản Edge PASS','87.97','113/226']
absent=[s for s in required if s not in text]
stale=[s for s in ['975 trận','178 unit tests','nhanh hơn Đấu Giải trung bình -','ưu tiên cận dưới khoảng tin cậy'] if s in text]
result=dict(local_links=count,missing_links=missing,word_images=len(doc.inline_shapes),
            missing_word_markers=absent,stale_word_markers=stale)
Path(__file__).with_name('document_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
assert not missing and not absent and not stale
assert len(doc.inline_shapes)==14
