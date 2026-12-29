"""Offline V15 dashboard with fixed-decision cost attribution."""
from pathlib import Path
import sys
from v13.report import build
from v15.audit import METHODS


def extend(template,data):
    for case in data.values():
        assert {r['method'] for r in case['summary']}==set(METHODS)
    template = template.replace("'ECON'","'SAFE'").replace(
        "['MSE','MSE_INFO','__PRIMARY__']","['MSE','SAFE','__PRIMARY__']")
    template = template.replace('<section id="matrix"><h2>Regret theo kịch bản</h2>',
        """<section id="matrix"><div class="line"><h2>Đối chiếu tám kịch bản</h2>
        <select id="measure" aria-label="Chỉ số so sánh">
        <option value="all">Đạt cả ba tiêu chí</option>
        <option value="regret">Thay đổi regret (%)</option>
        <option value="cost">Chênh lệch chi phí (triệu/ngày)</option>
        <option value="failed">Số cửa sổ lỗi</option></select></div>
        <p id="total"></p>""")
    template = template.replace('<p id="note"></p>', '<p id="driver"></p><p id="note"></p>')
    template = template.replace(" const grid=el('grid');","""
 const hold=v.reserve-m.reserve,dc=v.cost-m.cost;
 el('driver').textContent='V15 so với MSE gốc · Vốn giữ '+signed(hold,3)
    +' triệu, phạt thiếu '+signed(dc-hold,3)+' triệu, tổng chi phí '+signed(dc,3)+' triệu đồng/ngày.';
 const all=Object.values(study).map(c=>c.summary.find(r=>r.method===config.primary));
 const n=all.reduce((s,r)=>s+Number(r.windows),0),errors=all.reduce((s,r)=>s+Number(r.failed),0);
 el('total').textContent='V15 · '+all.filter(r=>+r.pass_all).length+'/8 kịch bản đạt đủ ba tiêu chí · '
    +num(n-errors)+'/'+num(n)+' cửa sổ đạt ngưỡng.';
 const grid=el('grid');""")
    template = template.replace("     b.textContent=fmt(r.regret,4);","""
     const ref=study[k].summary.find(row=>row.method==='MSE');
     const values={all:name==='MSE'?'Mốc':+r.pass_all?'Đạt':+r.failed?'Vượt 5%':'Chưa đạt',
                   cost:signed(r.cost-ref.cost,3),regret:signed((r.regret/ref.regret-1)*100,2)+'%',
                   failed:num(r.failed)};
     b.textContent=values[el('measure').value];""")
    template = template.replace("el('scenario').onchange=()",
        "el('measure').onchange=()=>render(el('method').value);el('scenario').onchange=()")
    return template


if __name__=='__main__':
    build(Path(sys.argv[1]),version='V15',methods=list(METHODS),extend=extend)
