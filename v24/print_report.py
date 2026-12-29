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
output=root.parent/'output/pdf/Bao-cao-V24.pdf'
output.parent.mkdir(parents=True,exist_ok=True)
pdf=Canvas(str(output),pagesize=A4,pageCompression=1)
pdf.setTitle('Đối soát có bằng chứng và dự phòng thanh khoản | V24')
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
 txt(44,39,'ĐỒ ÁN   /   THANH KHOẢN     •     V24',9,green,'B')
 txt(W-44,39,section.upper(),9,gray,'B','right')
 box(44,52,W-88,1,line)
 txt(44,92,h,20,navy,'T')
 box(44,785,W-88,1,line)
 txt(44,805,'Mô phỏng   /   nhanlt2007/settlement-liquidity   /   study-v24',9,gray)
 pdf.linkURL('https://github.com/nhanlt2007/settlement-liquidity/tree/study-v24/v24',(40,H-811,364,H-790),relative=0)
 txt(W-44,805,f'{i:02}   /   05',9,green,'B','right')
def heading(y,s):txt(44,y,s,13,green,'B')
def note(y,s,h=61):
 box(44,y,507,h,pale);box(44,y,3,h,green)
 end=para(y+18,s,w=480,x=57,sz=10,lh=14)
 assert end<=y+h+9,(s,end-y)
def table(y,header,data,xs,dy=21,sz=9.2):
 for i,row in enumerate([header]+data):
  highlight=row[0] in ('V24','LADDER','Gộp')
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
a=get('V24')
passed=sum(int(get('V24',c)['pass_all']) for c in names)
title(1,'Kết quả chính','Dự phòng trên toàn bộ 66 mức vốn')
para(124,'Đối soát có bằng chứng và lựa chọn dự phòng thanh khoản khi đơn hàng có thể bị hủy, khoản chi biến động và chứng từ đến muộn.',sz=12,lh=17,color=gray)
for j,(v,label) in enumerate([('400','Chuỗi mô phỏng mới'),('675.200','Cửa sổ mỗi phương pháp'),(str(passed)+'/8','Kịch bản đạt cả ba tiêu chí')]):
 x=44+172*j;box(x,173,163,67,navy);txt(x+12,202,v,19,'#FFFFFF','B');txt(x+12,223,label,9,'#C8EDE7')
heading(275,'Tiêu chí đánh giá')
para(297,'Mỗi kịch bản phải giảm cả chi phí và regret trung bình so với MSE gốc, đồng thời giữ tỷ lệ ngày thiếu vốn dưới 5% ở từng cửa sổ 30 ngày. Mỗi cửa sổ chỉ được có tối đa một ngày thiếu vốn.')
heading(363,'Hình 1. Các bước ra quyết định')
for i,(k,b,c) in enumerate([('01   TÍN HIỆU','Tối đa 12 đơn và 3 khoản chi báo trước','Giữ ô trống khi tin trễ. Dùng lịch sử đã chốt tới hôm qua.'),('02   DỰ BÁO','Phân phối hỗn hợp của V23','Ước tính xác suất thiếu vốn ở từng mức từ 0 đến 65 triệu.'),('03   CHỌN VỐN','So sánh 66 phương án trong mọi trạng thái','Tính cả chi phí hiện tại và hệ quả của một lần thiếu vốn.'),('04   CHỐT SỔ','So sánh vốn dự phòng với nhu cầu thực tế','Khi thiếu vốn, kích hoạt lại 29 ngày bảo vệ tiếp theo.')]):
 y=379+61*i
 box(44,y,119,51,green if i!=3 else navy);txt(104,y+29,k,9,'#FFFFFF','B','center')
 box(163,y,388,51,'#F1F6F7');txt(176,y+20,b,10.6,navy,'B');txt(176,y+37,c,9.5,gray)
 if i<3:box(103,y+51,2,10,green)
heading(655,'Kết luận trên mẫu kiểm định')
note(676,f"V24 đạt {passed}/8 kịch bản. So với MSE gốc, regret thay đổi {delta(a['regret_change'])} và chi phí thay đổi {delta(a['cost_change'])}. Có {a['failed']} cửa sổ vượt ngưỡng. Tỷ lệ thiếu vốn cao nhất trong một cửa sổ là {pct(a['worst_rate'])}. Kết quả thực nghiệm chưa bảo đảm an toàn ngoài mẫu.",73)
pdf.showPage()
title(2,'Phương pháp','Quy hoạch động và kiểm định')
heading(130,'1   Dữ liệu và thiết kế')
para(152,'Dùng 400 chuỗi cũ để khớp mô hình và 600 chuỗi cũ gồm cả tập khớp để so sánh 112 cấu hình. Khóa chính sách trước khi đánh giá 400 chuỗi mới, seed 241001 đến 241400. Mỗi chuỗi có 720 ngày với 96 giao dịch mỗi ngày.')
para(218,'Chấm 240 ngày cuối, trượt từng ngày, 211 cửa sổ mỗi chuỗi. Mỗi kịch bản có 96.000 ngày và 84.400 cửa sổ. MSE_INFO nhận thêm thông báo sớm so với mạng MSE gốc. Cả hai có cận hiệu chuẩn ACI.')
heading(286,'2   Chi phí và regret chuẩn hóa')
note(304,'C(q,y) = q + 12 max(y − q, 0).   O(y) = min C(a,y) với a nguyên từ 0 tới 65.\nR(q,y) = [C(q,y) − O(y)] / max(1, O(y)).',54)
para(383,'Vốn q và nhu cầu y tính bằng triệu đồng. Tính regret từng ngày trước khi lấy trung bình. MAE là trung bình trị tuyệt đối của sai số dự báo điểm. Mức vốn dự phòng có thể khác dự báo điểm.')
heading(451,'3   Chọn mức vốn')
note(470,'Với từng q, tính 0,76 × E[C] + 5,52 × E[R] + giá thiếu × P(y > q). Chọn q có tổng nhỏ nhất. Nếu hòa, chọn mức vốn thấp hơn.',56)
para(550,'Giá thiếu là chênh lệch chi phí tiếp diễn giữa hai trạng thái sau ngày thiếu và ngày đủ vốn. Cộng 340.000 vào giá này nếu đã ở giai đoạn bảo vệ. Hệ số phạt nội bộ này chỉ dùng để chọn hành động.')
para(619,'Tính ngược 240 bước cho 24 nhóm và 30 trạng thái. Nội suy giá trị tương lai từ 122 nút giá. Khi ra quyết định, đánh giá trực tiếp 66 mức vốn dựa trên phân phối dự báo trong ngày. Đối chứng LADDER giữ cùng giá thiếu nhưng giới hạn phần bảo vệ ở 17 mức cũ.')
para(740,'Nguồn    v24/PROTOCOL.md   •   v24/model.py   •   v24/results/frozen.json',sz=9,color=gray)
pdf.showPage()
title(3,'Kiểm định','Kết quả trong tám kịch bản')
heading(130,'Bảng 1. V24 so với MSE gốc')
data=[]
for c,name in names.items():
 r=get('V24',c)
 data.append([name,fmt(r['mae']),fmt(get('MSE',c)['cost']),fmt(r['cost']),delta(r['cost_change']),delta(r['regret_change']),r['failed'],'Có' if r['pass_all']=='1' else 'Không'])
table(146,['Kịch bản','MAE','C MSE','C mới','Δ chi phí','Δ regret','Lỗi','Đạt'],data,[51,158,226,288,361,432,475,542])
para(355,'C là chi phí bình quân mỗi ngày. MAE và C có đơn vị triệu đồng. Số âm thể hiện mức giảm. Cột Lỗi đếm cửa sổ có từ hai ngày thiếu. Cột Đạt yêu cầu đủ cả ba tiêu chí.',sz=10,lh=14,color=gray)
heading(410,'Hình 2. Thay đổi tương đối so với MSE gốc')
for x,k,label in [(269,'regret_change','Regret'),(456,'cost_change','Chi phí')]:
 txt(x,443,label,10,navy,'B','center')
 box(x,455,1,255,gray)
 for i,(c,name) in enumerate(names.items()):
  y=463+i*32
  if x==269:txt(49,y+10,name,10)
  v=float(get('V24',c)[k])
  w=1150*v
  col=green if v<0 else orange
  box(x+min(0,w),y,abs(w),13,col)
  txt(x+w+(-4 if v<0 else 4),y+10,delta(v),9,col,'B','right' if v<0 else 'left')
para(741,'Mốc dọc là 0%. Xanh biểu thị giảm và cam biểu thị tăng. Hai biểu đồ dùng chung tỷ lệ.',sz=9.5,color=gray)
pdf.showPage()
title(4,'Phân tích quyết định','So sánh trên cùng 400 chuỗi')
heading(130,'Bảng 2. Kết quả gộp của 11 chính sách')
methods=['MSE','MSE_INFO','V22','V22G','V23','V23G','LADDER','V24','SAFE','LEAN','OPEN']
table(146,['Mô hình','MAE','Bảo vệ','Regret','Chi phí','Thiếu ngày','Cửa sổ lỗi'],[
 [m,fmt(r['mae']),fmt(r['extra']) if m not in methods[:2] else '—',fmt(r['regret'],4),fmt(r['cost']),pct(r['daily_violation']),fmt(r['failed'],0)] for m in methods for r in [get(m)]],[51,158,225,298,373,457,542],dy=20)
para(407,'Bảo vệ là vốn bổ sung bình quân trên mọi ngày. MSE và MSE_INFO không tách riêng phần này. Chỉ hai mốc này có cận dự báo ACI. Thiếu ngày là tỷ lệ thiếu trên 768.000 quan sát.',sz=10,lh=14,color=gray)
heading(470,'Bảng 3. V24 trừ từng đối chứng, khoảng 95%')
pairs={(r['reference'],r['metric']):r for r in rows('test/paired.csv') if r['case']=='pooled'}
def interval(m,k):
 r=pairs[m,k]
 return fmt(r['difference'],5)+'  ['+fmt(r['low'],5)+' đến '+fmt(r['high'],5)+']'
table(489,['Đối chứng','Chi phí (triệu đồng/ngày)','Regret chuẩn hóa'],
 [[m,interval(m,'cost'),interval(m,'regret')] for m in ['MSE','V23','V23G','LADDER']],[51,322,542],dy=21,sz=9)
para(618,'Lấy mẫu lại theo chuỗi 10.000 lần. Giữ tám kịch bản của mỗi chuỗi cùng nhau để bảo toàn phụ thuộc. Các khoảng phân vị chưa điều chỉnh cho nhiều phép so sánh.')
note(681,'LADDER dùng cùng dự báo, vốn cơ sở và giá thiếu như V24. Cả 121.804 ngày bảo vệ đều chọn cùng mức vốn. Tính lại 50.688.000 giá trị mục tiêu cho thấy mỗi quyết định V24 có một nghiệm tối ưu duy nhất trên lưới.',74)
pdf.showPage()
title(5,'Giới hạn và tái lập','Chi phí bảo vệ có thể giảm bao nhiêu?')
heading(130,'Bảng 4. Ngân sách để hòa chi phí với MSE gốc')
data=rows('test/bound.csv')
table(146,['Kịch bản','Bảo vệ V24','Ngân sách','Rủi ro V24','Cận rủi ro'],
 [[names[r['case']],*[fmt(r[k],4) for k in ['extra','budget_per_day','actual_risk','lower_risk']]] for r in data],
 [51,219,325,432,542],dy=20)
para(347,'Hai cột chi phí tính bằng triệu đồng/ngày. Hai cột rủi ro tính bằng tổng xác suất thiếu dự báo trong các ngày bảo vệ. Cận được tính hồi cứu, giữ nguyên vốn cơ sở và buộc mọi ngày bảo vệ đều đủ vốn.',sz=10,lh=14,color=gray)
heading(413,'Kịch bản nhiễu nặng')
note(431,'Để hòa chi phí với MSE, ngân sách bảo vệ chỉ còn 0,427 triệu đồng/ngày, so với 1,493 triệu của V24. Tổng xác suất thiếu dự báo trong các ngày bảo vệ có cận dưới 19,634 ở ngân sách này. Con số đó phụ thuộc mô hình và không phải số lần thiếu thực tế.',76)
heading(547,'Giới hạn và hướng tiếp theo')
para(572,'Các cửa sổ liền nhau trùng 29 ngày. Dữ liệu mô phỏng có cấu trúc và tham số đã biết. Kết quả không chứng minh an toàn vận hành. Mô hình dự báo đuôi của V23 được giữ nguyên. Cần kiểm định thêm bằng tin báo có thời điểm phát hành và xác nhận độc lập.')
para(656,'Đối soát riêng trên 115.200 giao dịch mỗi phép thử. Ở mức nền, F1 của REVIEW là 97,92%, tỷ lệ ABSTAIN là 3,53%. Cả 1.139 chứng từ thiếu đều bị chặn. Thử nghiệm này chưa đo tác động đầu cuối của lỗi trích xuất lên quyết định thanh khoản.')
para(750,'Nguồn    v24/results/test/bound.csv   •   v24/results/reconciliation.csv   •   v24/run.sh',sz=9,color=gray)
pdf.showPage()
pdf.save()
