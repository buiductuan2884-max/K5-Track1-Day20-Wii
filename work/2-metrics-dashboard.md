# Chặng 2 · Đo và dựng dashboard

Mọi số trong file này tính bằng code ở `work/analysis/` (`forks.py`: lọc và 5 ngã rẽ; `metrics.py`: bộ metric, giả thuyết, số cho dashboard; `handcheck.py`: kiểm tay). Chạy lại từ đầu sẽ ra đúng các số này.

**Mẫu số chính, gọi là "người hoạt động":** 595 tài khoản có ít nhất một dấu vết ở file 02, 04, 05, 06 hoặc 08 trong khoảng 07/10–30/11, sau khi bỏ nhóm `dev` và `labcoach-k3`.

## Bộ metric (Bước 1)

| # | Metric | Định nghĩa | Tính từ file và cột nào | Output hay outcome | Vì sao chọn |
|---|---|---|---|---|---|
| 1 | **Activation 7 ngày** | % người xem hết ≥1 video (≥90%) trong 7 ngày kể từ ngày học đầu tiên | 04 `cac_doan_da_xem`, `thoi_diem_vn`; 03 `do_dai_giay`; mốc bắt đầu từ 04, 05, 08 | Output (chỉ báo sớm) | Ngày tạo tài khoản là ngày nhập danh sách lớp, không phải ngày bắt đầu học. Xem hết video đầu tiên là lần đầu người học nhận được nội dung bài. |
| 2 | **Số ngày học mỗi tuần** | Số ngày có hành động học (phát video có đoạn, gửi tin tự viết, sổ được nhận xét) trong một tuần | 04, 05, 08 | Output (engagement, tần suất) | Đi theo nhịp tuần ở Chặng 1. Đếm ngày thay vì phút xem, vì để video chạy ở tab khác cũng sinh ra phút xem. |
| 3 | **Retention tuần 1** | % người có ngày học ở tuần ngay sau tuần đầu tiên (6 thành phần ở dưới) | 04, 05, 08 | Outcome | Người học quay lại theo nhịp buổi học là dấu hiệu sản phẩm có ích. |
| 4 | **North Star: người học chủ động/tuần** | Số người trong tuần vừa xem hết ≥1 video vừa tự diễn đạt ít nhất một lần: tin tự viết không bị AI từ chối, hoặc một ý trong sổ được Snoop nhận xét | 04, 03, 05 (`cau_hoc_vien_viet`, `cau_ai_tra_loi`), 08 `so_hieu_bai_reviewed` | Outcome (gần nhất có thể với "hiểu bài") | Nối thẳng với core action ở Chặng 1. Gian bằng cách đẩy số tin nhắn không làm số này tăng, vì cần cả xem hết lẫn tự diễn đạt. |
| 5 | **Xem hết video** (tính năng video) | % cặp người × video đã phát ≥90% thời lượng, đoạn trùng tính một lần | 04 `cac_doan_da_xem`, 03 `do_dai_giay` | Output | Chỉ số chính của tính năng video. Dùng phần đã phát, không dùng `video_ended` (ngã rẽ N3). |
| 6 | **Dùng trợ giảng AI** (tính năng AI) | % người hoạt động gửi ≥1 tin tự viết; không tính tin do bấm nút | 05 `cau_hoc_vien_viet` | Output | Tin bấm nút chiếm 31,8% số tin, tính vào sẽ thổi số lên. Mức chủ động của tin đo thêm ở Chặng 3. |
| 7 | **Người viết Sổ hiểu bài** (tính năng sổ) | % người hoạt động từ 17/11 viết ≥1 ý; kèm % ý được nhờ nhận xét ≥2 lần (viết lại) | 07 `ma_hv`, `so_lan_nho_nhan_xet`; mốc 17/11 | Outcome (tự giải thích lại bài) | Viết lại bài bằng lời mình là hành vi gần nhất với hiểu bài mà log ghi được. |
| 8 | **Canh chừng: AI từ chối "ngoài bài"** | % tin tự viết mà AI từ chối trả lời vì "ngoài bài" (luật chữ trên `cau_ai_tra_loi`, hàm `refusal` trong `common.py`; không tính câu AI vẫn bổ sung kiến thức, tách riêng câu AI hỏi lại vì tin mơ hồ); kèm độ trễ p90 | 05 `cau_ai_tra_loi`, `do_tre_ms` | Canh chừng | Muốn người học hỏi nhiều hơn thì AI phải trả lời được. Từ chối nhầm làm người học bỏ hỏi. |

**Activation:** sự kiện bắt đầu = ngày học đầu tiên (ngày đầu có phát video, tin tự viết hoặc sổ được nhận xét, từ 07/10) · sự kiện activation = lần đầu xem hết một video (≥90%) · khung thời gian = 7 ngày, tính tới lúc phần đã phát **lần đầu vượt 90%**. Chỉ tính người có ngày học đầu tiên ≤ 23/11, để ai cũng có đủ 7 ngày quan sát. Giới hạn: ngày học đầu tiên chỉ xét từ 07/10, nên 19/384 người có dấu vết sớm hơn bị coi là bắt đầu muộn hơn thực tế.

**Retention (6 thành phần):**
1. Ai: 595 người hoạt động 07/10–30/11, đã bỏ `dev` và `labcoach-k3`.
2. Mốc bắt đầu: tuần (thứ Hai đến Chủ nhật) có ngày học đầu tiên của người đó, gọi là tuần 0. Không dùng ngày tạo tài khoản.
3. Hành vi tính là quay lại: có ít nhất một ngày có hành động học (phát video có đoạn, gửi tin tự viết, sổ được nhận xét). Chỉ đăng nhập hay mở màn thì không tính.
4. Nhịp: tuần, theo kết luận ở Chặng 1.
5. Kỳ đo: tuần 1, tuần 2, tuần 3 sau tuần 0. Bỏ tuần chứa 30/11 vì data mới có 1 ngày của tuần đó.
6. Mẫu số: người có tuần 0 đủ sớm để quan sát trọn kỳ k. Kỳ 1: tuần 0 ≤ tuần 16/11, gồm 380 người.

**North Star:** người học chủ động/tuần (22 người tuần 23/11, 45 người tuần 16/11, 55 người tuần 09/11) · **Chỉ báo sớm:** activation 7 ngày (45,6%) · **Chỉ số canh chừng:** % tin tự viết bị AI từ chối (10,1%), độ trễ p90 (4,7 giây)

## Ba giả thuyết
1. Người học tự viết hỏi AI ngay trong tuần đầu thì quay lại tuần sau nhiều hơn người không hỏi, vì được gỡ chỗ vướng nên không bỏ dở.
2. Người học viết Sổ hiểu bài thì xem hết video nhiều hơn người không viết, vì phải xem kỹ mới viết lại được ý chính.
3. Phần lớn tin người học gửi AI là bị động (bấm nút, đáp ngắn, cộc lốc), không phải hỏi đào sâu hay nêu ý riêng, vì AI và các nút gợi ý chủ động mời người học nói trước. Giả thuyết này kiểm ở Chặng 3.

## Lọc tài khoản (Bước 2)

Đọc `01_learners.csv` theo `nhom_lop` × `khoa`, đếm số tài khoản có dấu vết và số tin ở từng nhóm. Mọi cột tính trong cùng khoảng **07/10–30/11** (`forks.py`, phần N1):

| Nhóm | TK | Có dấu vết | Tin gửi AI | Quyết định |
|---|---|---|---|---|
| AI20K Level 3-4 | 721 | 487 | 1.585 | Giữ (lớp hiện tại) |
| AI20K Level 2 | 362 | 17 | 2 | Giữ |
| 3A, 3B (K4) | 657 | 84 | 49 | Giữ (khoá cũ, vẫn là người học) |
| 2A, 2B | 296 | 0 | 0 | Giữ (không ảnh hưởng số, vì không có dấu vết) |
| **dev** | 5 | 3 | 73 | **Bỏ.** Tên nhóm là đội phát triển. Tính trên toàn bộ data, hai tài khoản nhắn nhiều thứ nhất và thứ ba (81 và 53 tin) nằm ở đây; một tài khoản có 873 dấu vết video. Có tin hỏi chuyện ngoài khoá học để thử AI (T00003). |
| **labcoach-k3** | 21 | 0 | 0 | **Bỏ.** Tài khoản coach, không phải người học. Không có dấu vết nên không đổi số, nhưng làm phình mẫu số "tổng tài khoản". |
| (không ghi) | 53 | 7 | 20 | **Giữ.** 47 tài khoản tạo cùng ngày 15/09 (giống một đợt nhập lớp). Tin nhắn là câu hỏi bài học thật (T00466), không có dấu hiệu thử hệ thống. |

Đã kiểm thêm hai điều:
- Không mã người học nào trong file 02–08 nằm ngoài `01_learners.csv`.
- Tìm tin có chữ "test", "uat", "system prompt", "lời dặn" (không phân biệt hoa thường, 07/10–30/11, đã bỏ `dev`) ra 42 tin, đều thuộc lớp `AI20K Level 3-4`, là người học thử phá AI. Các tin này được xử lý bằng nhãn `ngoai_bai` ở Chặng 3, không bỏ cả tài khoản.

Có một tài khoản hành vi lạ nhưng vẫn giữ: HV0C9965 (Level 3-4) có 2.221 dấu vết video và 72 tin, nhưng cả 72 tin đều do bấm nút, gửi trong 2 ngày 23–24/11. Đếm thô thì người này đứng đầu về hỏi AI. Tài khoản này không bị lọc, vì luật tách tin bấm nút (nhãn `bam_nut`, Chặng 3) đã xử lý được.

**Số đổi bao nhiêu khi lọc** (khoảng 07/10–30/11):

| | Giữ hết | Bỏ dev + labcoach (chọn) | Bỏ thêm (không ghi) |
|---|---|---|---|
| Tài khoản | 2.115 | 2.089 | 2.036 |
| Người hoạt động | 598 | 595 | 588 |
| Tin gửi AI | 1.729 | 1.656 | 1.636 |
| Tin tự viết | 1.190 | 1.130 | 1.110 |
| Tin TB mỗi người có hỏi AI | 8,23 | 7,96 | 7,98 |

Bỏ `dev` chỉ bớt 3 người hoạt động nhưng bớt 73 tin (4%). Với các số đếm tin và danh sách "người dùng tích cực nhất", lọc hay không lọc khác nhau rõ.

## Năm ngã rẽ (Bước 3)

| # | Ngã rẽ | Phương án chọn | Số | Phương án bỏ | Số | Vì sao chọn |
|---|---|---|---|---|---|---|
| N1 | Lọc tài khoản | Bỏ `dev` và `labcoach-k3`, giữ `(không ghi)` | 595 người hoạt động, 1.130 tin tự viết | (a) Giữ hết · (b) bỏ thêm `(không ghi)` | (a) 598 người, 1.190 tin tự viết · (b) 588 người, 1.110 tin | `dev` và `labcoach` có bằng chứng ở tên nhóm và hành vi. `(không ghi)` có tin học thật; bỏ họ chỉ vì thiếu tên nhóm là bỏ người học thật. Bỏ hay giữ nhóm này đổi số rất ít (7 người). |
| N2 | Ai là người hoạt động, trong khoảng thời gian nào | Có dấu vết ở bất kỳ file 02, 04, 05, 06, 08 trong **07/10–30/11**, khoảng mà mọi file chính đều đang ghi | 595 người | Có dấu vết ở bất kỳ file nào trong **toàn bộ data 10/09–30/11** | 683 người | 88 người chỉ có dấu vết trước 07/10, phần lớn là tin chat tháng 9 (file 05 ghi từ 16/09, file 04 từ 06/10). Đưa họ vào mẫu số video thì tỷ lệ xem hết thấp giả, vì video của họ không được ghi. Trong cửa sổ đã chọn, không có ai chỉ có chat mà không có phiên hay video, nên câu "chỉ có chat thì sao" không đổi số. |
| N3 | Thế nào là xem hết (và một lượt xem là gì) | Lượt = **cặp người × video**. Xem hết = **phần đã phát ≥90% thời lượng, đoạn trùng tính 1 lần** | 2.033/4.950 = **41,1%** cặp | (a) Lượt = mỗi lần mở · (b) có sự kiện `video_ended` · (c) cộng thẳng các đoạn ≥90% · (d) ngưỡng 80% hoặc 95% | (a) 9.710 lần mở, gần gấp đôi số cặp · (b) 1.981/4.950 = 40,0% · (c) 2.091 = 42,2%, có 947 cặp ra trên 100% · (d) 42,3% và 39,5% | Hai số 40,0% và 41,1% gần nhau nhưng **không cùng người**. 100 cặp có `video_ended` mà chỉ phát trung vị 41% video (tua tới cuối). 152 cặp phát ≥90% mà không có `video_ended` (đóng ở mấy giây cuối). Mỗi lần mở là một lượt thì người mở lại 5 lần bị đếm 5 lần. Cộng thẳng thì xem lại một đoạn được tính như xem đoạn mới. |
| N4 | Ai dùng Sổ hiểu bài, mẫu số | Dùng = **viết ≥1 ý** (có dòng ở file 07). Mẫu số = **người hoạt động từ 17/11** | 27/317 = **8,5%** | (a) Dùng = mở tab sổ · (b) mẫu số = mọi tài khoản · (c) mẫu số = người hoạt động 07/10–30/11 | (a) 115/317 = 36,3% · (b) viết: 27/2.089 = 1,3% · (c) viết: 27/595 = 4,5% | Mở tab sổ không phải dùng sổ (115 người mở, 27 người viết). Sổ ra mắt 17/11, nên người chỉ học trước 17/11 chưa từng thấy sổ; chia cho họ là bất công với tính năng mới. |
| N5 | Thế nào là quay lại | Đếm **số ngày có hành động học** | ≥2 ngày: 230/595 = 38,7% · Retention tuần 1: 130/380 = **34,2%** | Đếm **số phiên** (`session_started`) | ≥2 phiên: 330/595 = 55,5% · Retention tuần 1 theo phiên: 142/518 = 27,4% | Phiên đo việc mở app, không đo việc học: mở app, đăng nhập lại hay mở trên máy thứ hai cũng thành phiên mới. 29 người chỉ có 1 phiên nhưng học trong ≥2 ngày (để tab mở nhiều ngày). 11 người có hoạt động học mà không có phiên nào. |

## Kiểm tay 10 cặp người × video (Bước 4)

Lấy ngẫu nhiên 10 cặp có `video_opened` (`sample(10, random_state=7)`, `work/analysis/handcheck.py`), đọc từng dòng dấu vết trong `04_video_events.csv` (bản in ở `work/analysis/out/handcheck_traces.txt`), tự kết luận rồi so với luật.

Khớp **10/10** (Nguyên đọc tay lại cả 10 cặp, 04/12). Trong 10 cặp, luật nói 3 cặp xem hết (phát 100%, có `ended`) và 7 cặp chưa xem hết. Kết luận đọc tay cũng vậy. Hai cặp đáng chú ý dù vẫn khớp:
- Cặp 2 (HV19791F × d05-r2-v01) mở video 5 lần trong 13 ngày, có 2 lần chuyển tab sau 4 phút nhưng `cac_doan_da_xem` trống: mở mà không phát gì. Đếm theo lần mở thì người này có 5 lượt xem.
- Cặp 1 (HVA1DD95) phát 0–16,9 giây rồi rời trang (`unmount`).

Mẫu ngẫu nhiên toàn ca dễ, nên kiểm thêm 4 ca khó (`work/analysis/out/handcheck_extra.txt`):
- HVB1439D × d08-r1-v02: tua 4 lần trong 10 giây tới giây 171,5/182,4, có `video_ended`. Luật nói chưa xem hết (6%), đọc tay cũng vậy. **Phương án "dùng `video_ended`" sai ở ca này.**
- HV17810A × d09-r2-v02: tua qua 0–124 giây rồi xem phần cuối, có `ended`, phát 43%. Luật và đọc tay khớp: chưa xem hết.
- HVD29C27 × d27-r1-v05: mở từ giây 279,7 (xem tiếp chỗ cũ) rồi xem tới cuối, phát 40% trong data. Luật nói chưa xem hết, nhưng **đọc tay không chắc**: phần đầu có thể đã xem trước 06/10, khi file 04 chưa ghi. Đây là giới hạn của luật.
- HV0C9965 × d02-r2-v02: tua lùi về đoạn 5,7–11 giây nhiều lần. Cộng thẳng ra 216%, lấy hợp các đoạn ra 100%. Phương án cộng thẳng sai ở ca này.

## Đối chiếu với AI (Bước 4)

Hỏi một AI agent mới (Claude Sonnet 5.5, không có ngữ cảnh của nhóm, chỉ được đọc thư mục `data/`, chạy trên máy, không gửi data ra ngoài) đúng hai câu dưới đây.

**Câu hỏi 1:** "Bao nhiêu % người học xem hết video?"
- Câu trả lời của AI (dán nguyên):
  > **Xem hết video: khoảng 31% người học.** Trong 591 người đã mở ít nhất một video, có 184 người xem hết ít nhất một video. Nếu lấy mẫu số rộng hơn, tức 683 người có hoạt động bất kỳ trong app, con số là 27%.
  >
  > Mẫu số là người có hoạt động, không phải 2.115 tài khoản. Có 2.115 tài khoản nhưng chỉ 683 người xuất hiện trong bất kỳ file log nào. Có đợt tạo hàng loạt 1.083 tài khoản trong một ngày (5/11) mà phần lớn không thấy hoạt động. Nếu chia cho cả 2.115, con số sẽ thấp giả tạo (xem hết video khoảng 9%, dùng AI khoảng 14%). Tôi cũng loại 5 tài khoản nhóm "dev" (2 tài khoản trong số đó là nội bộ dùng rất nhiều).
  >
  > **Xem hết video:** tôi lấy các đoạn đã xem của từng người trên từng video (file 04), gộp phần trùng lặp, rồi chia cho độ dài video (file 03). "Xem hết" nghĩa là người đó phủ từ 90% độ dài video trở lên, ở ít nhất một video.
  >
  > Con số xem hết video khá nhạy với định nghĩa. Ngưỡng 80% cho 197 người, ngưỡng 100% cho 171 người. Nếu tính theo nút "kết thúc video" của trình phát thì được 36% (212 người), nhưng sự kiện này đôi khi bật mà người đó không thực sự xem đủ nên tôi không dùng.
  > Theo từng cặp người–video, tỷ lệ xem hết là 33% (1.664 trên 4.982 cặp).
  > Hai nhóm lớp khác nhau rõ: nhóm "AI20K Level 3-4" có 36% xem hết, các nhóm còn lại chỉ 7–15%, nhưng nhóm này chiếm 484 trong 591 người, nên con số chung do nhóm này quyết định.
- Số của chúng tôi: **41,1% cặp người × video** (2.033/4.950); theo người: 197/595 = 33,1% người hoạt động có xem hết ≥1 video.
- Khác ở đâu, vì sao, bên nào đúng hơn theo tiêu chí nào:
  - **Giống:** AI tự chọn đúng luật gộp đoạn trùng, ngưỡng 90%, không dùng `video_ended`, và tự bỏ nhóm `dev`. AI nhìn ra các ngã rẽ.
  - **Khác 1, đơn vị:** AI trả lời theo **người** ("xem hết ít nhất một video"). Ngưỡng này quá dễ: xem hết 1 trên 20 video cũng tính là "xem hết". Nhóm báo theo **cặp người × video** và để số theo người làm số phụ.
  - **Khác 2, khoảng thời gian:** AI không cắt cửa sổ thời gian và không bỏ `labcoach-k3`. Mẫu số 683 của AI gồm 88 người chỉ hoạt động trước khi file video bắt đầu ghi, nên 27% thấp giả.
  - **Khác 3, AI ra một số không kiểm lại được:** "33% cặp (1.664/4.982)" lệch 369 cặp so với luật mà AI tự mô tả. Nhóm chạy lại đúng luật đó với cùng phạm vi (bỏ `dev`, toàn thời gian) thì ra 2.033/4.951. Thử thêm ba biến thể (chỉ cặp có mở, phiên mở phủ nhiều nhất, ngưỡng 100%) ra 2.033, 1.999 và 1.854, đều không ra 1.664. AI không giải thích được con số này.
  - Bên đúng hơn theo tiêu chí "kiểm lại được bằng luật đã nêu" và "tử số, mẫu số cùng nhóm người, cùng thời gian" là số của nhóm. Số theo người của AI (31%) gần với số theo người của nhóm (33,1%) và đúng hướng.

**Câu hỏi 2:** "Bao nhiêu % người học dùng trợ giảng AI?"
- Câu trả lời của AI:
  > **Dùng trợ giảng AI: khoảng 43% người học.** Trong 683 người có hoạt động, có 297 người từng nhắn trợ giảng. Nếu chỉ tính nhóm đã mở video, con số là 37%.
  > **Dùng trợ giảng AI:** người có ít nhất một tin nhắn gửi trợ giảng trong file 05, gồm câu hỏi, trả lời thảo luận và gọi tên AI. Tôi không tính file 06. Đó là các lần bạn học AI tự lên tiếng, không phải người học chủ động dùng.
  > Log video bắt đầu ghi từ 6/10, còn log chat với trợ giảng từ 16/9, nên hai tỷ lệ này không cùng cửa sổ thời gian. Tỷ lệ dùng AI hơi bị đẩy lên so với tỷ lệ xem video.
- Số của chúng tôi: **29,9%** (178/595 người hoạt động gửi ≥1 tin tự viết). Nếu tính cả tin bấm nút: 35,0% (208/595).
- Khác ở đâu, vì sao:
  - **AI tính cả tin do app tự điền khi bấm nút.** 31,8% số tin (526/1.656) là câu "giải thích giúp mình đoạn này…" hoặc "Vì sao mình chọn sai câu này?". Người chỉ bấm nút chưa tự hỏi AI lần nào. AI không nhận ra loại tin này. Riêng phần này đẩy số lên 5 điểm %.
  - **AI lấy chat từ 16/09.** AI tự nêu là lệch cửa sổ thời gian nhưng vẫn đưa 43% làm con số chính. Tử số gồm người chat tháng 9 mà mẫu số video không có, nên đúng kiểu lỗi "tử số và mẫu số khác khoảng thời gian".
  - Bên đúng hơn: số của nhóm, theo tiêu chí "đo người học chủ động dùng AI" và "tử số, mẫu số cùng cửa sổ". AI làm tốt ở chỗ tự loại file 06 và tự cảnh báo lệch cửa sổ thời gian.

## Dashboard (Bước 5)

**Ảnh dashboard:** `dashboard/dashboard.png` (ảnh thẻ giải trình: `dashboard/dashboard-giai-trinh.png`) · **Nguồn:** `dashboard/dashboard.html`, đọc số từ `dashboard/dash_data.json` do `analysis/dash_data.py` tính (chỉ có số đã tổng hợp). Mở bằng trình duyệt; có lọc theo nhóm lớp, nút "Số này từ đâu?" trên mỗi thẻ, và bảng ngã rẽ bật/tắt được.

**Cách chọn dashboard:** nhóm dựng 3 bản thử, mỗi bản một hướng (A: trả lời sếp trong 30 giây; B: khám phá có lọc và tab; C: bảo vệ số với ngã rẽ và thẻ giải trình), so ưu nhược ở `dashboard/protos/README.md`, rồi chọn kết hợp: lấy C làm nền, thêm ô trả lời sếp và đường xu hướng của A, thêm bảng so sánh 4 nhóm lớp của B. Bỏ mức đổi so với tuần trước của A vì nó gây hiểu nhầm: video mở gần cuối kỳ chưa kịp xem hết nên tuần cuối luôn trông như giảm.

### A. Tổng quan (tối đa 6 thẻ)

| Thẻ | Con số | Định nghĩa | Mẫu số | Output hay outcome |
|---|---|---|---|---|
| North Star: người học chủ động/tuần | **22** (tuần 23/11); tuần 16/11: 45; tuần 09/11: 55 | Trong tuần, vừa xem hết ≥1 video vừa tự diễn đạt (tin tự viết không bị từ chối, hoặc ý trong sổ được nhận xét) | Số người có ngày học trong tuần đó: 139 (23/11), 142 (16/11), 265 (09/11) | Outcome |
| Activation 7 ngày | **45,6%** (175/384) | Xem hết ≥1 video trong 7 ngày kể từ ngày học đầu tiên | 384 người có ngày học đầu tiên ≤ 23/11 | Output |
| Retention tuần 1 | **34,2%**; tuần 2: 19,3% | Có ngày học ở tuần ngay sau tuần đầu | 380 người có tuần đầu ≤ 16/11 (tuần 2: 342) | Outcome |
| Xem hết video | **41,1%**; trước 17/11: 38,2% → từ 17/11: 47,3% | Cặp người × video phát ≥90% thời lượng, đoạn trùng tính 1 lần | 4.950 cặp người × video có dấu vết | Output |
| Dùng trợ giảng AI | **29,9%**; 31,8% số tin là do bấm nút | Gửi ≥1 tin tự viết, không tính tin bấm nút | 595 người hoạt động | Output |
| Canh chừng: AI từ chối "ngoài bài" | **10,1%** (114/1.130); thêm 1,8% AI hỏi lại vì tin mơ hồ; độ trễ p50 2,4 giây, p90 4,7 giây | Tin tự viết mà AI từ chối trả lời vì "ngoài bài" (luật chữ trên `cau_ai_tra_loi`; câu "Phần này ngoài bài giảng, mình bổ sung: …" là AI vẫn trả lời nên không tính) | 1.130 tin tự viết | Canh chừng |

### B. Theo tính năng
- **Video:** người học bỏ dở ở đâu? Ở mốc 0–5% độ dài, 89,4% cặp có phát; tới mốc 90–95% còn 72,3%; mốc cuối còn 67,6%. Số người xem giảm đều dọc video, không có một chỗ tụt mạnh, trừ 5% cuối (đóng video khi phần kết luận còn chạy). n = 2.945 cặp có phát ít nhất một đoạn.
- **Trợ giảng AI:** hỏi lúc nào, ở đoạn nào? Trong 852 tin tự viết nối được với video, **27,7% hỏi ở 10% đầu video** (236 tin) và **23,6% ở 10% cuối** (201 tin). Đoạn giữa video mỗi khúc 10% chỉ có 3,8–8,6% số tin. Ngày học 1 đông nhất (86 tin ở 10% đầu). Trong 236 tin ở 10% đầu, **189 tin gửi ở đúng giây 0**, tức trước khi bấm phát, từ 55 người; riêng HV2F457E gửi 32 tin. Người học hỏi trước khi xem (bài nói gì, định nghĩa) và khi xem xong (xin giải thích lại), ít khi dừng giữa chừng để hỏi.
- **Sổ hiểu bài:** từ 17/11, mỗi ngày 4–11 người mở sổ nhưng thường chỉ 0–2 người viết. Riêng 26/11 có 5 người viết, 27/11 có 45 người mở và 9 người viết. Tổng cộng 27/317 người hoạt động từ 17/11 viết ít nhất một ý (8,5%). Trong 103 ý đã viết, 37 ý được nhờ nhận xét ≥2 lần (35,9%): ai đã viết thì hay viết lại sau khi nhận xét.

### C. Phân nhóm người dùng (điền ở Chặng 4)

Xem `4-segments.md` và phần C trên dashboard.

### Ba insight

| # | Điều thấy (có số) | Vì sao có thể như vậy | Nên làm gì hoặc kiểm gì tiếp |
|---|---|---|---|
| 1 | Người tự viết hỏi AI ngay trong tuần đầu quay lại tuần sau **44,0%** (51/116), người không hỏi chỉ **29,9%** (79/264). Nhưng chỉ xét người đã xem hết ≥1 video trong tuần đầu thì khoảng cách thu hẹp: **56,0%** (42/75) so với **49,4%** (41/83). | Phần lớn khoảng cách 14 điểm % đến từ việc người hỏi AI vốn chăm hơn (xem hết video nhiều hơn). Khi so người cùng mức chăm, hỏi AI chỉ còn gắn với 6,6 điểm % retention, và mỗi nhóm chỉ khoảng 80 người, nên chưa đủ để nói hỏi AI làm người học quay lại. | Thử A/B: nhắc người mới hỏi Snoop một câu ở cuối video đầu tiên, đo retention tuần 1 giữa hai nhóm. Đây là cách duy nhất tách được tác động của AI khỏi độ chăm. |
| 2 | Tỷ lệ xem hết tăng từ **38,2%** (1.291/3.382 cặp) trước 17/11 lên **47,3%** (742/1.568) từ 17/11. Nhưng người viết sổ xem hết **48,4%** (93/192), người không viết **47,2%** (649/1.376), gần như bằng nhau. | Tăng sau 17/11 không đến từ Sổ hiểu bài: người viết sổ không xem kỹ hơn người khác. Có thể do lớp Level 3-4 đang vào nhịp, hoặc video các ngày sau ngắn hơn. | So cùng một người trước và sau 17/11, và so theo độ dài video, để tách tác động của nội dung khỏi tác động của tính năng. |
| 3 | **10,1%** tin tự viết (114/1.130) bị AI từ chối vì "ngoài bài", trong đó có câu hỏi về chính nội dung khoá học: T00527 hỏi "AI là gì" trong khoá AI vẫn bị từ chối. Cùng lúc, 189 tin được gửi ở giây 0 của video, trước khi bấm phát. | Người học hỏi "bài này nói gì" trước khi xem, nhưng Snoop chỉ trả lời theo đoạn đang dừng (câu trả lời ở T00024 nói chỗ được hỏi "nằm ngoài video đang dừng"), nên từ chối cả câu hỏi về bài. Luật đếm từ chối phải sửa hai lần: bản đầu ra 13,1% vì bắt cả 100 câu "Phần này ngoài bài giảng, mình bổ sung: …" (AI vẫn trả lời); bản hai ra 6,7% vì sót cách nói hay gặp nhất "mình chỉ trả lời trong phạm vi bài đang học". Đọc tay từng nhóm câu mới ra 10,1%, tách thêm 20 câu AI hỏi lại vì tin mơ hồ. | Cho Snoop đọc được tóm tắt cả bài khi người học ở giây 0 hoặc cuối video. Theo dõi tỷ lệ từ chối hằng tuần như chỉ số canh chừng. |

Giả thuyết ở Bước 1 được kiểm: đúng, sai, hay chưa đủ data?
- **Giả thuyết 1: chưa đủ data.** Khoảng cách 14 điểm % thu hẹp còn 6,6 điểm % khi so người cùng đã xem hết video tuần đầu (insight 1). Muốn nói nhân quả cần thử A/B.
- **Giả thuyết 2: sai.** Người viết sổ xem hết 48,4%, người không viết 47,2% (insight 2). Mới có 27 người viết, nên cũng chưa đủ lớn để kết luận chắc.
- **Giả thuyết 3:** kiểm ở Chặng 3 (`3-labeling/agreement.md`, phần phân bố nhãn).
