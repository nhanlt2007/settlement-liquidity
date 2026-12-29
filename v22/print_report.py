import csv
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
# Optional print build with ReportLab and Vietnamese-capable TrueType fonts.
import os
font_dir = Path(os.environ.get('REPORT_FONTS','/System/Library/Fonts/Supplemental'))
for k,f in [('A','Arial'),('B','Arial Bold'),('T','Georgia Bold')]:
 fonts.registerFont(TTFont(k,str(font_dir/(f+'.ttf'))))
root=Path(__file__).resolve().parent/'results'
def rows(f):
 with (root/f).open() as src:return list(csv.DictReader(src))
stats={(r['method'],r['case']):r for r in rows('test/summary.csv')}
def get(k,c='pooled'):return stats[k,c]
def fmt(n,p=3):return f'{float(n):,.{p}f}'.translate(str.maketrans('.,',',.'))
def pct(n):return fmt(float(n)*100,2)+'%'
def delta(n):return ('+' if float(n)>0 else '')+pct(n)
names=dict(clean='Sạch',mild='Nhẹ',standard='Chuẩn',severe='Nặng',shift='Sốc',merchant='Hủy cụm',outage='Mất tin',joint='Kết hợp')
W,H=A4
output=root.parent/'output/pdf/Bao-cao-V22.pdf'
output.parent.mkdir(parents=True,exist_ok=True)
pdf=Canvas(str(output),pagesize=A4,pageCompression=1)
pdf.setTitle('Đối soát có bằng chứng và dự phòng thanh khoản | V22')
pdf.setAuthor('Settlement Liquidity')
navy='#123448';green='#007666';orange='#AB4017';gray='#496373';line='#D5E1E2';pale='#EBF6F3'
def box(x,y,w,h,fill):
 pdf.setFillColor(HexColor(fill));pdf.rect(x,H-y-h,w,h,fill=1,stroke=0)
def txt(x,y,s,sz=10,color=navy,font='A',align='left'):
 pdf.setFillColor(HexColor(color));pdf.setFont(font,sz)
 {'left':pdf.drawString,'right':pdf.drawRightString,'center':pdf.drawCentredString}[align](x,H-y,str(s))
def para(y,s,w=505,x=45,sz=10.6,lh=15.4,color=navy):
 for l in simpleSplit(s,'A',sz,w):
  txt(x,y,l,sz,color);y+=lh
 return y
def title(i,section,h):
 box(0,0,W,6,green)
 txt(44,39,'ĐỒ ÁN   /   THANH KHOẢN     •     V22',9,green,'B')
 txt(W-44,39,section.upper(),9,gray,'B','right')
 box(44,52,W-88,1,line)
 txt(44,92,h,20,navy,'T')
 box(44,785,W-88,1,line)
 txt(44,805,'Mô phỏng   /   nhanlt2007/settlement-liquidity   /   study-v22',9,gray)
 pdf.linkURL('https://github.com/nhanlt2007/settlement-liquidity/tree/study-v22/v22',(40,H-811,364,H-790),relative=0)
 txt(W-44,805,f'{i:02}   /   05',9,green,'B','right')
def heading(y,s):txt(44,y,s,13,green,'B')
def note(y,s,h=61):
 box(44,y,507,h,pale);box(44,y,3,h,green)
 end=para(y+18,s,w=480,x=57,sz=10,lh=14)
 assert end<=y+h+9,(s,end-y)
def table(y,header,data,xs,dy=21,sz=9.2):
 for i,row in enumerate([header]+data):
  highlight=row[0] in ('V22','V22G','Gộp')
  box(44,y,507,dy,navy if i==0 else pale if highlight else '#F2F6F8' if i%2 else '#FFFFFF')
  end=0
  for j,(pos,val) in enumerate(zip(xs,row,strict=True)):
   font='B' if not i or highlight else 'A'
   width=fonts.stringWidth(str(val),font,sz)
   start=pos-width if j else pos
   assert start-end>2,(val,start,end,row)
   end=start+width
   txt(pos,y+.68*dy,val,sz,'#FFFFFF' if i==0 else navy,font,'right' if j else 'left')
  y+=dy
 return y
second={(r['method'],r['case']):r for r in rows('confirm/summary.csv')}
title(1,'Câu hỏi nghiên cứu','Xác suất đuôi và chi phí bảo vệ')
para(124,'Đối soát có bằng chứng và tối ưu dự phòng thanh khoản với dữ liệu báo trước không hoàn hảo. Hai đợt kiểm định độc lập, mỗi đợt 320 chuỗi mô phỏng.',sz=12,lh=17,color=gray)
for j,(v,label) in enumerate([('640','Chuỗi mới'),('540.160','Cửa sổ mỗi đợt và mô hình'),('2/8','Kịch bản V22G đạt cả ba')]):
 x=44+172*j;box(x,173,163,67,navy);txt(x+12,202,v,19,'#FFFFFF','B');txt(x+12,223,label,9,'#C8EDE7')
heading(278,'Mục tiêu')
para(300,'Giảm cả chi phí tuyệt đối và regret trung bình so với MSE gốc, đồng thời giữ tỷ lệ thiếu vốn dưới 5% trong mọi cửa sổ 30 ngày ở cả tám kịch bản. Mỗi kịch bản phải tự đạt cả ba điều kiện.')
heading(367,'Hình 1. Từ thông báo đến quyết định')
for i,(k,b,c) in enumerate([('01   TÍN HIỆU','Tối đa 12 đơn và 3 khoản chi báo trước','Giữ ô trống khi tin trễ. Dùng lịch sử đã chốt tới hôm qua.'),('02   DỰ BÁO','MOMENT và hiệu chỉnh xác suất đuôi','Ước lượng xác suất vượt từng mức vốn theo nhóm rủi ro.'),('03   CHỌN VỐN','Quy hoạch động Bellman','Chọn mức cơ sở hoặc mức bảo vệ khi đã thiếu gần đây.'),('04   CHỐT SỔ','Đối chiếu với nhu cầu thực tế','Cập nhật chi phí, regret và số ngày bảo vệ cho hôm sau.')]):
 y=381+61*i
 box(44,y,119,51,green if i!=3 else navy);txt(104,y+29,k,9,'#FFFFFF','B','center')
 box(163,y,388,51,'#F1F6F7');txt(176,y+20,b,10.6,navy,'B');txt(176,y+37,c,9.5,gray)
 if i<3:box(103,y+51,2,10,green)
heading(663,'Kết luận')
note(682,'Chưa đạt 8/8. V22 giảm chi phí bảo vệ bình quân so với V21 ở cả hai đợt, nhưng vẫn đắt hơn MSE. Đợt đầu có 5 cửa sổ lỗi. Trong đợt xác nhận, V22 và V22G đều qua mọi cửa sổ. Chỉ mẫu sạch và nhiễu nhẹ đạt đủ ba mục tiêu.',71)
pdf.showPage()
title(2,'Phương pháp','Thiết kế và công thức kiểm định')
heading(130,'1   Dữ liệu và đối chứng')
para(152,'Khớp mô hình trên 1.250 chuỗi cũ và chọn chính sách trên tổng cộng 1.550 chuỗi phát triển. Đợt đầu dùng seed 221001 đến 221320. Sau khi phân tích lỗi, khóa riêng V22G và chấm seed 222001 đến 222320. Không dùng kết quả đợt hai để chọn lại mô hình.')
para(221,'Mỗi chuỗi gồm 720 ngày với 96 giao dịch mỗi ngày. Chấm 240 ngày cuối, trượt từng ngày, không nối chuỗi. Mỗi kịch bản có 76.800 ngày và 67.520 cửa sổ. MSE_INFO nhận thêm thông báo sớm so với mạng MSE gốc. Cả hai đều có hiệu chuẩn ACI.')
heading(294,'2   Hiệu chỉnh xác suất đuôi')
note(312,'Với p là xác suất thiếu dự báo và b là hệ số của nhóm, giữ p khi p ≥ 0,05. Khi p < 0,05, dùng p mới = 0,05 × (p / 0,05) mũ (1 − b).',55)
para(390,'Ước lượng b từ tỷ số giữa số lần vượt quan sát và kỳ vọng tại chín ngưỡng. V22G giữ 65% hệ số ở nhóm hủy cụm và 25% ở nhóm khác. Đánh giá hai dự báo tại cùng mức vốn gốc. Điểm Brier là trung bình bình phương chênh lệch giữa xác suất và chỉ báo vượt vốn.')
heading(474,'3   Chi phí và regret')
note(490,'C(q,y) = q + 12 max(y − q, 0).   O(y) = min C(a,y) với a nguyên từ 0 tới 65.\nR(q,y) = [C(q,y) − O(y)] / max(1, O(y)).',54)
para(566,'Vốn q và nhu cầu y tính bằng triệu đồng. Tính R từng ngày trước khi lấy trung bình. MAE là trung bình |dự báo điểm − y|. Giá trị q có thể cao hơn dự báo điểm để hạn chế thiếu vốn.')
heading(636,'4   Phản hồi sau một lần thiếu vốn')
para(659,'Nếu y > q thì bảo vệ 29 ngày tiếp theo. Nếu đủ vốn thì giảm thời hạn còn lại một ngày, tối thiểu 0. Giải lùi trên 24 nhóm và 30 trạng thái bảo vệ. Phạt nội bộ cho thiếu lặp chỉ dùng để chọn hành động. Cửa sổ có hai ngày thiếu tương ứng 6,67% và bị đánh dấu lỗi.')
para(747,'Nguồn    v22/PROTOCOL.md   •   v22/CONFIRM.md   •   v22/model.py   •   v22/guard.py',sz=9,color=gray)
pdf.showPage()
for page,cohort,store,method,head in [(3,'test',stats,'V22','Đợt đầu và nguyên nhân vi phạm'),(4,'confirm',second,'V22G','Đợt xác nhận độc lập')]:
 title(page,method,head)
 heading(130,'Bảng 1. '+method+' so với MSE gốc trong từng kịch bản')
 data=[]
 for c,name in names.items():
  a=store[method,c]
  data.append([name,fmt(a['mae']),fmt(store['MSE',c]['cost']),fmt(a['cost']),delta(a['cost_change']),delta(a['regret_change']),a['failed'],'Có' if a['pass_all']=='1' else 'Không'])
 table(146,['Kịch bản','MAE','C MSE','C mới','Δ chi phí','Δ regret','Lỗi','Đạt'],data,[51,158,226,288,361,432,475,542],dy=21)
 para(358,'C là chi phí bình quân mỗi ngày. MAE và C có đơn vị triệu đồng. Giá trị âm thể hiện giảm. Cột Lỗi đếm cửa sổ có từ hai ngày thiếu. Cột Đạt yêu cầu đủ cả ba tiêu chí.',sz=10,lh=14,color=gray)
 heading(414,'Bảng 2. Tổng hợp trên cùng mẫu')
 methods=['MSE','MSE_INFO','V21','V22','V22G' if page==4 else 'ECON']
 table(430,['Mô hình','MAE','Bảo vệ','Regret','Chi phí','Thiếu ngày','Cửa sổ lỗi'],[
 [m,fmt(a['mae']),fmt(a['extra']) if m not in methods[:2] else 'N/A',fmt(a['regret'],4),fmt(a['cost']),pct(a['daily_violation']),fmt(a['failed'],0)] for m in methods for a in [store[m,'pooled']]],[51,158,225,298,373,457,542],dy=21)
 para(579,'Bảo vệ là phần vốn bổ sung bình quân trên mọi ngày. MSE và MSE_INFO không tách phần này. Các số liệu gộp giữ nguyên tám kịch bản của từng chuỗi.',sz=10,lh=14,color=gray)
 if page==3:
  heading(645,'Một cặp ngày thiếu tạo ra năm cửa sổ lỗi')
  note(662,'Ở seed 221051, kịch bản nhẹ, V22 thiếu vốn tại ngày 192 và 217. Ngày 217 còn 5 ngày bảo vệ, vốn giữ là 37 triệu trong khi nhu cầu là 37,629 triệu. Các cửa sổ bắt đầu từ ngày 188 đến 192 đều chứa cả hai lần thiếu. Bảy kịch bản khác đạt ngưỡng an toàn.',80)
 else:
  heading(645,'An toàn trên mẫu xác nhận, chi phí vẫn cao')
  note(662,'V22G giảm regret 1,48% và tăng chi phí 1,47% so với MSE. V22 cũng qua toàn bộ cửa sổ của đợt này, với chi phí thấp hơn V22G khoảng 152.507 đồng/ngày. Không thể quy toàn bộ kết quả an toàn cho thay đổi của V22G.',80)
 pdf.showPage()
title(5,'Đánh giá và giới hạn','Dự báo đuôi có tốt hơn không?')
heading(129,'Bảng 3. Số lần vượt vốn ở cùng mức dự phòng gốc')
pairs=[]
for name in ['test','confirm']:
 data=[r for r in rows(name+'/tails.csv') if r['case']=='pooled']
 pairs.append([(fmt(a['observed'],0),fmt(a['expected'],1),fmt(b['expected'],1)) for a,b in zip(data[:9],data[9:])])
table(146,['Ngưỡng','Thực 1','Gốc 1','V22','Thực 2','Gốc 2','V22G'],
 [[fmt(float(r['tau'])*100,3)+'%',*pairs[0][i],*pairs[1][i]] for i,r in enumerate(data[:9])],[51,168,243,310,388,465,542],dy=20)
para(368,'Mỗi cột dự báo là tổng xác suất ở 614.400 ngày theo kịch bản. Ngưỡng xác suất được chuyển thành mức vốn nguyên, nên nhiều ngưỡng có thể trùng mức vốn. Không cộng các hàng.',sz=10,lh=14,color=gray)
heading(423,'Độ bất định')
para(446,'Đợt hai, Brier giảm 0,00274% và log loss giảm 0,04456% so với MOMENT. Khoảng bootstrap 95% của cả hai chênh lệch đều chứa 0. Tại ngưỡng 0,1%, dự báo V22G gần thực tế hơn. Tại ngưỡng 0,01%, sai số số lần vượt lại lớn hơn.')
para(513,'Chênh lệch chi phí V22G trừ MSE là +0,479 triệu đồng/ngày, khoảng 95% từ +0,374 đến +0,582. Dùng 10.000 lượt lấy mẫu ghép cặp theo seed, giữ chung tám kịch bản của mỗi seed. Chưa điều chỉnh nhiều so sánh.')
heading(594,'Giới hạn và hướng nghiên cứu')
note(613,'V22 giảm số ngày phải bảo vệ. Mức bổ sung trong từng ngày được bảo vệ lại tăng so với V21. Ở kịch bản nặng, cả chi phí và regret đều tăng so với MSE. Hướng tiếp theo là mô hình hóa trực tiếp cụm hủy và phân phối các khoản điều chỉnh cuối ngày.',74)
para(716,'Các cửa sổ kề nhau trùng 29 ngày. Dữ liệu mô phỏng chưa xác nhận hiệu quả vận hành thực. Chỉ hai mốc MSE có cận conformal. Mã nguồn và nhật ký ngày nằm trong thư mục v22 trên GitHub.',sz=10,lh=14,color=gray)
pdf.showPage()
pdf.save()
