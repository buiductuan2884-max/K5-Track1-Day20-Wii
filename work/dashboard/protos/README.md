# Ba bản thử dashboard

Trước khi chốt dashboard, nhóm dựng 3 bản. Ba bản dùng chung số liệu (`../dash_data.js`) và chung kiểu trình bày (`tokens.css`), nên khác nhau chỉ ở tính năng. Mở bằng trình duyệt (cần mạng để tải Chart.js).

| | A · Sếp đọc 30 giây (`A.html`) | B · Khám phá (`B.html`) | C · Bảo vệ số (`C.html`) |
|---|---|---|---|
| Tính năng riêng | Ô trả lời câu hỏi của sếp kèm 3 con số chứng minh; thẻ có đường xu hướng và mức đổi so với tuần trước | Thanh bên chia tab theo tính năng; lọc theo nhóm lớp và khoảng tuần; chế độ so sánh 4 nhóm; bấm điểm trên biểu đồ để xem tử số và mẫu số | Bảng ngã rẽ N1–N5 bật/tắt được; mỗi thẻ có "Số này từ đâu?" mở thẻ giải trình: định nghĩa, tử số, mẫu số, file và cột nguồn, luật, script, số theo phương án khác |
| Ưu | Trả lời thẳng câu hỏi kinh doanh; gọn, một ảnh đủ ba phần | Thấy được điều hai bản kia không cho thấy: nhóm K4 xem hết 7,4% cặp người × video, lớp Level 3-4 xem hết 44,1% | Khớp cách chấm (ngã rẽ, bảo vệ): chỉ vào số nào cũng ra luật và số theo cách khác |
| Nhược | Mức đổi so với tuần trước gây hiểu nhầm: thẻ video báo giảm 20,7 điểm % tuần 23/11, chủ yếu vì video mở gần cuối kỳ chưa kịp xem hết | Thẻ North Star cộng dồn nhiều tuần (132/589), khác định nghĩa theo tuần; chia tab nên không chụp một ảnh đủ ba phần; dễ thành "trưng hết mọi số" | Không trả lời thẳng câu hỏi của sếp; trang dài; ngã rẽ N1, N2 chỉ đổi dòng phụ, không tính lại tỷ lệ |
| Hợp với | Sếp | PM từng tính năng, đội tăng trưởng | Coach, buổi bảo vệ |

**Nhóm chọn kết hợp, lấy C làm nền** (`../dashboard.html`):
- Lấy ô trả lời sếp và đường xu hướng của A. **Bỏ** mức đổi so với tuần trước vì nó dẫn tới kết luận sai.
- Giữ bảng ngã rẽ và thẻ giải trình của C.
- Lấy một bảng so sánh 4 nhóm lớp của B. Không lấy tab và bộ lọc tuần.

Ảnh của từng bản: `A.png`, `B.png`, `B-video.png`, `B-ai.png`, `C.png`, `C-open.png`.
