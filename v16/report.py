"""Offline V16 dashboard with fixed-decision cost attribution."""
from pathlib import Path
import sys
from v13.report import build
from v16.audit import METHODS


def extend(template,data):
    for case in data.values():
        assert {r['method'] for r in case['summary']}==set(METHODS)
    template = template.replace("'ECON'","'V15'").replace(
        "['MSE','MSE_INFO','__PRIMARY__']","['MSE','V15','__PRIMARY__']")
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
 el('driver').textContent='V16 so với MSE gốc · Vốn giữ '+signed(hold,3)
    +' triệu, phạt thiếu '+signed(dc-hold,3)+' triệu, tổng chi phí '+signed(dc,3)+' triệu đồng/ngày.';
 const all=Object.values(study).map(c=>c.summary.find(r=>r.method===config.primary));
 const n=all.reduce((s,r)=>s+Number(r.windows),0),errors=all.reduce((s,r)=>s+Number(r.failed),0);
 el('total').textContent='V16 · '+all.filter(r=>+r.pass_all).length+'/8 kịch bản đạt đủ ba tiêu chí · '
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
    template = template.replace('<section><h2 id="stateTitle">',"""<section>
<h2>Vốn tăng thêm sau một ngày thiếu</h2>
<p id="change"></p>
<div class="scroll"><table><thead><tr><th>Ngày sau lần thiếu</th><th>V15</th>
<th>FLAT</th><th>V16</th><th>V16 trừ FLAT</th><th>Ngày bảo vệ V16</th></tr></thead>
<tbody id="phases"></tbody></table></div>
<p>Triệu đồng trên mỗi ngày được bảo vệ. V15 và V16 có thể kích hoạt bảo vệ vào những ngày khác nhau.
FLAT dùng cùng dự báo và mức cơ sở với V16, giữ ngưỡng cố định.</p>
</section><section><h2 id="stateTitle">""")
    template = template.replace(" const grid=el('grid');","""
 const phaseTable=el('phases');phaseTable.replaceChildren();
 el('change').textContent='Trên toàn bộ ngày kiểm định, V16 thay đổi '
   +signed(v.extra-by('V15').extra,3)+' triệu đồng/ngày so với V15 và '
   +signed(v.extra-by('FLAT').extra,3)+' triệu đồng/ngày so với FLAT.';
 for(const [firstDay,lastDay] of [[1,10],[11,20],[21,29]]){
   const tr=phaseTable.insertRow();
   tr.insertCell().textContent=firstDay+'–'+lastDay;
   const averages=[];
   let count=0;
   for(const name of ['V15','FLAT','V16']){
     const active=data.states.filter(r=>r.method===name&&30-r.remaining>=firstDay&&30-r.remaining<=lastDay);
     count=active.reduce((n,r)=>n+Number(r.days),0);
     const avg=active.reduce((total,r)=>total+r.days*r.extra,0)/count;
     averages.push(avg);
     tr.insertCell().textContent=count?fmt(avg,3):'—';
   }
   const diff=averages[2]-averages[1],cell=tr.insertCell();
   cell.textContent=Number.isFinite(diff)?signed(diff,3):'—';
   cell.className=diff>0?'bad':'good';
   tr.insertCell().textContent=num(count);
 }
 const grid=el('grid');""")
    return template


def build_report(out):
    import csv
    import json
    with (out.parent/'confirm/summary.csv').open() as f:
        second = list(csv.DictReader(f))
    def enrich(template,data):
        template = extend(template,data)
        template = template.replace('Mô phỏng &nbsp;', 'Đợt 1 · Mô phỏng &nbsp;')
        template = template.replace('<section id="matrix">',"""<section id="second">
<h2>Đợt 2 · Kiểm định riêng trên 120 chuỗi mới</h2>
<p>V16G đặt thêm mức sàn khi có dấu hiệu hủy đơn theo nhóm.
Mỗi hàng dùng cùng dòng tiền với MSE gốc của đợt 2. Bảng này thay đổi theo kịch bản đã chọn.
Các biểu đồ và bản đồ cửa sổ bên dưới thuộc đợt 1.</p>
<div class="scroll"><table><thead><tr><th>Phương án</th><th>Regret</th><th>So với MSE</th>
<th>Triệu đồng/ngày</th><th>Chênh lệch</th><th>Cửa sổ lỗi</th><th>Cao nhất</th></tr></thead>
<tbody id="secondRows"></tbody></table></div>
<p id="secondTotal"></p></section>
<section id="matrix">""")
        template = template.replace(" const grid=el('grid');","""
 const second=__CONFIRM__,body=el('secondRows');body.replaceChildren();
 for(const r of second.filter(r=>r.case===key)){
   const tr=body.insertRow();
   for(const value of [r.method,fmt(r.regret,4),signed(100*r.regret_change,2)+'%',
      fmt(r.cost,3),signed(r.cost_delta,3),num(r.failed),fmt(100*r.worst_rate)+'%']){
      tr.insertCell().textContent=value;
   }
   tr.cells[5].className=+r.failed?'bad':'good';
 }
 const g=second.find(r=>r.case==='pooled'&&r.method==='V16G');
 const v2=second.find(r=>r.case==='pooled'&&r.method==='V16');
 el('secondTotal').textContent='Tổng 8 kịch bản · V16 có '+v2.failed+' cửa sổ lỗi, V16G có '
     +g.failed+' trên '+num(g.windows)+' cửa sổ. Chi phí V16G so với V16 thay đổi '
     +signed(g.cost-v2.cost,3)+' triệu đồng/ngày.';
 const grid=el('grid');""")
        return template.replace('__CONFIRM__',json.dumps(second,separators=(',',':')))
    build(out,version='V16',methods=list(METHODS),extend=enrich)


if __name__=='__main__':
    build_report(Path(sys.argv[1]))
