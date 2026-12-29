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
output=root.parent/'output/pdf/Bao-cao-V23.pdf'
output.parent.mkdir(parents=True,exist_ok=True)
pdf=Canvas(str(output),pagesize=A4,pageCompression=1)
pdf.setTitle('Đối soát có bằng chứng và dự phòng thanh khoản | V23')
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
 txt(44,39,'ĐỒ ÁN   /   THANH KHOẢN     •     V23',9,green,'B')
 txt(W-44,39,section.upper(),9,gray,'B','right')
 box(44,52,W-88,1,line)
 txt(44,92,h,20,navy,'T')
 box(44,785,W-88,1,line)
 txt(44,805,'Mô phỏng   /   nhanlt2007/settlement-liquidity   /   study-v23',9,gray)
 pdf.linkURL('https://github.com/nhanlt2007/settlement-liquidity/tree/study-v23/v23',(40,H-811,364,H-790),relative=0)
 txt(W-44,805,f'{i:02}   /   05',9,green,'B','right')
def heading(y,s):txt(44,y,s,13,green,'B')
def note(y,s,h=61):
 box(44,y,507,h,pale);box(44,y,3,h,green)
 end=para(y+18,s,w=480,x=57,sz=10,lh=14)
 assert end<=y+h+9,(s,end-y)
def table(y,header,data,xs,dy=21,sz=9.2):
 for i,row in enumerate([header]+data):
  highlight=row[0] in ('V23','V23G','Gộp')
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
title(1,'Câu hỏi nghiên cứu','Hủy đơn theo cụm và chi phí dự phòng')
para(124,'Đối soát có bằng chứng và tối ưu dự phòng thanh khoản với dữ liệu báo trước không hoàn hảo. Hai đợt kiểm định độc lập trên 400 và 200 chuỗi mô phỏng.',sz=12,lh=17,color=gray)
for j,(v,label) in enumerate([('600','Chuỗi mới'),('675.200','Cửa sổ đợt một / mô hình'),('337.600','Cửa sổ đợt hai / mô hình')]):
 x=44+172*j;box(x,173,163,67,navy);txt(x+12,202,v,19,'#FFFFFF','B');txt(x+12,223,label,9,'#C8EDE7')
heading(278,'Mục tiêu')
para(300,'Giảm cả chi phí tuyệt đối và regret trung bình so với MSE gốc, đồng thời giữ tỷ lệ thiếu vốn dưới 5% trong mọi cửa sổ 30 ngày ở cả tám kịch bản. Mỗi kịch bản phải tự đạt cả ba điều kiện.')
heading(367,'Hình 1. Từ thông báo đến quyết định')
for i,(k,b,c) in enumerate([('01   TÍN HIỆU','Tối đa 12 đơn và 3 khoản chi báo trước','Giữ ô trống khi tin trễ. Dùng lịch sử đã chốt tới hôm qua.'),('02   DỰ BÁO','Phân phối hỗn hợp theo chế độ','Tính xác suất vượt vốn khi hủy theo cụm hoặc tăng chi.'),('03   CHỌN VỐN','Quy hoạch động Bellman','Chọn mức cơ sở hoặc mức bảo vệ khi đã thiếu gần đây.'),('04   CHỐT SỔ','Đối chiếu với nhu cầu thực tế','Cập nhật chi phí, regret và số ngày bảo vệ cho hôm sau.')]):
 y=381+61*i
 box(44,y,119,51,green if i!=3 else navy);txt(104,y+29,k,9,'#FFFFFF','B','center')
 box(163,y,388,51,'#F1F6F7');txt(176,y+20,b,10.6,navy,'B');txt(176,y+37,c,9.5,gray)
 if i<3:box(103,y+51,2,10,green)
heading(663,'Kết luận')
a=second['V23G','pooled']
passed=sum(int(second['V23G',c]['pass_all']) for c in names)
note(682,f"Đợt đầu, V23 giảm regret 1,01% nhưng chi phí tăng 1,46% và có 54 cửa sổ lỗi. Đợt hai, V23G đạt đủ ba mục tiêu ở {passed}/8 kịch bản. So với MSE cùng mẫu, regret thay đổi {delta(a['regret_change'])}, chi phí thay đổi {delta(a['cost_change'])}. Số cửa sổ lỗi là {a['failed']}.",71)
pdf.showPage()
title(2,'Phương pháp','Thiết kế và công thức kiểm định')
heading(130,'1   Dữ liệu và đối chứng')
para(152,'Khớp bảng quy hoạch động trên 320 chuỗi cũ, chọn chính sách trên 640 chuỗi gồm cả tập khớp. Chấm V23 trên seed 231001–231400. Sau khi phân tích lỗi, khóa riêng V23G và chấm trên seed 232001–232200. Hai mẫu kiểm định được báo cáo riêng.')
para(221,'Mỗi chuỗi có 720 ngày, mỗi ngày 96 giao dịch. Chấm 240 ngày cuối, trượt từng ngày, tổng cộng 211 cửa sổ mỗi chuỗi và kịch bản. MSE_INFO nhận thêm tin báo trước so với MSE. Cả hai dùng cận trên hiệu chuẩn thích nghi ACI.')
heading(294,'2   Dự báo xác suất thiếu vốn')
note(312,'Với từng mức dự phòng q, tính p(q) bằng tổng xác suất thiếu có điều kiện nhân với trọng số từng trạng thái. Khi hủy theo cụm, xét từ 0 tới 8 nhà bán đồng loạt hủy đơn.',55)
para(390,'Dùng lịch sử 360 ngày để nhận diện hủy cụm. Trong chế độ thường, suy ra xác suất sốc từ tin báo trễ hôm nay và sai số khoản chi đã chốt. V23 so sánh 16 cách chọn mức cơ sở. V23G dùng giá trị tiếp diễn của Bellman để so sánh trực tiếp 66 mức vốn mỗi ngày.')
heading(474,'3   Chi phí và regret')
note(490,'C(q,y) = q + 12 max(y − q, 0).   O(y) = min C(a,y) với a nguyên từ 0 tới 65.\nR(q,y) = [C(q,y) − O(y)] / max(1, O(y)).',54)
para(566,'Vốn q và nhu cầu y tính bằng triệu đồng. Tính R từng ngày trước khi lấy trung bình. MAE là trung bình |dự báo điểm − y|. Giá trị q có thể cao hơn dự báo điểm để hạn chế thiếu vốn.')
heading(636,'4   Phản hồi sau một lần thiếu vốn')
para(659,'Nếu y > q thì bảo vệ 29 ngày tiếp theo. Nếu đủ vốn thì giảm thời hạn còn lại một ngày, tối thiểu 0. Giải lùi trên 24 nhóm và 30 trạng thái bảo vệ. Phạt nội bộ cho thiếu lặp chỉ dùng để chọn hành động. Cửa sổ có hai ngày thiếu tương ứng 6,67% và bị đánh dấu lỗi.')
para(747,'Nguồn    v23/PROTOCOL.md   •   v23/CONFIRM.md   •   v23/model.py   •   v23/direct.py',sz=9,color=gray)
pdf.showPage()
for page,cohort,store,method,head in [(3,'test',stats,'V23','Đợt đầu và nguyên nhân vi phạm'),(4,'confirm',second,'V23G','Đợt xác nhận độc lập')]:
 title(page,method,head)
 heading(130,'Bảng 1. '+method+' so với MSE gốc trong từng kịch bản')
 data=[]
 for c,name in names.items():
  a=store[method,c]
  data.append([name,fmt(a['mae']),fmt(store['MSE',c]['cost']),fmt(a['cost']),delta(a['cost_change']),delta(a['regret_change']),a['failed'],'Có' if a['pass_all']=='1' else 'Không'])
 table(146,['Kịch bản','MAE','C MSE','C mới','Δ chi phí','Δ regret','Lỗi','Đạt'],data,[51,158,226,288,361,432,475,542],dy=21)
 para(358,'C là chi phí bình quân mỗi ngày. MAE và C có đơn vị triệu đồng. Giá trị âm thể hiện giảm. Cột Lỗi đếm cửa sổ có từ hai ngày thiếu. Cột Đạt yêu cầu đủ cả ba tiêu chí.',sz=10,lh=14,color=gray)
 heading(414,'Bảng 2. Tổng hợp trên cùng mẫu')
 methods=['MSE','MSE_INFO','V21','V22','V23','V23G' if page==4 else 'OPEN']
 table(430,['Mô hình','MAE','Bảo vệ','Regret','Chi phí','Thiếu ngày','Cửa sổ lỗi'],[
 [m,fmt(a['mae']),fmt(a['extra']) if m not in methods[:2] else 'N/A',fmt(a['regret'],4),fmt(a['cost']),pct(a['daily_violation']),fmt(a['failed'],0)] for m in methods for a in [store[m,'pooled']]],[51,158,225,298,373,457,542],dy=21)
 para(599,'Bảo vệ là phần vốn bổ sung bình quân trên mọi ngày. MSE và MSE_INFO không tách phần này. Các số liệu gộp giữ nguyên tám kịch bản của từng chuỗi.',sz=10,lh=14,color=gray)
 if page==3:
  heading(658,'Một chuỗi tạo ra 54 cửa sổ lỗi')
  note(676,'Seed 231293 thiếu ở ngày 81 và 93 trong các kịch bản chuẩn, sốc và mất tin. Ngày 93, vốn là 33 triệu đồng và nhu cầu là 33,03418 triệu. Mỗi kịch bản có 18 cửa sổ chứa cả hai lần thiếu, bắt đầu từ ngày 64 tới 81. Các ngày được đánh số từ 0.',79)
 else:
  heading(658,'Chênh lệch với MSE gốc trên 200 chuỗi mới')
  p={r['metric']:r for r in rows('confirm/paired.csv') if r['reference']=='MSE' and r['case']=='pooled'}
  def interval(k):
   r=p[k]
   return fmt(r['difference'],4)+' ['+fmt(r['low'],4)+' đến '+fmt(r['high'],4)+']'
  note(676,'Chênh lệch chi phí là '+interval('cost')+' triệu đồng/ngày. Chênh lệch regret là '+interval('regret')+'. Khoảng 95% dùng 10.000 lượt bootstrap theo chuỗi, giữ tám kịch bản cùng nhau. Chưa hiệu chỉnh nhiều so sánh.',79)
 pdf.showPage()
title(5,'Đánh giá và giới hạn','Dự báo đuôi và giới hạn bảo vệ')
heading(129,'Số lần vượt vốn ở cùng mức dự phòng gốc · Đợt một')
data=[r for r in rows('test/tails.csv') if r['case']=='pooled']
table(146,['Ngưỡng','Thực tế','MOMENT','V23','Sai lệch gốc','Sai lệch V23'],
 [[fmt(float(a['tau'])*100,3)+'%',fmt(a['observed'],0),fmt(a['expected'],1),fmt(b['expected'],1),fmt(a['gap'],1),fmt(b['gap'],1)] for a,b in zip(data[:9],data[9:])],[51,184,273,345,444,542],dy=20)
para(365,'Mỗi dự báo là tổng xác suất ở 768.000 ngày theo kịch bản. Sai lệch bằng dự báo trừ thực tế. Một mức vốn có thể ứng với nhiều ngưỡng nên không cộng các hàng.',sz=10,lh=14,color=gray)
heading(418,'Xác suất chính xác hơn có giúp tiết kiệm?')
para(442,'So với MOMENT, Brier giảm 0,0053% và log loss giảm 0,0937% trên chín ngưỡng. Trong kịch bản hủy cụm tại ngưỡng 0,1%, V23 dự báo 88,65 lần vượt so với 65,71 của MOMENT và 102 lần quan sát. Mức cải thiện chưa đủ để bù chi phí bảo vệ.')
para(511,'So với V22 trên cùng mẫu, V23 tăng 0,150 triệu đồng/ngày. Riêng phần bảo vệ bổ sung tăng từ 1,400 lên 1,495 triệu đồng/ngày. OPEN giảm cả chi phí và regret ở cả tám kịch bản, nhưng có 2.488 cửa sổ vi phạm.')
heading(591,'Giới hạn của 17 mức bảo vệ')
note(609,'Giữ nguyên vốn cơ sở V23 ở kịch bản nặng. Ngay cả khi biết nhu cầu để chọn mức rẻ nhất đủ vốn trong 17 mức bảo vệ, chi phí vẫn cao hơn MSE 0,081%. Đây là cận hồi cứu cho tập hành động cụ thể trên mẫu đầu, không phải giới hạn cho mọi chính sách.',74)
para(711,'Các cửa sổ liền nhau trùng 29 ngày. Dữ liệu mô phỏng và tham số theo thiết kế bộ sinh chưa xác nhận hiệu quả thực tế. Chỉ hai mốc MSE có cận ACI. Bảng đối soát, công thức và nhật ký quyết định nằm trong thư mục v23 trên GitHub.',sz=10,lh=14,color=gray)
pdf.showPage()
pdf.save()
