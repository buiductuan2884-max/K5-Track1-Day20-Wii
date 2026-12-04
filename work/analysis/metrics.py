"""Chặng 2: bộ metric, giả thuyết, số cho dashboard. Ghi work/analysis/out/metrics.json (chỉ số đã tổng hợp)."""
import json
import sys
import numpy as np
import pandas as pd
from common import *

sys.stdout.reconfigure(encoding="utf-8")
t = load()
L, S, V, C, A, N, E, VD = (t[k] for k in "L S V C A N E VD".split())
K = keep_ids(L)
ACT = set(any_trace(t, K, WIN_START).ma_hv)  # mẫu số chính: 595 người hoạt động 07/10–30/11
LAST_FULL = pd.Timestamp("2026-11-29 23:59:59")  # tuần chứa 30/11 mới có 1 ngày, không tính retention
out = {}
P = lambda a, b: round(100 * a / b, 1) if b else None

C = C[C.ma_hv.isin(ACT) & (C.ts >= WIN_START)].copy()
C["tu_choi"], C["hoi_lai"] = refusal(C.cau_ai_tra_loi)
vw = pd.read_csv(OUT / "views.csv")
vw = vw[vw.ma_hv.isin(ACT)]
ld = learning_days(t, ACT)
ld["w"] = ld.d.dt.to_period("W-SUN")

# --- activation: mốc bắt đầu = ngày học đầu tiên; activation = xem hết >=1 video trong 7 ngày
first_day = ld.groupby("ma_hv").d.min()
fv = full_times(V[V.ma_hv.isin(ACT)], VD)  # lúc phần đã phát lần đầu vượt 90%, không phải lần gửi cuối
full_pairs = vw[vw.full_cov].merge(fv.reset_index(), on=["ma_hv", "video"], how="left")
first_full = full_pairs.groupby("ma_hv").t_full.min()
elig = first_day[first_day <= pd.Timestamp("2026-11-23")]
act7 = ((first_full.reindex(elig.index) - elig) <= pd.Timedelta(days=7)).sum()
out["activation"] = {"num": int(act7), "den": len(elig), "pct": P(act7, len(elig))}

# --- retention theo tuần (hành động học), bỏ tuần dở 30/11
ldr = ld[ld.d <= LAST_FULL]
w0 = ldr.groupby("ma_hv").w.min()
lastw = ldr.w.max()
ret = {}
for k in (1, 2, 3):
    e = w0[w0 <= lastw - k]
    b = ldr[ldr.ma_hv.isin(e.index)].merge(w0.rename("w0"), on="ma_hv")
    ret[k] = (int(b[b.w == b.w0 + k].ma_hv.nunique()), len(e))
out["retention"] = {f"w{k}": {"num": a, "den": b, "pct": P(a, b)} for k, (a, b) in ret.items()}

# --- North Star: người học/tuần vừa xem hết >=1 video vừa tự diễn đạt (tin tự viết về bài hoặc viết sổ)
full_wk = full_pairs.dropna(subset=["t_full"]).assign(w=lambda x: pd.to_datetime(x.t_full).dt.to_period("W-SUN"))[["ma_hv", "w"]]
expr = pd.concat([C[~C.bam_nut & ~C.tu_choi & ~C.hoi_lai][["ma_hv", "ts"]],
                  N[(N.su_kien == "so_hieu_bai_reviewed") & N.ma_hv.isin(ACT)][["ma_hv", "ts"]]])
expr["w"] = expr.ts.dt.to_period("W-SUN")
ns = full_wk.drop_duplicates().merge(expr[["ma_hv", "w"]].drop_duplicates(), on=["ma_hv", "w"])
wal = ld.drop_duplicates(["ma_hv", "w"]).groupby("w").size()
nsw = ns.groupby("w").size().reindex(wal.index, fill_value=0)
out["weekly"] = [{"w": str(w.start_time.date()), "active": int(wal[w]), "north_star": int(nsw[w])} for w in wal.index]

# --- theo tính năng
out["video_full_pairs"] = {"num": int(vw.full_cov.sum()), "den": len(vw), "pct": P(vw.full_cov.sum(), len(vw))}
self_users = C[~C.bam_nut].ma_hv.nunique()
out["ai_self_users"] = {"num": int(self_users), "den": len(ACT), "pct": P(self_users, len(ACT))}
out["ai_button_share"] = {"num": int(C.bam_nut.sum()), "den": len(C), "pct": P(C.bam_nut.sum(), len(C))}
sw = C[~C.bam_nut]
out["ai_refusal"] = {"num": int(sw.tu_choi.sum()), "den": len(sw), "pct": P(sw.tu_choi.sum(), len(sw))}
out["ai_clarify"] = {"num": int(sw.hoi_lai.sum()), "den": len(sw), "pct": P(sw.hoi_lai.sum(), len(sw))}
out["ai_latency_s"] = {"p50": round(C.do_tre_ms.median() / 1000, 1), "p90": round(C.do_tre_ms.quantile(.9) / 1000, 1)}
act_nb = set(any_trace(t, ACT, NB_LAUNCH).ma_hv)
writers = set(E[E.ma_hv.isin(ACT)].ma_hv)
out["nb_writers"] = {"num": len(writers & act_nb), "den": len(act_nb), "pct": P(len(writers & act_nb), len(act_nb))}
EE = E[E.ma_hv.isin(ACT)]
out["nb_rewrite"] = {"num": int((EE.so_lan_nho_nhan_xet >= 2).sum()), "den": len(EE), "pct": P((EE.so_lan_nho_nhan_xet >= 2).sum(), len(EE))}

# trước / sau 17/11 cho thẻ video
t_open = V[V.ma_hv.isin(ACT)].groupby(["ma_hv", "video"]).ts.min().rename("t_open")  # lần đầu có dấu vết
vw_t = vw.merge(t_open.reset_index(), on=["ma_hv", "video"], how="left")
vw_t["after"] = vw_t.t_open >= NB_LAUNCH
for k, g in vw_t.groupby("after"):
    out[f"video_full_{'after' if k else 'before'}"] = {"num": int(g.full_cov.sum()), "den": len(g), "pct": P(g.full_cov.sum(), len(g))}

# --- B1 video: % cặp người×video đã phát tới từng mốc 5% (đoạn trùng 1 lần)
f = V[(V.su_kien == "video_segments_flushed") & V.ma_hv.isin(ACT)].dropna(subset=["cac_doan_da_xem"])
sp = f.groupby(["ma_hv", "video"]).cac_doan_da_xem.apply(lambda s: [x for v in s for x in parse_spans(v)]).reset_index()
sp = sp.merge(VD[["video", "do_dai_giay"]], on="video").dropna()
bins = np.arange(0, 100, 5)
cnt = np.zeros(len(bins))
for spans, dur in zip(sp.cac_doan_da_xem, sp.do_dai_giay):
    for i, b in enumerate(bins):
        mid = (b + 2.5) / 100 * dur
        cnt[i] += any(a <= mid <= e for a, e in spans)
out["video_dropoff"] = [{"pct_video": int(b), "share": round(100 * c / len(sp), 1)} for b, c in zip(bins, cnt)]
out["video_dropoff_n"] = len(sp)

# --- B2 AI: vị trí câu hỏi tự viết trong video (% độ dài) theo ngày học
C["stem"] = C.video.astype(str).str.split("/").str[-1].str.replace(".txt", "", regex=False)
q = C[~C.bam_nut].merge(VD[["video", "do_dai_giay"]], left_on="stem", right_on="video", how="inner")
q["pos"] = (100 * q.vi_tri_trong_video_giay / q.do_dai_giay).clip(0, 100)
q = q.dropna(subset=["pos", "ngay_hoc"])
q["pb"] = (q.pos // 10 * 10).astype(int).clip(0, 90)
out["ai_heat"] = q.groupby(["ngay_hoc", "pb"]).size().rename("n").reset_index().astype(int).to_dict("records")
out["ai_heat_n"] = len(q)
z = q[q.vi_tri_trong_video_giay == 0]
out["ai_at_second0"] = {"num": len(z), "in_first_bin": int((q.pb == 0).sum()), "learners": int(z.ma_hv.nunique()), "top_one": int(z.ma_hv.value_counts().iloc[0])}
out["ai_by_hour"] = C[~C.bam_nut].ts.dt.hour.value_counts().sort_index().astype(int).to_dict()

# --- B3 sổ hiểu bài theo ngày từ 17/11
NN = N[N.ma_hv.isin(ACT)].copy()
NN["d"] = NN.ts.dt.date.astype(str)
nb = pd.DataFrame({
    "mo_so": NN[NN.su_kien == "so_hieu_bai_opened"].groupby("d").ma_hv.nunique(),
    "viet": NN[NN.su_kien == "so_hieu_bai_reviewed"].groupby("d").ma_hv.nunique(),
    "viet_lai": NN[(NN.su_kien == "so_hieu_bai_reviewed") & (NN.lan_nho_nhan_xet >= 2)].groupby("d").ma_hv.nunique(),
}).fillna(0).astype(int)
out["nb_daily"] = nb.reset_index(names="d").to_dict("records")

# --- giả thuyết
# H1: người tự viết hỏi AI trong tuần đầu quay lại tuần sau nhiều hơn
e1 = w0[w0 <= lastw - 1]
selfw = C[~C.bam_nut].assign(w=lambda x: x.ts.dt.to_period("W-SUN"))[["ma_hv", "w"]].drop_duplicates()
asked_w0 = set(selfw.merge(w0.rename("w0").reset_index(), on="ma_hv").query("w == w0").ma_hv)
b1 = ldr[ldr.ma_hv.isin(e1.index)].merge(w0.rename("w0"), on="ma_hv")
back = set(b1[b1.w == b1.w0 + 1].ma_hv)
g_yes = set(e1.index) & asked_w0
g_no = set(e1.index) - asked_w0
out["H1"] = {"hoi_ai": [len(g_yes & back), len(g_yes), P(len(g_yes & back), len(g_yes))],
             "khong_hoi": [len(g_no & back), len(g_no), P(len(g_no & back), len(g_no))]}
# xem hết video tuần đầu, có/không hỏi AI (để tách hiệu ứng "chăm hơn")
fw0 = set(full_wk.merge(w0.rename("w0").reset_index(), on="ma_hv").query("w == w0").ma_hv)
for lab, s in [("full_hoi_ai", g_yes & fw0), ("full_khong_hoi", g_no & fw0)]:
    out["H1"][lab] = [len(s & back), len(s), P(len(s & back), len(s))]
# H2: từ 17/11, người viết sổ có tỷ lệ cặp xem hết cao hơn người không viết
va = vw_t[vw_t.after & vw_t.ma_hv.isin(act_nb)]
for lab, m in [("viet_so", va.ma_hv.isin(writers)), ("khong_viet", ~va.ma_hv.isin(writers))]:
    g = va[m]
    out.setdefault("H2", {})[lab] = [int(g.full_cov.sum()), len(g), P(g.full_cov.sum(), len(g)), int(g.ma_hv.nunique())]

json.dump(out, open(OUT / "metrics.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items():
    if k not in ("video_dropoff", "ai_heat", "nb_daily", "ai_by_hour"):
        print(k, v)
