"""Sinh trang trắc nghiệm để gắn tay 30 tin (Chặng 3), không hiện nhãn model hay nhãn người khác.
Ra file work/analysis/private/gan_nhan_tay.html (có chữ người học, đã .gitignore, không nộp, không đưa lên mạng).
Chạy: python make_label_quiz.py   rồi mở file html bằng trình duyệt."""
import html
import json
import pandas as pd
from common import ROOT

sheet = pd.read_csv(ROOT / "data/hand_label_sheet.csv", encoding="utf-8-sig", dtype=str).fillna("")
items = [{"stt": r.stt, "ma_tin": r.ma_tin, "kieu": r.kieu, "agent": r.agent_duoc_goi,
          "loi_ai": r.loi_ai_dang_duoc_tra_loi, "tin_truoc": r.tin_truoc_cua_nguoi_hoc_trong_hoi_thoai,
          "tin": r.cau_hoc_vien_viet} for r in sheet.itertuples()]

LABELS = [
    ("coc_loc", "Cộc lốc", "Mức 0. Không có nội dung: chào, ok, một hai chữ không rõ ý, gõ nhầm."),
    ("ngoai_bai", "Ngoài bài", "Mức 0. Có nội dung nhưng không để học: chuyện riêng, phiếm, bảo AI im, thử phá, dò hệ thống."),
    ("bam_nut", "Bấm nút", "Mức 1. App tự điền khi bấm nút (\"giải thích giúp mình đoạn này…\", \"Vì sao mình chọn sai câu này?\"), hoặc chép nguyên câu gợi ý/lời bạn học AI."),
    ("dap_ngan", "Đáp ngắn", "Mức 1. NGƯỜI HỌC trả lời lại lời AI vừa nói, nhưng ngắn, theo khuôn, không lý do: \"đúng rồi\", \"chắc là B\", chỉ nêu đáp án hay nhắc định nghĩa. (Mọi nhãn đều chấm tin của người học, không chấm câu của AI.)"),
    ("tu_hoi", "Tự hỏi", "Mức 2. Tự gõ câu hỏi để học, về bài hay khoá học. Ngắn vẫn là tự hỏi (\"rag là gì\")."),
    ("hoi_sau", "Hỏi sâu", "Mức 3. NỐI với lượt trước, CÙNG ý: vì sao, ví dụ khác, nếu… thì sao, vẫn chưa hiểu. Sang ý khác là tự hỏi."),
    ("neu_y_rieng", "Nêu ý riêng", "Mức 4. Nêu ý của mình CÓ lý do, ví dụ, so sánh hoặc phản biện."),
]
RULES = [
    "Câu do nút sinh ra luôn là bam_nut, kể cả khi nội dung hay.",
    "Một tin một nhãn. Vừa hỏi vừa nêu ý: chỉ chọn neu_y_rieng khi có lý do hoặc ví dụ thật.",
    "hoi_sau phải nối với lượt trước và cùng ý. Sang ý khác, dù cùng video, là tu_hoi. Hỏi lại gần y câu cũ cũng là tu_hoi.",
    "Tin reply không tự động là neu_y_rieng hay dap_ngan. Trả lời lạc chuyện: ngoai_bai. Trả lời bằng cách xin giải thích lại: hoi_sau.",
    "Độ dài không quyết định nhãn.",
    "coc_loc = không có nội dung. ngoai_bai = có nội dung nhưng không để học.",
    "Chỉ gửi một đáp án khi đang làm câu hỏi: dap_ngan.",
    "Chỉ đáp án hoặc nhắc định nghĩa: dap_ngan. Có \"vì…\", ví dụ của mình, so sánh, phản biện: neu_y_rieng.",
    "Câu hỏi để học, kể cả về lớp học hay kiến thức ngoài bài: tu_hoi.",
    "Chép nguyên câu gợi ý trên slide hay lời bạn học AI mà không thêm gì: bam_nut (ghi chú \"nghi chép\").",
    "Tin kieu=question mà thực chất là trả lời lời AI vừa hỏi: gắn theo nội dung (luật 8).",
]

page = (ROOT / "work/analysis/label_quiz_template.html").read_text(encoding="utf-8")
page = (page.replace("__ITEMS__", json.dumps(items, ensure_ascii=False))
            .replace("__LABELS__", json.dumps(LABELS, ensure_ascii=False))
            .replace("__RULES__", json.dumps(RULES, ensure_ascii=False)))
out = ROOT / "work/analysis/private/gan_nhan_tay.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page, encoding="utf-8")
print("đã tạo", out, "·", len(items), "tin")
