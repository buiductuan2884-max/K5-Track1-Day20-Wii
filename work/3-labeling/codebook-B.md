# Bộ nhãn B · Người học cần gì khi nhắn AI

Cách lấy 50 tin: từ `05_tutor_chat.csv`, bỏ tài khoản nhóm `dev` và `labcoach-k3` (như Chặng 2), bỏ 30 tin của phiếu gắn tay, còn 2.049 tin. Lấy ngẫu nhiên 50 tin bằng pandas `sample(50, random_state=20)` (code: `work/analysis/stage3_prep.py`). Đọc cả 50 tin kèm lời AI đang được trả lời và tin trước đó, ghi các kiểu nhu cầu, rồi gộp lại thành 8 nhãn.

| Nhãn | Định nghĩa (1 câu) | Ví dụ 1 (mã tin) | Ví dụ 2 (mã tin) | Dễ nhầm với nhãn nào, phân biệt thế nào |
|---|---|---|---|---|
| `hieu_khai_niem` | Hỏi một khái niệm **có gọi tên** trong bài: là gì, khác gì nhau, hoạt động ra sao. | T00626 | T01590 | Với `giai_thich_lai`: tin có nêu tên khái niệm cụ thể ("top-k", "A2A") là `hieu_khai_niem`; chỉ xin "giải thích lại/kỹ hơn" mà không nêu khái niệm là `giai_thich_lai`. |
| `giai_thich_lai` | Xin giải thích lại, chi tiết hơn đoạn đang học, không nêu khái niệm cụ thể; gồm cả câu do nút bôi đen slide sinh ra. | T02087 | T01364 | Với `lam_bai`: "giải thích lại bài toán/đề" khi đang làm câu hỏi hay lab là `lam_bai`. |
| `ap_dung` | Hỏi cách dùng kiến thức vào tình huống thật: khi nào nên dùng, làm thế nào với việc X, có áp dụng được cho Y không. | T00671 | T02100 | Với `hieu_khai_niem`: hỏi "X là gì" là hiểu khái niệm; hỏi "khi nào / làm sao dùng X cho việc của tôi" là `ap_dung`. |
| `lam_bai` | Nhờ hỗ trợ khi đang làm câu hỏi, quiz hay lab: hiểu đề, vì sao chọn sai, tìm chỗ trong bài để làm. | T00920 | T01739 | Với `giai_thich_lai`: xem cột `dang_lam_bai` và nội dung; nút "Vì sao mình chọn sai câu này?" luôn là `lam_bai`. |
| `dinh_huong` | Hỏi để định hướng việc học: tóm tắt ý chính, đoạn nào trong video, hôm nay học gì, bài này nói về gì. | T00828 | T02106 | Với `giai_thich_lai`: xin tóm tắt cả bài hay hỏi nằm ở đâu là định hướng; xin giảng lại một đoạn là `giai_thich_lai`. |
| `trao_doi_y` | Trả lời hay tranh luận với bạn học AI, nêu ý hoặc đáp án của mình (kể cả nói "không biết"). | T00792 | T01440 | Với `hieu_khai_niem`: tin trả lời bạn học AI mà chủ yếu là hỏi ngược lại một khái niệm thì gắn theo câu hỏi đó. |
| `ve_ai_app` | Nói về chính AI hay app: phàn nàn AI không trả lời đúng, bảo AI im lặng, hỏi AI là ai. | T00154 | T00374 | Với `khac`: tin có nhắm vào cách AI hay app hoạt động là `ve_ai_app`; chuyện riêng không dính tới AI hay bài là `khac`. |
| `khac` | Chào hỏi, một hai chữ không rõ ý, chuyện ngoài khoá học. | T00267 | T00443 | Dùng khi không nhãn nào ở trên hợp. |

Phân bố trên 50 tin (nhóm tự gắn khi dựng bộ nhãn): `hieu_khai_niem` 12 · `giai_thich_lai` 9 · `trao_doi_y` 9 · `lam_bai` 7 · `ap_dung` 4 · `khac` 4 · `ve_ai_app` 3 · `dinh_huong` 2.

Nhãn "khác" chiếm bao nhiêu % trong 50 tin: 4/50 = 8%.

Mỗi nhãn gợi ra một việc cho đội sản phẩm: `giai_thich_lai` cao thì lời giảng ở đoạn đó khó hiểu, cần sửa video; `lam_bai` cao thì đề câu hỏi chưa rõ; `ap_dung` là nhu cầu mà video chưa đáp ứng, có thể thêm ví dụ thực tế; `ve_ai_app` theo dõi chất lượng trợ giảng.
