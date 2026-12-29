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
output=root.parent/'output/pdf/Bao-cao-V25.pdf'
output.parent.mkdir(parents=True,exist_ok=True)
pdf=Canvas(str(output),pagesize=A4,pageCompression=1)
pdf.setTitle('Đối soát có bằng chứng và dự phòng thanh khoản | V25')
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
 txt(44,39,'ĐỒ ÁN   /   THANH KHOẢN     •     V25',9,green,'B')
 txt(W-44,39,section.upper(),9,gray,'B','right')
 box(44,52,W-88,1,line)
 txt(44,92,h,20,navy,'T')
 box(44,785,W-88,1,line)
 txt(44,805,'Mô phỏng   /   nhanlt2007/settlement-liquidity   /   study-v25',9,gray)
 pdf.linkURL('https://github.com/nhanlt2007/settlement-liquidity',(40,H-811,364,H-790),relative=0)
 txt(W-44,805,f'{i:02}   /   05',9,green,'B','right')
def heading(y,s):txt(44,y,s,13,green,'B')
def note(y,s,h=61):
 box(44,y,507,h,pale);box(44,y,3,h,green)
 end=para(y+18,s,w=480,x=57,sz=10,lh=14)
 assert end<=y+h+9,(s,end-y)
def table(y,header,data,xs,dy=21,sz=9.2):
 for i,row in enumerate([header]+data):
  highlight=row[0] in ('V25','V24 LEAN','Gộp')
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
a=get('V25')
def model_label(k):return {'V24_LEAN':'V24 LEAN','MSE':'MSE gốc'}.get(k,k)
title(1,'Kết luận nghiên cứu','Xác nhận sớm và chi phí dự phòng')
para(124,'V25 thử giảm vốn dự phòng theo độ tin cậy và thời điểm xác nhận. Kiểm định độc lập trên 400 chuỗi mô phỏng, mỗi chuỗi gồm 720 ngày.',sz=12,lh=17,color=gray)
for j,(v,k) in enumerate([('1/8','Kịch bản đạt cả ba mục tiêu'),('0 / 675.200','Cửa sổ V25 vượt ngưỡng'),('+3,18%','Chi phí khi nhiễu nặng')]):
 x=44+172*j;box(x,175,163,65,navy);txt(x+12,203,v,18,'#FFFFFF','B');txt(x+12,223,k,9,'#C8EDE7')
heading(277,'Bảng 1. Đối chứng trên cùng mẫu')
data=[]
for r in rows('test/comparison.csv'):
 data.append([model_label(r['method']),fmt(r['mae']),fmt(r['regret'],4),delta(r['regret_change']),delta(r['cost_change']),fmt(r['cost']),fmt(r['failed'],0)+' / 675.200',r['passed']+'/8'])
table(295,['Phương pháp','MAE','Regret','Δ regret','Δ chi phí','C/ngày','Cửa sổ lỗi','Đạt'],data,[50,153,208,268,327,385,502,544],dy=25,sz=8.5)
para(444,'MAE và chi phí C tính bằng triệu đồng. Các cột Δ dùng MSE gốc làm mốc. So sánh nghiêm ngặt với chính mình cho MSE gốc 0/8. Một kịch bản đạt khi chi phí và regret trung bình đều giảm và mọi cửa sổ có tối đa một ngày thiếu.',sz=10,lh=14,color=gray)
heading(517,'Quyết định dừng')
note(536,'Chỉ kịch bản sạch đạt đủ ba điều kiện. Chi phí V25 tăng 1,74% và regret giảm 1,02% so với MSE gốc. Cả hai điều kiện dừng đều kích hoạt. Kết thúc dự án ở V25, giữ nguyên cấu hình đã khóa và công bố cả các kết quả bất lợi.',74)
heading(649,'Lựa chọn trong phạm vi mô phỏng')
para(674,'V24 LEAN có chi phí và regret thấp nhất trong các chính sách không có cửa sổ lỗi. V25 tốn thêm khoảng 49.065 đồng/ngày và có regret cao hơn 0,01531 so với V24 LEAN. Cả hai đều có tối đa 1/30 ngày thiếu trong từng cửa sổ.')
pdf.showPage()
title(2,'Phương pháp','Từ tín hiệu đến quyết định')
heading(128,'Hình 1. Thông tin sẵn có tại thời điểm chọn vốn')
for i,(k,b,c) in enumerate([('01   DỮ LIỆU','Tối đa 12 đơn hàng và 3 khoản chi báo trước','Giữ nguyên dòng tiền và mặt nạ trễ của bộ sinh V13.'),('02   TÍN HIỆU','Độ tin cậy, giờ xác nhận đơn và trạng thái chi','Dùng 60 ngày đã chốt. Tin sau giờ quyết định không có điểm.'),('03   XÁC SUẤT','Hiệu chỉnh log odds từ phân phối hỗn hợp V23','Khớp 240 chuỗi cũ, chọn trong 216 cấu hình trên 160 chuỗi khác.'),('04   DỰ PHÒNG','Giảm thử một triệu đồng nếu điểm đạt 0,88','Kiểm tra ngưỡng trước khi nâng vốn. Bảo vệ 29 ngày sau lần thiếu.')]):
 y=146+63*i
 box(44,y,119,53,green if i!=3 else navy);txt(104,y+30,k,9,'#FFFFFF','B','center')
 box(163,y,388,53,'#F1F6F7');txt(176,y+21,b,10.5,navy,'B');txt(176,y+38,c,9.5,gray)
 if i<3:box(103,y+53,2,10,green)
heading(432,'Ngưỡng rủi ro')
para(453,'Giữ vốn cơ sở LEAN làm điểm xuất phát. Sau khi thử giảm, tăng vốn nếu xác suất thiếu vượt 4%. Trong giai đoạn bảo vệ, dùng 17 mức của LADDER. Ngưỡng khi đủ điểm là 0,005%, còn lại là 0,0006%. Giới hạn vốn 65 triệu đồng.')
heading(542,'Chi phí và regret chuẩn hóa')
note(560,'C(q,y) = q + 12 max(y − q, 0).   O(y) = min C(a,y) với a nguyên từ 0 tới 65.\nR(q,y) = [C(q,y) − O(y)] / max(1, O(y)).',55)
para(641,'Tính regret trên từng ngày trước khi lấy trung bình. MAE dùng dự báo điểm trước khi chọn vốn. Chính sách mới hiệu chỉnh xác suất thiếu và giữ dự báo điểm V23. MSE gốc có hiệu chuẩn ACI, còn V25 dùng xác suất theo mô hình.')
para(738,'Mã khóa ca47fc7    •    Seed 251001–251400    •    27.648.000 giao dịch mô phỏng',sz=9,color=gray)
pdf.showPage()
title(3,'Kiểm định','Kết quả trong tám kịch bản')
heading(130,'Bảng 2. V25 so với MSE gốc')
data=[]
for c,name in names.items():
 r=get('V25',c)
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
  v=float(get('V25',c)[k])
  w=1150*v
  col=green if v<0 else orange
  box(x+min(0,w),y,abs(w),13,col)
  txt(x+w+(-4 if v<0 else 4),y+10,delta(v),9,col,'B','right' if v<0 else 'left')
para(741,'Mốc dọc là 0%. Xanh biểu thị giảm và cam biểu thị tăng. Hai biểu đồ dùng chung tỷ lệ.',sz=9.5,color=gray)
pdf.showPage()
title(4,'Đóng góp của tín hiệu','Điều gì làm chi phí thay đổi?')
heading(131,'Bảng 3. Chi phí V25 khi bật trừ khi tắt một tín hiệu')
data=[]
for r in rows('test/ablation.csv'):
 if r['case']!='pooled':continue
 data.append([dict(reliability='Độ tin cậy',order='Giờ xác nhận đơn',outlay='Xác nhận khoản chi')[r['disabled']],
              fmt(r['cost_off'],5),*[fmt(float(r[k])*1e6,0) for k in ('on_minus_off','low','high')],r['failed_off']])
table(151,['Nhóm bị tắt','C khi tắt','Δ đồng/ngày','Cận dưới','Cận trên','Lỗi'],data,[51,233,337,417,492,542],dy=25)
para(274,'C khi tắt tính bằng triệu đồng/ngày. Hai cận của khoảng 95% tính bằng đồng/ngày. Mỗi lần tắt thay một nhóm bằng trung bình tập khớp ở cả hai bước, giữ nguyên số tiền và tham số.',sz=10,lh=14,color=gray)
note(330,'Hai tín hiệu xác nhận có mức giảm tương tự nhau. Khoảng của độ tin cậy chứa 0. Các tác động tương tác qua cùng cổng giảm vốn, vì vậy không cộng ba con số để suy ra tổng tiết kiệm.',66)
heading(438,'Bảng 4. Phân rã chi phí mỗi ngày so với V24 LEAN')
data=[]
for k in ['V24_LEAN','V25']:
 r=get(k)
 data.append([model_label(k),*[fmt(r[v],5) for v in ('base','extra','penalty','cost')],fmt(r['protected'],0)])
table(457,['Phương pháp','Cơ sở','Bổ sung','Phạt thiếu','Tổng','Ngày bảo vệ'],data,[51,201,281,365,446,542],dy=24)
para(553,'V25 giảm vốn cơ sở 42.698 đồng/ngày và giảm phạt thiếu 11.198 đồng/ngày. Vốn bảo vệ bổ sung tăng 102.961 đồng/ngày, vượt cả hai khoản giảm. Số ngày bảo vệ tăng 4.901 dù tổng số lần thiếu giảm.')
heading(652,'Khi nhiễu nặng')
para(675,'Không ngày nào trong 96.000 ngày theo kịch bản đạt điểm 0,88. Cơ chế giảm vốn không kích hoạt. Chi phí tăng 1,076 triệu đồng/ngày so với MSE gốc. Khoảng 95% từ 0,964 đến 1,189 triệu đồng/ngày.')
pdf.showPage()
title(5,'Limitations & Audit Notes','Biên Pareto và giới hạn nghiên cứu')
heading(128,'Bảng 5. Các phương pháp trên biên và V25 để đối chiếu')
front=[r for r in rows('test/pareto.csv') if r['case']=='pooled' and (r['frontier']=='1' or r['method']=='V25')]
table(146,['Phương pháp','Regret','C/ngày','Cửa sổ lỗi','Tỷ lệ lỗi','Trên biên'],
 [[model_label(r['method']),fmt(r['regret'],4),fmt(r['cost']),fmt(r['failed'],0),fmt(100*float(r['tail_violation']),5)+'%','Có' if int(r['frontier']) else 'Không'] for r in front],[51,210,284,377,472,542],dy=21)
para(295,'Ba trục cùng cần giảm. Tỷ lệ lỗi là số cửa sổ có ít nhất hai ngày thiếu chia cho 675.200. Đồ thị dùng vị trí cho regret và chi phí, nhãn cho tỷ lệ lỗi. Nối các điểm trên biên để dễ đọc.',sz=9.6,lh=13,color=gray)
X=lambda r:97+453*(float(r['cost'])-32.3)
Y=lambda r:523-1700*(float(r['regret'])-1.18)
for v in [1.18,1.22,1.26]:
 y=Y(dict(regret=v));box(92,y,448,.6,line);txt(80,y+3,fmt(v,2),9,gray,'A','right')
for v in [32.3,32.6,32.9,33.2]:
 x=X(dict(cost=v));txt(x,543,fmt(v,1),9,gray,'A','center')
txt(51,360,'Regret',9,gray,'B');txt(315,562,'Chi phí (triệu đồng/ngày)',9,gray,'A','center')
edge=sorted([r for r in front if int(r['frontier'])],key=X)
pdf.setStrokeColor(HexColor(green))
for r,t in zip(edge,edge[1:]):pdf.line(X(r),H-Y(r),X(t),H-Y(t))
for r in front:
 x,y=X(r),Y(r)
 txt(x+(-6 if x>370 or r['method']=='OPEN' else 8),y+{'V24_LEAN':17,'OPEN':-15,'MSE_INFO':-40}.get(r['method'],-10),model_label(r['method'])+' · '+fmt(100*float(r['tail_violation']),4)+'%',8.8,navy,'B','right' if x>370 or r['method']=='OPEN' else 'left')
 box(x-3,y-3,6,6,green if int(r['frontier']) else orange)
heading(603,'Giới hạn và kiểm toán')
para(623,'Giờ xác nhận và trạng thái chi được mô phỏng, không lấy từ hệ thống vận hành. Dòng tiền giữ nguyên. Chọn cấu hình trên dữ liệu cũ có thể gây khớp quá mức. Các cửa sổ liền nhau trùng 29 ngày. Kết quả chưa bảo đảm an toàn ngoài mẫu.',sz=10,lh=14)
para(689,'Bootstrap ghép cặp 10.000 lượt theo chuỗi, chưa hiệu chỉnh nhiều so sánh. Đã kiểm toán 9.216.000 quyết định và 8.102.400 cửa sổ. Cấu hình và mã băm trong results/test/manifest.json. Kết thúc nghiên cứu tại V25.',sz=10,lh=14)
pdf.showPage()
pdf.save()
