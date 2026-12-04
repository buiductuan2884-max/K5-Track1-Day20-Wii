"""Chặng 2: lọc tài khoản và 5 ngã rẽ, mỗi ngã rẽ tính theo hai phương án.
Chạy: python work/analysis/forks.py (từ gốc repo)."""
import sys
import pandas as pd
from common import *

sys.stdout.reconfigure(encoding="utf-8")
t = load()
L, S, V, C, A, N, E, VD = (t[k] for k in "L S V C A N E VD".split())
ALL = set(L.ma_hv)
P = lambda a, b: f"{a}/{b} = {a / b:.1%}" if b else f"{a}/0"


def active(ids, start):
    return set(any_trace(t, ids, start).ma_hv)


print("== N1 · Lọc tài khoản")
for name, ids in [("giữ hết", ALL), ("bỏ dev + labcoach-k3 (CHỌN)", keep_ids(L)),
                  ("bỏ thêm (không ghi)", keep_ids(L, True))]:
    act = active(ids, WIN_START)
    c = C[C.ma_hv.isin(act) & (C.ts >= WIN_START)]
    print(f"{name}: TK {len(ids)}, hoạt động {len(act)}, tin {len(c)}, "
          f"tin tự viết {(~c.bam_nut).sum()}, tin TB/người hỏi AI {len(c) / max(c.ma_hv.nunique(), 1):.2f}")
K = keep_ids(L)
# bảng theo nhóm lớp, cùng cửa sổ 07/10–30/11
L2 = L.assign(khoa=L.khoa.fillna("-"))
aw = active(ALL, WIN_START)
cw = C[(C.ts >= WIN_START)]
L2["hd"] = L2.ma_hv.isin(aw)
L2["tin"] = L2.ma_hv.map(cw.groupby("ma_hv").size()).fillna(0).astype(int)
print(L2.groupby(["nhom_lop", "khoa"]).agg(tk=("ma_hv", "size"), hoat_dong=("hd", "sum"), tin=("tin", "sum")).to_string())
pat = r"test|uat|system prompt|lời dặn"
tw = cw[cw.ma_hv.isin(K) & cw.cau_hoc_vien_viet.astype(str).str.lower().str.contains(pat)]
print("tin chứa test/uat/system prompt/lời dặn (không phân biệt hoa thường, đã bỏ dev):", len(tw),
      "| theo nhóm:", L.set_index("ma_hv").nhom_lop.reindex(tw.ma_hv).value_counts().to_dict())

print("\n== N2 · Người hoạt động, khoảng thời gian")
a_all = active(K, "2026-09-01")
a_win = active(K, WIN_START)
chat_only = a_win - (set(S[S.ts >= WIN_START].ma_hv) | set(V[V.ts >= WIN_START].ma_hv))
print("toàn bộ data (10/09–30/11), dấu vết ở bất kỳ file nào:", len(a_all))
print("chỉ 07/10–30/11 (mọi file 02,04,05,06 cùng ghi) (CHỌN):", len(a_win))
print("  trong đó chỉ có chat, không có phiên/video:", len(chat_only))
print("chỉ tính ai có session_started trong cửa sổ:",
      S[(S.su_kien == "session_started") & S.ma_hv.isin(K) & (S.ts >= WIN_START)].ma_hv.nunique())
print("theo nhóm lớp (cửa sổ):", L[L.ma_hv.isin(a_win)].nhom_lop.value_counts().to_dict())
print("TK không có dấu vết nào:", len(K - a_all), "/", len(K))

print("\n== N3 · Xem hết")
vw = views(V[V.ma_hv.isin(a_win)], VD)
vw = vw[vw.do_dai_giay.notna()]
n_pairs = len(vw)
print("lượt = cặp người×video:", n_pairs, "| lượt = mỗi lần mở:", int(V[(V.su_kien == 'video_opened') & V.ma_hv.isin(a_win)].shape[0]))
print("A · có video_ended:", P(vw.full_ended.sum(), n_pairs))
print("B · hợp đoạn đã phát >=90% (CHỌN):", P(vw.full_cov.sum(), n_pairs))
print("   ngưỡng 80%:", P((vw["cov"] >= .8).sum(), n_pairs), "| 95%:", P((vw["cov"] >= .95).sum(), n_pairs))
print("C · cộng thẳng đoạn (tính trùng) >=90%:", P((vw.cov_sum >= .9).sum(), n_pairs),
      "| số cặp cộng thẳng >100%:", int((vw.cov_sum > 1.0001).sum()))
fake = vw[vw.full_ended & ~vw.full_cov]
print("có ended nhưng phát <90% (tua tới cuối):", len(fake), "| trung vị phần đã phát:", round(fake["cov"].median(), 2))
miss = vw[~vw.full_ended & vw.full_cov]
print("phát >=90% mà không có ended:", len(miss))
per_learner = vw.groupby("ma_hv").full_cov.any()
print("người xem hết >=1 video:", P(per_learner.sum(), len(a_win)), "(mẫu: người hoạt động)",
      "| theo ended:", P(vw.groupby('ma_hv').full_ended.any().sum(), len(a_win)))
vw.drop(columns="spans").to_csv(OUT / "views.csv", index=False)

print("\n== N4 · Sổ hiểu bài")
a_nb = active(K, NB_LAUNCH)
opened = set(N[N.ma_hv.isin(K) & (N.su_kien == "so_hieu_bai_opened")].ma_hv)
wrote = set(E[E.ma_hv.isin(K)].ma_hv)
for lab, num in [("mở sổ", opened), ("viết >=1 ý (CHỌN)", wrote)]:
    print(f"{lab}: {len(num)} | / tất cả TK {P(len(num), len(K))} | / hoạt động 07/10–30/11 {P(len(num & a_win), len(a_win))}"
          f" | / hoạt động từ 17/11 (CHỌN) {P(len(num & a_nb), len(a_nb))}")
rev2 = E[E.ma_hv.isin(K) & (E.so_lan_nho_nhan_xet >= 2)]
print("ý được nhờ nhận xét >=2 lần (viết lại sau nhận xét):", P(len(rev2), len(E[E.ma_hv.isin(K)])), "| người:", rev2.ma_hv.nunique())

print("\n== N5 · Quay lại")
ld = learning_days(t, a_win)
days = ld.groupby("ma_hv").size()
sess = S[(S.su_kien == "session_started") & S.ma_hv.isin(a_win) & (S.ts >= WIN_START)].groupby("ma_hv").size()
print("A · số phiên >=2:", P((sess >= 2).sum(), len(a_win)), "| B · số ngày có hành động học >=2 (CHỌN):", P((days >= 2).sum(), len(a_win)))
# phiên dài: một phiên mà hành động học trải nhiều ngày
s1 = sess[sess == 1].index
print("người chỉ 1 phiên nhưng >=2 ngày học:", int((days.reindex(s1).fillna(0) >= 2).sum()), "/", len(s1))
print("người có hoạt động học nhưng 0 phiên:", len(set(days.index) - set(sess.index)))
# retention theo tuần, bỏ tuần dở chứa 30/11 (mới có 1 ngày)
ld = ld[ld.d <= "2026-11-29"].copy()
ld["w"] = ld.d.dt.to_period("W-SUN")
first = ld.groupby("ma_hv").w.min()
last_w = ld.w.max()
for k in (1, 2, 3):
    elig = first[first <= last_w - k]
    back = ld[ld.ma_hv.isin(elig.index)].merge(first.rename("w0"), on="ma_hv")
    back = back[back.w == back.w0 + k].ma_hv.nunique()
    print(f"retention tuần {k} (ngày học, CHỌN):", P(back, len(elig)))
# cùng định nghĩa nhưng 'quay lại' = có session_started
ss = S[(S.su_kien == "session_started") & S.ma_hv.isin(a_win) & (S.ts >= WIN_START) & (S.ts < "2026-11-30")][["ma_hv", "ts"]].copy()
ss["w"] = ss.ts.dt.to_period("W-SUN")
f2 = ss.groupby("ma_hv").w.min()
elig = f2[f2 <= ss.w.max() - 1]
b = ss[ss.ma_hv.isin(elig.index)].merge(f2.rename("w0"), on="ma_hv")
print("retention tuần 1 (theo phiên):", P(b[b.w == b.w0 + 1].ma_hv.nunique(), len(elig)))

print("\n== Trợ giảng AI")
c = C[C.ma_hv.isin(a_win) & (C.ts >= WIN_START)]
print("người gửi >=1 tin (kể cả nút):", P(c.ma_hv.nunique(), len(a_win)))
print("người gửi >=1 tin tự viết:", P(c[~c.bam_nut].ma_hv.nunique(), len(a_win)))
print("tỷ lệ tin bấm nút:", P(int(c.bam_nut.sum()), len(c)))
print("trả lời bạn học AI (reply) ít nhất 1 lần:", P(c[c.kieu == 'reply'].ma_hv.nunique(), len(a_win)))
print("độ trễ AI p50/p90 (s):", round(c.do_tre_ms.median() / 1000, 1), round(c.do_tre_ms.quantile(.9) / 1000, 1))
