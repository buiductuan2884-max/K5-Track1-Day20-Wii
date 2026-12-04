# Chặng 1 · Hiểu sản phẩm

## Bản đồ dấu vết (Bước 1)

| Bước bạn làm | File và sự kiện | Cột quan trọng | Dấu vết này nói được gì, không nói được gì |
|---|---|---|---|
| Đăng nhập, vào **Lớp học AI**, chọn module | `02_app_sessions`: `logged_in`, `session_started`, `view_opened` với `man_hinh = classroom` | `thoi_diem_vn`, `thiet_bi`, `man_hinh` | Nói được: vào app lúc nào, bằng máy gì, mở màn nào. Không nói được: chọn module nào (không có cột module). Chỉ có 75 `logged_out` trên 1.850 `logged_in`, nên không đo được phiên kết thúc lúc nào. |
| Xem video ít nhất 3 phút | `04_video_events`: `video_opened`, rồi `video_segments_flushed` mỗi khi dừng, chuyển tab, rời trang, hết video | `mo_tu_giay`, `cac_doan_da_xem`, `ly_do_ghi`, `so_lan_chuyen_tab` | Nói được: những đoạn nào đã **phát**. Không nói được: người học có **nhìn** không. Nói sai được: mở lại từ giữa (`mo_tu_giay > 0`) thì phần đầu đã xem trước đó không có trong lần này; xem lại một đoạn thì đoạn đó bị ghi nhiều lần. |
| Tạm dừng video | `04_video_events`: `video_segments_flushed` | `cac_doan_da_xem`, `ly_do_ghi`, `so_lan_dung` | Ghi nhận các đoạn đã phát và lý do flush (có thể là `pause`); không chứng minh người học đang chú ý. |
| Tua tới cuối video | `04`: `video_seeked`, rồi `video_ended` | `tua_tu_giay`, `tua_den_giay`, `tua_qua_cau_hoi` | **Nói sai được:** `video_ended` chỉ báo "chạy tới giây cuối". HVB1439D tua 4 lần trong 10 giây tới giây 171/182 của d08-r1-v02 và vẫn có `video_ended`, dù chỉ phát 6% video. |
| Trả lời câu hỏi bật lên giữa video | **Không có dòng nào ghi câu trả lời.** Chỉ thấy gián tiếp: `tua_qua_cau_hoi = 1` khi tua vượt câu hỏi; nút "Vì sao mình chọn sai câu này?" thành một tin trong `05_tutor_chat` (105 tin) | `tua_qua_cau_hoi`, `dang_lam_bai` | Nói được: ai **chọn sai rồi bấm hỏi**. Không nói được: ai trả lời đúng, ai bỏ qua. Data không có dấu vết nào khác gần "hiểu bài" hơn. |
| Hỏi trợ giảng Snoop | `05_tutor_chat`: một dòng, `kenh = video_question`, `kieu = question` | `cau_hoc_vien_viet`, `cau_ai_tra_loi`, `vi_tri_trong_video_giay`, `do_tre_ms` | Nói được: hỏi gì, ở giây nào, AI trả lời gì, mất bao lâu. Không nói được: người học có đọc câu trả lời, có hiểu ra không. Cột `video` ghi tên bản lời giảng, không trùng mã video ở file 03, 04. |
| Bạn học AI lên tiếng, mình trả lời | `06_ai_classmate_messages` (lời AI hiện ra); câu trả lời của mình nằm ở `05` với `kenh = video_discussion_reply`, `kieu = reply` | `agent`, `loi_ai_ma`, `dang_tra_loi_loi_ai_ma` | Nói được: lời nào hiện ra, ai trả lời. Nói sai được: một lời hiện lại mỗi lần xem lại đoạn đó, nên 16.577 dòng ở file 06 là số lần **hiện ra**, không phải số lần người học **đọc**. |
| Bôi đen câu gợi ý trên slide rồi bấm hỏi | `05`: một tin bắt đầu bằng "giải thích giúp mình đoạn này trong bài giảng: …" | `cau_hoc_vien_viet` | **Nói sai được:** trông như người học tự viết. Không tách ra thì số "người học hỏi AI" bị thổi lên (434 tin loại này trong toàn bộ data). Dùng thử ngày 03/12 (ảnh `tuan-4.png`): tin gửi đi có `@Snoop` đứng trước câu nút. Chưa kiểm được `@Snoop` do app tự thêm hay người dùng gõ. Data tới 30/11 không có tin nào như vậy; nếu app tự thêm thì luật "câu bắt đầu bằng …" sẽ sót khi áp lên data mới, nên luật nên tìm cụm này ở bất kỳ đâu trong câu. |
| Mở Sổ hiểu bài, viết một ý, nhờ Snoop nhận xét | `08_notebook_events`: `so_hieu_bai_opened`, `so_hieu_bai_reviewed`, `so_hieu_bai_closed`; `07_notebook_entries`: một dòng cho mỗi ý | `so_y_da_viet`, `lan_nho_nhan_xet`, `so_giay`, `hoc_vien_viet`, `snoop_nhan_xet` | Nói được: viết ý nào, nhờ nhận xét mấy lần. Không nói được: các bản nháp trước. File 07 chỉ giữ **bản cuối**, nên không so được trước và sau khi sửa. Dùng thử (ảnh `tuan-5.png`): Snoop chấm bản viết **"Hiểu tốt"**, chia "Ý đúng" và "Gợi ý thêm", nhưng file 07 không có cột mức đánh giá. Đây là dấu vết gần "hiểu bài" nhất mà app có nhưng data chưa xuất. |
| Mở tab Sổ hiểu bài | `08_notebook_events`: `so_hieu_bai_opened` | `module`, `so_y_cua_phan`, `so_y_da_viet` | Cho biết đã mở sổ và trạng thái số ý; riêng việc mở tab không chứng minh người học đã viết hay hiểu bài. |
| Bấm mốc giờ Snoop gợi ý ("Trong bài giảng ở Phần 1 · 03:12") | Không có sự kiện riêng. Nếu mốc giờ làm video nhảy tới đó thì chỉ thấy một `video_seeked` trong `04`, không phân biệt được với tua tay | `tua_tu_giay`, `tua_den_giay` | Không nói được người học có quay lại xem đúng đoạn AI chỉ hay không. Đây là dấu vết cần để biết câu trả lời của AI có dẫn người học về bài không (ảnh `tuan-1.png`). |
| Hỏi Snoop một câu ngoài phạm vi đoạn đang dừng, rồi gọi `@Naveen` | `05`: tin hỏi Snoop kèm câu từ chối trong `cau_ai_tra_loi`; tin `kieu = mention`, `agent_duoc_goi` = Naveen | `cau_ai_tra_loi`, `kieu`, `agent_tra_loi` | Nói được: AI từ chối, và người học gọi bạn học AI khác. Không nói được: người học có bỏ cuộc sau lần từ chối không. Ảnh `tuan-2.png`: Snoop trả lời "chưa có căn cứ trong bài" cho câu hỏi về sản phẩm AI, trong một khoá học về sản phẩm AI. |
 
**Dùng thử và nhận xét cá nhân**

**Câu hỏi Snoop và câu trả lời** (ảnh chụp · Tuấn 03/12/2026, Huy và Nguyên 04/12/2026):

| Ảnh | Đã làm |
|---|---|
| ![](./img/tuan-1.png) | Hỏi Snoop "khi nào nên dùng AI, khi nào nên dùng chatbot". Snoop trả lời và gợi ý 4 mốc giờ trong bài |
| ![](./img/tuan-2.png) | Hỏi Snoop một câu về sản phẩm AI, bị từ chối "chưa có căn cứ trong bài". Gọi `@Naveen`, Naveen hỏi ngược lại |
| ![](./img/tuan-3.png) | Trả lời câu hỏi ngược của Naveen. Snoop nhận xét, nói rõ phần nào bài chưa nhắc tới |
| ![](./img/tuan-4.png) | Bôi đen "Khám phá mở rộng" trên slide và bấm hỏi. Tin gửi đi là "@Snoop giải thích giúp mình đoạn này…" |
| ![](./img/tuan-5.png) | Viết một ý trong Sổ hiểu bài. Snoop chấm "Hiểu tốt", kèm ý đúng và gợi ý thêm |
| ![](./img/snoop-huy.png) | **Huy (04/12):** Hỏi Snoop "context engineering là gì" (gửi trực tiếp, không thấy tự thêm `@Snoop` ở đầu). Snoop giải thích sát bài giảng kèm ví dụ và trích mốc `Phần 4 · 00:18` |
| ![](./img/snoop-nguyen.png) | **Nguyên (04/12):** Hỏi Snoop "MCP có phải gọi là cầu nối không, khác gì API". Snoop sửa lại cách hiểu (MCP là chuẩn mô tả tool, không phải cầu nối), so với API, kèm 3 mốc `Phần 3` |

Câu trả lời đó có giúp bạn hiểu không, vì sao:

- **Tuấn:** Có, câu trả lời giúp tôi hiểu. Với người mới học thì dễ hiểu. Nhưng với người đã học qua, học rộng hơn, thì kiến thức trong câu trả lời có phần chưa thoả đáng.
- **Huy:** Có, câu trả lời giúp tôi hiểu, vì Snoop giải thích sát bài giảng và còn trích lại đoạn video có liên quan (Phần 4 · 00:18).
- **Nguyên:** Câu trả lời có giúp tôi hiểu khái niệm. Snoop dựa vào thông tin trong video nên câu trả lời tạo lòng tin; câu trả lời ngắn gọn và có dẫn mốc thời gian. Tuy vậy, với người đã học qua hoặc biết rộng hơn, câu trả lời có thể chưa đủ sâu.

## Core Action Card (Bước 2)

**Core job của người học:** chuẩn bị hoặc ôn bài của một ngày học để nắm ý chính, theo kịp buổi lớp và nhận ra chỗ mình còn vướng.

| | Core action | Core value event | Vì sao không phải chỉ là thao tác |
|---|---|---|---|
| Cả Preclass | Người học học bài của một ngày học bằng video và Snoop/Sổ hiểu bài; hoàn thành khi xem hết video của bài **và** tự diễn đạt ít nhất một lần (hỏi chỗ vướng hoặc viết lại ý chính). | Trong cùng một tuần, người học vừa xem hết ≥1 video vừa có ≥1 lần tự diễn đạt; đây là dấu hiệu gần với việc học, chưa chứng minh chắc chắn đã hiểu. | Mở app hay mở video chưa chứng minh người học đi tới hiểu. Cần dấu vết nội dung đã phát và bằng chứng người học tự làm ra điều gì đó. |
| Xem video | Người học xem một video bài giảng để nắm ý chính; quy tắc thao tác hoàn thành là đã **phát** ≥90% thời lượng, đoạn trùng chỉ tính một lần. | Phần video đã phát cho biết nội dung chạy tới đâu; đây là một phần của core action, không đo được sự chú ý hay hiểu bài. | `video_opened` chỉ ghi nhận mở video. Tua tới cuối vẫn có thể tạo `video_ended`; cần tính phần đã phát thay vì dựa riêng vào sự kiện kết thúc. |
| Trợ giảng AI | Người học tự viết câu hỏi về chỗ vướng trong bài, gửi Snoop hoặc bạn học AI, dùng câu trả lời để giải thích lại hoặc làm đúng câu hỏi liên quan. | Câu hỏi tự viết được trả lời đúng ý và người học có thể đi tiếp mà không phải hỏi lại cùng câu; log hiện không chứng minh được bước hiểu/đi tiếp này. | AI trả lời là output. Tin bấm nút, tin “hi” hoặc câu trả lời lệch ý có thể làm tăng số tin mà không tạo giá trị học tập. |
| Sổ hiểu bài | Người học viết lại một ý chính bằng lời mình trong sổ, nhờ Snoop nhận xét rồi sửa hoặc ôn phần còn thiếu. | Có bản viết và nhận xét của Snoop; viết lại sau phản hồi là dấu hiệu gần với học sâu hơn. File chỉ giữ bản cuối nên không so được trước/sau khi sửa. | Mở tab (`so_hieu_bai_opened`) không phải dùng sổ; trong phân tích hiện có, 115 người mở nhưng 27 người viết ít nhất một ý. |

## Kết luận nhịp (Bước 3)

> Với người học Preclass, core action (xem hết bài của một ngày học và tự diễn đạt) thường xảy ra **theo đợt quanh các buổi học, khoảng 1–2 ngày mỗi tuần, nhiều người dồn nhiều bài vào một lần ngồi**, vì khoá học đi theo lịch từng ngày học và người học vào để chuẩn bị hoặc bù bài. Vì vậy nhịp đo hợp là **tuần**, không phải **ngày** (DAU).

**Quan sát từ `02_app_sessions.csv` và `04_video_events.csv`** (code: `work/analysis/rhythm.py`, lớp AI20K Level 3-4):
- Nội dung mỗi ngày học có một ngày được xem đông nhất, tiến dần theo lịch: ngày học 1 và 2 đông nhất 09/11, ngày học 3 vào 11/11, ngày học 8 vào 16/11, ngày học 15 vào 27/11. Lịch lớp không có trong data, nhưng hành vi cho thấy nó.
- Chỉ **28%** lượt mở video rơi đúng ngày đông nhất của ngày học đó, 49% trong ±1 ngày, còn **43% muộn từ 3 ngày trở lên**. Nhiều người xem bù chứ không xem trước buổi lớp.
- Từ 09/11, mỗi người có mặt **trung vị 1 ngày/tuần** (p75 là 2 ngày). Đo theo ngày thì gần như ai cũng "rời bỏ", dù họ vẫn học đều theo tuần.
- Phiên mở app dồn vào thứ Hai (435 phiên) và thứ Ba (374), thưa vào cuối tuần (161 và 110). 30% phiên mở trong 7–10 giờ sáng, 18% sau 20 giờ.
- Điều chưa khớp với dự đoán: nhóm định nghĩa core action là "học **trước** buổi lớp", nhưng data cho thấy gần một nửa lượt xem là xem bù. Sản phẩm đang được dùng để ôn và bù bài nhiều không kém dùng để chuẩn bị.
- Video thuộc ngày học 4 được mở 1.005 lần (251 người, đã bỏ `dev` và `labcoach-k3`) trong 45 ngày lịch khác nhau, từ 06/10 đến 30/11/2026. Giờ mở nhiều nhất là 9:00 (168 lượt), sau đó 23:00 (94) và 14:00 (74). Đây là số lượt sự kiện, không phải số người học duy nhất; lịch lớp không có trong data nên các diễn giải về xem trước/xem bù vẫn là suy luận.
