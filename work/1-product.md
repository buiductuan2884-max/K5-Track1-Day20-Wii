# Chặng 1 · Hiểu sản phẩm

## Bản đồ dấu vết (Bước 1)

| Bước bạn làm | File và sự kiện | Cột quan trọng | Dấu vết này nói được gì, không nói được gì |
|---|---|---|---|
| Mở một video | `04_video_events.csv` · `video_opened` | `ma_hv`, `video`, `thoi_gian`, `mo_tu_giay` | Cho biết video đã được mở và vị trí bắt đầu; không chứng minh người học thực sự xem hoặc hiểu bài. |
| Tạm dừng video | `04_video_events.csv` · `video_segments_flushed` | `ma_hv`, `video`, `thoi_gian`, `cac_doan_da_xem`, `ly_do_ghi`, `so_lan_dung` | Cho biết trình phát đã gửi các đoạn video được ghi nhận trước lúc dừng; không chứng minh người học đang chú ý. `ly_do_ghi` có thể cho biết log được gửi vì tạm dừng (`pause`). |
| Hỏi Snoop | `05_tutor_chat.csv` · tin hỏi Snoop | `ma_hv`, `thoi_gian`, `kenh`, `kieu`, `cau_hoc_vien_viet`, `cau_ai_tra_loi` | Cho biết người học đã gửi câu hỏi và câu trả lời được ghi lại; không chứng minh câu trả lời hữu ích hay người học đã hiểu. |
| Trả lời Naveen | `05_tutor_chat.csv` · tin trả lời bạn học AI | `ma_hv`, `thoi_gian`, `kieu`, `agent_duoc_goi`, `agent_tra_loi`, `cau_hoc_vien_viet` | Cho biết người học đã gửi tin trả lời/gọi Naveen; không chứng minh câu trả lời thể hiện hiểu sâu hay đúng. |
| Mở tab Sổ hiểu bài | `08_notebook_events.csv` · `so_hieu_bai_opened` | `ma_hv`, `thoi_gian`, `module`, `so_y_cua_phan`, `so_y_da_viet` | Cho biết người học đã mở Sổ hiểu bài và trạng thái số ý; không chứng minh họ đã viết hoặc hiểu bài. |
| Viết ý chính vào Sổ hiểu bài | `07_notebook_entries.csv` · bản ghi ý chính; có thể đối chiếu `08_notebook_events.csv` · `so_hieu_bai_reviewed` | `ma_hv`, `thoi_gian`, `module`, `y_chinh`, `hoc_vien_viet`, `snoop_nhan_xet`, `so_lan_nho_nhan_xet` | Cho biết nội dung người học viết và nhận xét của Snoop, nếu có; không tự chứng minh người học đã hiểu hoặc nhớ lâu. |

**Câu hỏi Snoop và câu trả lời** (ảnh chụp): [](..\img\snoop-1.png)

Câu trả lời đó có giúp bạn hiểu không, vì sao: Câu trả lời có giúp tôi hiểu về khái niệm. Lí do 
> 1. Snoop dựa vào thông tin trong video để sinh ra câu trả lời nên tạo lòng tin 
> 2. Snoop trả lời 1 cách ngắn gọn không đưa cả khái niệm vào trả lời tôi 
> 3. Có dẫn chứng time stamps 

## Core Action Card (Bước 2)

**Core job của người học:**

| | Core action | Core value event | Vì sao không phải chỉ là thao tác |
|---|---|---|---|
| Cả Preclass | Người học chuẩn bị trước buổi học bằng cách xem nội dung bài và tự diễn đạt lại các ý chính; xem là hoàn thành khi có thể giải thích được những ý chính của bài. | Người học viết lại được ý chính và nhận phản hồi giúp họ nhận ra phần đã hiểu hoặc cần xem lại. | Mở app hay chạy video không chứng minh người học đã chú ý hoặc hiểu nội dung. |
| Xem video | Người học xem nội dung bài giảng để nắm các ý chính trước buổi học. | Các đoạn video được phát cho thấy nội dung đã chạy; việc hiểu bài cần thêm bằng chứng như câu trả lời hoặc phần tự diễn đạt. | Mở video chỉ ghi nhận thao tác mở, không chứng minh đã xem hoặc hiểu. |
| Trợ giảng AI | Người học hỏi Snoop về điểm chưa rõ, đọc phản hồi và dùng phản hồi để hiểu hoặc giải thích lại nội dung. | Người học giải thích lại được điểm vừa hỏi, hoặc làm đúng câu hỏi liên quan sau đó. Log chat ghi câu hỏi và câu trả lời nhưng có thể không ghi được việc hiểu. | Việc Snoop trả lời là đầu ra của AI, chưa chứng minh người học nhận được giá trị. |
| Sổ hiểu bài | Người học tự viết lại ý chính bằng lời của mình, rồi dùng nhận xét của Snoop để sửa hoặc ôn lại. | Có bản viết thể hiện ý chính và phản hồi/việc sửa lại sau nhận xét. Đây là dấu hiệu gần với việc học, nhưng vẫn cần đọc nội dung để đánh giá mức độ hiểu. | Mở Sổ hoặc bấm nhờ nhận xét chưa chứng minh người học đã diễn đạt đúng hay nhớ bài. |
## Kết luận nhịp (Bước 3)

> Với người học Preclass, core action chuẩn bị trước buổi học thường diễn ra theo từng đợt gắn với nội dung/ngày học, vì người học có thể xem bài của một ngày học vào nhiều ngày khác nhau. Vì vậy nhịp đo hợp là theo tuần hoặc theo chặng/buổi học, không phải chỉ theo ngày (DAU).

**Quan sát từ `04_video_events.csv`:** Lọc sự kiện `video_opened`, video thuộc ngày học 4 được mở trong 47 ngày lịch khác nhau, từ 06/10 đến 30/11/2026. Điều này cho thấy nội dung không chỉ được mở vào đúng một ngày; người học có thể quay lại/xem nội dung lệch ngày. Số lượt mở theo giờ tập trung nhiều vào buổi tối (22:00 có 728 lượt, 23:00 có 754 lượt). Đây là số dòng sự kiện, không phải số người học duy nhất; dữ liệu cũng không có lịch buổi lớp, nên kết luận về nhịp theo tuần/buổi học là suy luận cần kiểm tra thêm.
