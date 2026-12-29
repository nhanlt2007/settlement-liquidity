"""Signed changes from the original MSE, with one common horizontal scale."""
import csv
import json
from pathlib import Path
import sys


def build(out):
    meta = json.loads((out/'manifest.json').read_text())
    primary = meta['primary']
    with (out/'summary.csv').open() as f:
        rows = {r['case']:r for r in csv.DictReader(f) if r['method']==primary}
    names = dict(clean='Sạch',mild='Nhiễu nhẹ',standard='Chuẩn',severe='Nhiễu nặng',
                 shift='Sốc tạm thời',merchant='Hủy theo nhà bán',outage='Mất tín hiệu',joint='Hủy cụm và mất tin')
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="456" viewBox="0 0 1000 456">',
             '<title>Thay đổi regret và chi phí của V21 so với MSE gốc</title>',
             '<rect width="1000" height="456" rx="16" fill="#f5f8f9"/>',
             '<g font-family="Arial, sans-serif" fill="#153441">']

    def label(x,y,s,align='start',size=15,weight=400):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{weight}">{s}</text>')

    label(24,35,'V21 so với MSE gốc',size=22,weight=700)
    label(24,61,f'Thay đổi tương đối của trung bình trên {len(meta["seeds"])} chuỗi. Thanh bên trái mốc 0 biểu thị mức giảm.')
    for origin,k,heading in [(425,'regret_change','Regret chuẩn hóa'),(810,'cost_change','Chi phí mỗi ngày')]:
        label(origin-50,96,heading,'middle',17,700)
        for x in (-8,-4,0,4):
            px = origin+22*x
            color = '#6d8791' if x==0 else '#d6e3e7'
            parts.append(f'<path d="M{px} 125 V440" stroke="{color}"/>')
            label(px,117,str(x)+'%','middle',13)
        for i,(c,name) in enumerate(names.items()):
            y = 146+i*39
            if k=='regret_change':
                label(24,y+5,name)
            v = 100*float(rows[c][k])
            x = origin+22*v
            color = '#00786b' if v<0 else '#bd4d24'
            parts.append(f'<rect x="{min(origin,x):.3f}" y="{y-9}" width="{abs(22*v):.3f}" height="18" fill="{color}"/>')
            label(x+(-6 if v<0 else 6),y+5,f'{v:+.2f}%'.replace('.',','),'end' if v<0 else 'start',14,700)
    parts.append('</g></svg>')
    (out/'changes.svg').write_text('\n'.join(parts).replace('V21',primary)+'\n')


if __name__=='__main__':
    build(Path(sys.argv[1]))
