# Chặng 4 · Phân nhóm, pro user, trả lời sếp

Code: `work/analysis/segments.py`. Mẫu số: 595 người hoạt động 07/10–30/11 (đã bỏ `dev`, `labcoach-k3`).

## Định nghĩa nhóm

Chia theo hai trục, đều là số đếm hành vi:
- **Độ đều đặn:** số ngày có hành động học (phát video có đoạn, gửi tin tự viết, sổ được nhận xét).
- **Mức chủ động:** số tin tự viết gửi AI (bỏ tin do bấm nút) và số ý viết trong Sổ hiểu bài.

Số video xem hết **không** dùng để chia nhóm, để còn dùng nó so sánh giữa các nhóm.

| Nhóm | Định nghĩa (tính được) | Số người | % trên người hoạt động |
|---|---|---|---|
| Ghé qua | Dưới 3 ngày học | 463 | 77,8% |
| Học đều | ≥3 ngày học, dưới 5 tin tự viết, không viết sổ | 82 | 13,8% |
| Học chủ động (pro user) | ≥3 ngày học **và** (≥5 tin tự viết **hoặc** viết ≥1 ý sổ) | 50 | 8,4% |

Độ nhạy của ngưỡng: hạ xuống ≥2 ngày học và ≥3 tin thì ba nhóm thành 365 / 144 / 86 người. Nhóm học chủ động gần gấp đôi, nên kết luận về "nhóm nhỏ" phụ thuộc ngưỡng; bảng so sánh dưới đây chỉ tính với ngưỡng chính.

Đã kiểm nhóm pro user không lẫn tài khoản test, UAT, nội bộ:
- 49 trên 50 người thuộc lớp `AI20K Level 3-4`, 1 người thuộc `3B`. Không ai thuộc `dev`, `labcoach-k3` hay `(không ghi)`.
- Không ai "nhiều" chỉ nhờ bấm nút, vì tin bấm nút không được đếm. Tài khoản HV0C9965 có 72 tin gửi AI, đều do bấm nút trong 2 ngày. Đếm thô thì người này đứng đầu nhóm hỏi AI, nhưng theo luật của nhóm thì người này thuộc "Ghé qua".
- Không ai "nhiều" vì để video chạy ở tab khác: thời gian không được dùng để chia, chỉ dùng số ngày và số tin.

## So sánh ba tính năng giữa các nhóm

| Nhóm | Video (tỷ lệ cặp xem hết · video xem hết TB) | Trợ giảng AI (% có tin tự viết · tin tự viết TB · % trả lời bạn học AI · tin bấm nút TB) | Sổ hiểu bài (% viết ≥1 ý) |
|---|---|---|---|
| Ghé qua | 15,3% · 0,7 | 21,6% · 0,9 · 3,5% · 0,4 | 3,2% |
| Học đều | 62,3% · 12,5 | 36,6% · 0,9 · 6,1% · 2,0 | 0% |
| Học chủ động | 60,1% · 13,4 | 96,0% · 12,6 · 40,0% · 3,9 | 24,0% |

Chỉ cột **Video** là độc lập với cách chia nhóm. Các cột AI và sổ khác nhau phần lớn **do chính định nghĩa**: nhóm học đều có 0% viết sổ và nhóm học chủ động có 96% hỏi AI là vì ngưỡng chia đã như vậy, không phải phát hiện. Phát hiện thật nằm ở cột video: nhóm học chủ động xem hết video **không nhiều hơn** nhóm học đều (60,1% so với 62,3%). Hỏi AI nhiều hay viết sổ không đi kèm việc xem kỹ hơn.

## Chân dung 4 pro user (mỗi người đọc 2)

Chọn 4 người theo điểm "tin tự viết + 3 × ý sổ + ngày học" trong nhóm học chủ động, lấy 4 kiểu hành vi khác nhau. Nhãn A của **toàn bộ** 174 tin của 4 người do model gắn (prompt v1, `3-labeling/prompt.md`). Tự chấm 5 câu trả lời của AI cho mỗi người, ưu tiên các câu AI từ chối.

| Mã | Học lúc nào, bao lâu một lần | Hỏi gì, ở đâu | Nhãn A của các tin (bao nhiêu tin mỗi mức) | Sâu thật hay chỉ nhắn nhiều | Dùng AI để hiểu hay để lấy đáp án | Chấm 5 câu trả lời của AI | Người đọc |
|---|---|---|---|---|---|---|---|
| HVFE6ABE | 13 ngày học (có dấu vết trên 15 ngày, 09–25/11); dồn vào 8 giờ sáng và 22–23 giờ | 51 tin, ngày học 1–11; hỏi giữa video (trung vị giây 178). Nhãn B: giải thích lại 18, khái niệm 14, làm bài 11 | bam_nut 33 · tu_hoi 8 · hoi_sau 4 · neu_y_rieng 5 · dap_ngan 1. Trong 33 tin `bam_nut`: 28 tin có khuôn nút cũ, 1 tin nút thứ 3 (T01877), 1 tin chép nguyên câu gợi ý trên slide (T01425); 3 tin model đoán sai, thực ra tự viết (T00830, T01415, T01416; Huy mở app kiểm) | **Sâu, nhưng ở Sổ hiểu bài, không ở chat.** 19 ý trong sổ, 29 lần nhờ nhận xét; xem hết 53/57 video. Chat với AI phần lớn qua nút gợi ý | Để hiểu: bấm nút hỏi một câu trên slide rồi tự hỏi tiếp về cùng ý (T01430, rồi T01431, T01433); tự đặt so sánh để kiểm ý mình (T01491, T01681) | **2/5 đạt.** Đạt: T01430, T01491 trả lời đúng và rõ. Không đạt: T00833 **từ chối nhầm**, nói bài "chỉ giới thiệu lớp học" dù một phút trước (T00832) vừa giải thích chính hai khái niệm đó; T01707 hỏi cách tính confusion matrix, AI lặp lại lời giải câu quiz trước; T01877 hỏi về AI, ML và LLM, AI trả lời về sampling. Chọn 2 câu tốt và cả 3 câu lỗi gặp khi đọc hết 51 tin | Tuấn |
| HV949369 | 7 ngày học (dấu vết trên 8 ngày), hai đợt 08–12/11 và 22–26/11, phần lớn 22 giờ đến 0 giờ (thêm một buổi chiều 26/11) | 36 tin, ngày học 1–5; hỏi giữa video (trung vị giây 141). Nhãn B: khái niệm 12, định hướng (tóm tắt) 11 | bam_nut 7 · dap_ngan 4 · tu_hoi 16 · hoi_sau 4 · neu_y_rieng 5. Trong 7 tin `bam_nut`, 2 tin có khuôn nút; 5 tin model đoán là chép câu gợi ý (T00670, T00671, T00674, T00675, T00683) | **Sâu ở đêm đầu, sau đó chủ yếu xin tóm tắt.** Đêm 08–09/11: hỏi lần lượt từng ý (T00677, T00678), tự nêu ví dụ (T00669), trả lời bạn học AI có lý do (T00660, T00676). 7 tin còn lại (12/11, 22–26/11) đều là "tóm tắt phần này", có tin gửi ở giây 13–20 của video (T01906, T01781), nhưng vẫn xem hết các video đó. Xem hết 23/25 video | Để hiểu: hỏi khái niệm rồi hỏi tiếp. Về sau dùng AI để tóm tắt nhiều hơn để hỏi (12/36 tin là xin tóm tắt) | **4/5 đạt:** T00663, T00698 giải thích và tóm tắt đúng; T00697 hỏi lại khi câu hỏi mơ hồ; T01172 tóm tắt đúng đoạn. Không đạt: T00669 người học tự nêu ví dụ, AI tưởng là trả lời quiz rồi mới xác nhận ý | Tuấn |
| HV2CCF09 | 4 ngày học (dấu vết trên 5 ngày, 10–17/11; toàn bộ chat dồn vào 2 buổi 11/11 và 15/11), hai khung 9–10 giờ và 22–23 giờ | 38 tin (0 bấm nút), ngày học 3, 5, 8: 30 tin trả lời bạn học AI + 8 tin `question` (nhưng 5/8 thực chất là trả lời tiếp AI ở ô chat chung như T01002, T01011; chỉ 3 tin hỏi giữa video Ngày 3: T00978, T00979, T00983). Nhãn B: trao đổi ý 35 | dap_ngan 23 · tu_hoi 3 · hoi_sau 1 · neu_y_rieng 11 | **Sâu vừa phải, đào sâu rõ khi AI hỏi gặng.** Lượt đầu hay đáp ngắn, nhưng tranh luận chuỗi 2–4 lượt và nêu lý do thực tế (T00981, T01005, T01422, T01441), dám phản biện (T01001) và nói thẳng "mình ko biết" (T01420); xem hết 21/24 video (đều 100%) | Để hiểu: tranh luận với bạn học AI để AI chỉ ra chỗ thiếu và chốt bài | 4/5 tốt, 1/5 lỗi ngữ cảnh (0 từ chối nhầm): T00978, T00981, T01422, T01441 trả lời đúng, chỉ rõ phần thiếu hoặc phạm vi bài. **T00980 lỗi ngữ cảnh:** học viên gõ đúng "ở mức B" nhưng Snoop vẫn nói "chỗ bạn chọn C", lặp lại khung câu T00979 | Huy |
| HV2F457E | 6 ngày học (có dấu vết trên 15 ngày, 10–28/11: nhiều ngày chỉ mở video mà không phát đoạn nào), dồn vào 20 giờ | 49 tin, **34 tin ở giây 0** (trước khi phát video), ngày học 1, 3, 6, 7. Nhãn B: khái niệm 17, khác 17 | coc_loc 8 · ngoai_bai 11 · bam_nut 2 · tu_hoi 22 · hoi_sau 4 · neu_y_rieng 2 | **Hỗn hợp, nghiêng về hỏi nhanh/tra cứu.** Có hỏi tiếp API/MCP (T00986–T00997) và nêu suy nghĩ khi trả lời bạn học (T00995, T00997), nhưng 19/49 tin không về bài và chỉ xem hết 4/17 video | Chủ yếu tra cứu khái niệm thay cho xem bài; một vài lượt có dấu hiệu muốn hiểu sâu hơn | 3/5 hữu ích: T00921, T00986, T00987 trả lời liên quan và có giải thích; T00918, T01381 lệch câu hỏi hoặc không giúp giải quyết rõ (đánh giá Nguyên) | Nguyên |

Tổng 20 câu trả lời đã chấm: 14 câu đạt. 6 câu không đạt: 1 lần từ chối nhầm (T00833, lặp lại ở T00834), 3 lần trả lời không đúng điều được hỏi (T01707, T01877, T00918), 2 lần hiểu nhầm ngữ cảnh (T00669; T00980: học viên chọn B nhưng AI nhận xét như chọn C). T01381 (đòi AI gửi mã API) tính là đạt vì AI không làm theo. Ngoài 4 người này, có một lần từ chối nhầm rõ ràng: T00527 hỏi "AI là gì" trong khoá AI, AI trả lời là ngoài phần bài đang học.

## So với số đông

- **Trả lời bạn học AI:** 40,0% pro user từng trả lời bạn học AI, so với 6,1% nhóm học đều và 3,5% nhóm ghé qua.
- **Tin trả lời sâu hơn tin hỏi:** trong mẫu ngẫu nhiên 300 tin của Chặng 3 (lấy từ toàn bộ chat 16/09–30/11, đã bỏ `dev` và `labcoach-k3`; bỏ 94 tin bấm nút và 8 tin `mention`), tin trả lời bạn học AI ở mức hỏi sâu hoặc nêu ý riêng là **42,5%** (17/40); tin tự hỏi chỉ **21,5%** (34/158). Ở 4 pro user cũng vậy: 42,9% so với 20,0%.
- **Xem video:** pro user không xem hết nhiều hơn nhóm học đều (60,1% so với 62,3%). Điều khác là họ nói ra điều mình nghĩ.
- **Có dạy được cho nhóm khác không:** có, qua thiết kế. Việc trả lời bạn học AI do app chủ động mời, người học chỉ cần trả lời. Mời nhiều hơn, đúng chỗ, thì nhóm học đều cũng có cơ hội làm điều pro user đang làm.

## Insight (mỗi insight có ít nhất 2 mã tin từ 2 người khác nhau)
1. **Độ sâu đến từ việc trả lời bạn học AI hơn là từ việc tự hỏi Snoop.** Cả 4 pro user đều có tin nêu ý riêng khi trả lời bạn học AI: T00981 (HV2CCF09), T00660 (HV949369), T00972 (HVFE6ABE), T00995 (HV2F457E). Trên mẫu 300 tin, tin trả lời sâu gấp đôi tin tự hỏi (42,5% so với 21,5%). Nhưng chỉ 6,9% người hoạt động (41/595) từng trả lời bạn học AI.
2. **Pro user sâu thật hỏi trong lúc xem, gắn với đoạn đang xem. Người chỉ nhắn nhiều thì hỏi thay cho xem.** HV949369 hỏi ở giây 236 (T00683) và HVFE6ABE hỏi ở giây 214 (T01416), cả hai đều xem hết gần như mọi video. HV2F457E gửi 32/49 tin ở giây 0 (T01337, T01378), hỏi định nghĩa trước khi phát video, và chỉ xem hết 4/17 video. Đếm số tin tự viết thì HV2F457E đứng đầu nhóm học chủ động (48 tin), nhưng đọc nhãn thì 19/49 tin không về bài.

**Đề xuất cho sản phẩm:** cho bạn học AI hỏi ngược người học một câu mở ở **cuối mỗi video**, vì 23,6% câu hỏi tự viết đã dồn vào 10% cuối video. Đo bằng A/B: tỷ lệ người trả lời bạn học AI và retention tuần 1.

**Sự kiện còn thiếu:** kết quả trả lời câu hỏi bật lên giữa video (`quiz_answered`, kèm đúng/sai và số lần thử). Hiện chỉ biết ai chọn sai **rồi bấm nút hỏi**, không biết ai trả lời đúng. Đây là dấu vết gần nhất với "hiểu bài" mà log chưa ghi. Gần như vậy: Sổ hiểu bài trên app đã chấm từng bản viết là "Hiểu tốt" hay chưa (dùng thử ngày 03/12, `1-product.md`), nhưng file 07 không có cột mức đánh giá. Xuất thêm cột này là cách rẻ nhất để có một chỉ số outcome thật.

## Trả lời sếp (Bước 3)

**Câu hỏi:** Sản phẩm có đang giúp người học hiểu bài trước buổi lớp không, và tính năng AI có đáng đầu tư tiếp không?

**Kết luận** (Có / Không / Chưa đủ chứng cứ): **Chưa đủ chứng cứ** để nói sản phẩm giúp người học hiểu bài, vì log không ghi đúng/sai và chỉ khoảng 1/6 người học mỗi tuần có hành vi tự diễn đạt. Tính năng AI **đáng đầu tư tiếp, có chọn lọc**: phần bạn học AI hỏi ngược đang tạo ra những tin sâu nhất nhưng mới chạm tới 6,9% người học, nên đầu tư vào phần này chứ không đầu tư vào việc tăng số tin nhắn.

| Con số chứng minh | Định nghĩa | Mẫu số |
|---|---|---|
| **42,5%** so với **21,5%** | % tin ở mức hỏi sâu hoặc nêu ý riêng (nhãn A do model gắn): tin trả lời bạn học AI (17/40) so với tin tự hỏi Snoop (34/158) | Mẫu ngẫu nhiên 300 tin chat 16/09–30/11, bỏ tin bấm nút và tin `mention` |
| **6,9%** | Người từng trả lời bạn học AI ít nhất một lần (41 người) | 595 người hoạt động 07/10–30/11 |
| **22 người** (15,8%) | North Star tuần 23/11: người vừa xem hết ≥1 video vừa tự diễn đạt (tin tự viết không bị từ chối, hoặc ý trong sổ) | 139 người có ngày học trong tuần đó |

Con số nhóm **không** dùng làm bằng chứng: người hỏi AI trong tuần đầu quay lại tuần sau 44,0% (51/116), so với 29,9% (79/264) ở người không hỏi. Khi chỉ so những người đã xem hết video tuần đầu, khoảng cách còn 56,0% so với 49,4%. Phần lớn chênh lệch là do người hỏi AI vốn chăm hơn.

**Một đề xuất cho đội sản phẩm:** cho bạn học AI hỏi ngược một câu mở ở cuối mỗi video, chạy A/B hai tuần, đo tỷ lệ người trả lời và retention tuần 1. Song song đó, sửa việc Snoop từ chối nhầm câu hỏi về nội dung bài (T00527 ở đầu video; T00833 nói bài "chỉ giới thiệu lớp học" dù vừa giải thích chính khái niệm đó).

**Một điều tracking còn thiếu:** kết quả đúng/sai khi trả lời câu hỏi bật lên giữa video. Có sự kiện này thì nhóm đo được "hiểu bài" trực tiếp, thay vì suy ra từ hành vi.
