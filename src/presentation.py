"""Build the Vietnamese presentation with native editable PowerPoint shapes."""
from pathlib import Path
import json
from PIL import ImageFont
from pptx import Presentation
from pptx.util import Inches as I, Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
deck = Presentation()
deck.slide_width,deck.slide_height = I(13.3333),I(7.5)
deck.core_properties.title = "PhishLens | Phát hiện website giả mạo bằng học máy"
deck.core_properties.author = "PhishLens"
navy,blue,teal,amber = "102642","1854CC","007963","AB481E"
paper,muted,white,ice = "F5F8FC","475D78","FFFFFF","DCE7F5"
mint = "72E7C8"
color = RGBColor.from_string
report = json.loads((REPORTS/"logs/scope_study.json").read_text(encoding="utf-8"))


def rect(x,y,w,h,fill):
    r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,I(x),I(y),I(w),I(h))
    r.fill.solid()
    r.fill.fore_color.rgb = color(fill)
    r.line.fill.background()
    r.shadow.inherit = False


def text(x,y,w,h,label,size=18,ink=navy,bold=False):
    box = slide.shapes.add_textbox(I(x),I(y),I(w),I(h))
    frame = box.text_frame
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.word_wrap = False
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.margin_top=frame.margin_bottom=frame.margin_left=frame.margin_right=0
    try:
        fnt = ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf",100)
        width = max(fnt.getlength(line) for line in label.splitlines())/100
        size = min(size,w*69/max(.1,width))
    except OSError:
        pass
    frame.text = label
    for p in frame.paragraphs:
        p.space_before=p.space_after=Pt(0)
        p.line_spacing=Pt(size*1.22)
        p.font.name="Arial"
        p.font.size=Pt(size)
        p.font.color.rgb=color(ink)
        p.font.bold=bold


def page(section,title,source,dark=False):
    global slide
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(navy if dark else paper)
    fg,secondary=(white,ice) if dark else (navy,muted)
    rect(.68,.48,.13,.22,mint if dark else blue)
    text(.95,.41,10,.37,"PHISHLENS    /    "+section.upper(),12,mint if dark else blue,True)
    text(12.05,.41,.62,.37,f"{len(deck.slides):02d}",13,secondary,True)
    if title:
        text(.68,.98,12,.72,title,31,fg,True)
    rect(.68,6.88,11.97,.015,muted if dark else ice)
    text(.68,6.95,11.94,.30,source,11,secondary)


def note(message):
    rect(.69,5.75,.07,.72,teal)
    text(.96,5.66,11.65,.90,message,17,navy,True)


def table(headers,rows,widths):
    y=2.02
    for j,items in enumerate([headers]+rows):
        x=.68
        rect(x,y,sum(widths),.65,navy if j==0 else white if j%2 else "E9EFF9")
        for i,(cell,w) in enumerate(zip(items,widths)):
            text(x+.14,y,w-.26,.65,cell,15 if not j else 16,white if not j else navy if i==0 else blue,not j or not i)
            x+=w
        y+=.67


def bars(items):
    for i,(label,pct,tag,c) in enumerate(items):
        y=2.1+i*1.06
        text(.7,y,3.38,.5,label,18,navy,True)
        rect(4.25,y+.12,5.43,.26,ice)
        if pct:
            rect(4.25,y+.12,5.43*pct/100,.26,c)
        text(9.98,y-.03,2.6,.55,tag,20,c,True)


def num(v):
    return f"{v:,}".replace(",", ".")


def pct(v):
    return f"{100*v:.2f}%".replace(".",",")


page("Nhập môn Khoa học dữ liệu","","PhiUSIIL  •  Phân tích rò rỉ dữ liệu và thiên lệch thu thập  •  18/12/2026",True)
text(.68,1.26,12,.98,"Phát hiện website giả mạo",44,white,True)
text(.68,2.18,12,.90,"bằng học máy",44,mint,True)
text(.72,3.58,11.7,1.12,"Vì sao một mô hình đạt F1 gần 100% vẫn bỏ sót\n43 trong 119 trang chủ giả mạo?",25,ice)
text(.72,5.72,11.6,.55,"Phishing Website Detection Using Machine Learning: An Analysis of Data Leakage and Collection Bias",15,white)

page("Dữ liệu","Chia theo tên miền để kiểm tra trên nhóm mới","Nguồn  •  PhiUSIIL, UCI 967  /  phase3_cleaning_summary.json  /  phase8_bias_study.json")
table(["Giai đoạn","Số dòng","Quyết định"],[
 ["Ban đầu","235.795","Giữ nguyên dữ liệu gốc để đối chiếu"],
 ["Làm sạch","231.747","Loại 86 dòng xung đột và 3.962 dòng trùng"],
 ["Huấn luyện","165.529","Tính tham số tiền xử lý trên tập học"],
 ["Xác thực và kiểm thử","33.108 và 33.110","Giữ mỗi nhóm tên miền trong một tập"]],[3.45,2.72,5.8])
note("Chia theo dòng khiến 28,14% mẫu kiểm thử trùng nhóm với tập học.\nChia theo nhóm đưa tỷ lệ này về 0% theo khóa eTLD+1 xấp xỉ của dự án.")

page("Thí nghiệm đối chứng","Riêng định dạng URL đã dự đoán được nhãn","Nguồn  •  SQL metrics.sql  /  F1 của lớp phishing trên 33.110 URL kiểm thử PhiUSIIL")
bars([("Quy tắc định dạng",99.57,"99,57% F1",amber),("17 biến URL",99.70,"99,70% F1",blue),("19 biến URL",99.71,"99,71% F1",teal)])
note("Tất cả URL hợp pháp có dạng trang chủ https://www. Quy tắc dùng dấu hiệu này\nđã đạt kết quả sát mô hình cây. Đây là dấu hiệu thiên lệch thu thập.")

page("Điểm mù","Khi URL giả mạo có cùng định dạng với trang thật","Nguồn  •  Mô hình 19 biến  /  10.000 lần bootstrap theo 103 nhóm tên miền  /  phase8_bias_study.json")
bars([("Toàn bộ phishing",99.65,"99,65% recall",blue),("Trang chủ cùng dạng",63.87,"63,87% recall",amber),("Các ca còn lại",99.96,"99,96% recall",teal)])
note("Chỉ 76/119 trang chủ giả mạo được phát hiện. Khoảng tin cậy 95% là 53,51–73,11%.\nNhóm nhỏ này chứa 43 trong tổng số 49 ca bỏ sót.")

page("SQLite và gợi ý","Hồ sơ giống nhau có thể mang nhãn khác nhau","Nguồn  •  notebooks/03_sql_bias_and_recommendations.ipynb  /  sql/recommendations.sql")
table(["Truy vấn xác thực","Số truy vấn","Precision@5","Mốc ngẫu nhiên"],[
 ["Chọn ngẫu nhiên","1.000","97,80%","53,58%"],
 ["Trang chủ giả mạo","104","60,96%","25,12%"]],[4.24,2.34,2.63,2.76])
text(.71,4.35,11.91,.86,"SQLite lưu 231.747 hồ sơ, 132.440 dự đoán và 5.510 liên kết gợi ý.\nThí nghiệm xếp hạng theo cosine của 17 đặc trưng URL trên 121.702 ứng viên.",17,muted)
note("Precision@5 đo mức trùng nhãn. Giao diện dùng 14 biến tên miền để tìm ví dụ.\nNăm nhãn tham khảo không tham gia tính điểm rủi ro.")

page("Dữ liệu bổ sung","Dữ liệu thiếu cũng có thể tiết lộ nhãn","Nguồn  •  Kaggle 2026, Tranco N4J7W  /  infrastructure_study.md  /  thử nghiệm trước khi tách mô hình")
table(["Mô hình trên tập 2026","Số mẫu","F1"],[
 ["Tên miền và hạng Tranco 2026","19.196","90,02%"],
 ["Thêm hai cờ cho biết có dữ liệu tuổi miền và DNS","19.196","96,37%"],
 ["Thêm giá trị tuổi miền và các biến DNS","19.196","96,94%"]],[7.45,2.26,2.26])
text(.72,4.86,11.7,.47,"Độ sẵn có của dữ liệu có thể phản ánh cả nguồn thu thập.",17,muted)
note("Khi chỉ giữ mẫu đủ dữ liệu và huấn luyện lại phần cây, thêm tuổi miền và DNS\nđưa F1 từ 88,84% lên 90,37% trên 8.818 mẫu kiểm thử.")

page("Sản phẩm","Một ô nhập URL, hai điểm độc lập","Nguồn  •  src/prepare_scopes.py  /  src/train_scopes.py  /  web/app.js")
text(.7,1.86,11.8,.56,"https://www.example.com/docs?id=123",23,blue,True)
for i,(head,n,desc) in enumerate([("Tên miền","224.698 trang chủ","49.136 tên miền phụ dùng để học riêng\nvề cấu trúc, hạng miền cha và cụm ký tự."),
                                   ("Đường dẫn","187.977 liên kết","18 biến đếm và độ dài. Trình duyệt\nloại nội dung truy vấn trước khi gửi.")]):
    x=.69+i*6.09
    rect(x,2.73,5.86,2.49,white)
    rect(x,2.73,5.86,.07,[blue,teal][i])
    text(x+.24,2.96,5.37,.5,head,16,[blue,teal][i],True)
    text(x+.24,3.55,5.37,.59,n,24,navy,True)
    text(x+.24,4.24,5.37,.73,desc,16,muted)
note("Demo chạy trên máy, không mở trang đích. Nhập hai URL cùng tên miền để thấy\nđiểm trang chủ giữ nguyên khi điểm đường dẫn thay đổi.")

page("Đánh giá demo","Ít báo nhầm hơn, nhiều ca cần kiểm tra thêm","Nguồn  •  reports/logs/scope_study.json  /  F1 nhị phân và số ca theo hai ngưỡng giao diện")
rows=[]
for name,m in [("Trang chủ · v1",report["home"]["v1"]["all"]),("Trang chủ · v2.1",report["home"]["test"]["all"]),("Đường dẫn · tách riêng",report["path"]["test"]["all"])]:
    rows.append([name,num(m["n"]),pct(m["f1"]),num(m["high"][0]),num(m["low"][1])])
table(["Phạm vi","Kiểm thử","F1","Hợp pháp xếp cao","Giả mạo xếp thấp"],rows,[3.45,1.52,1.45,2.78,2.77])
text(.72,4.86,11.7,.47,"Hai dòng đầu dùng cùng 49.904 trang chủ. Đường dẫn dùng tập kiểm thử riêng.",17,muted)
note("Trong 12.184 tên miền phụ, số cảnh báo cao nhầm giảm từ 360 xuống 92.\nSố ca cần kiểm tra thêm tăng từ 987 lên 1.836, gồm 1.027 mẫu giả mạo.")

page("Giới hạn","Tên miền phổ biến vẫn có thể chứa phishing","Nguồn  •  reports/logs/scope_audit.json  /  Nhóm Top 10.000 Tranco có nhãn trang chủ",True)
for i,(numtext,caption) in enumerate([("320 / 323","Trang chủ hợp pháp\nđược xếp nguy cơ thấp"),("7 / 8","Trang chủ mang nhãn phishing\ncũng được xếp nguy cơ thấp")]):
    x=.74+i*6.1
    text(x,2.0,5.5,1.18,numtext,47,[mint,"FFBC8C"][i],True)
    text(x,3.27,5.5,1.05,caption,21,white)
text(.74,5.13,11.78,1.1,"Chỉ có tám mẫu phishing trong nhóm này. Cần dữ liệu mới theo thời gian\nđể kiểm tra khả năng tổng quát hóa trước khi dùng vào thực tế.",18,ice)

page("Kết luận","Dùng PhishLens để minh họa và kiểm chứng","Tài liệu  •  reports/final_report.md  /  reports/scope_study.md  /  DEMO.md")
for i,(head,body) in enumerate([("Phát hiện","Cách thu thập URL tạo ra quy tắc đơn giản đạt F1 rất cao."),
                                ("Kiểm chứng","Đo trên trang chủ cùng định dạng, theo nhóm và ngoài nguồn."),
                                ("Ứng dụng","Tách hai điểm để người dùng hiểu phần nào cần xem xét.")]):
    y=2.02+i*1.06
    rect(.7,y,11.93,.88,white)
    text(.96,y,2.59,.88,head,18,blue,True)
    text(3.62,y,8.7,.88,body,17,navy)
note("Khi trình diễn, chọn Trang chủ rồi Đường dẫn con và mở tab Thực nghiệm.\nĐiểm rủi ro chưa được hiệu chỉnh thành xác suất và không xác nhận an toàn.")

deck.save(REPORTS/"PhishLens.pptx")
