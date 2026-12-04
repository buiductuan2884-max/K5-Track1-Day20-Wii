"""Số cho dashboard tương tác: mỗi nhóm lớp × tuần, kèm số theo phương án bỏ ở 5 ngã rẽ.
Ghi work/dashboard/dash_data.json (chỉ số đã tổng hợp, không có chữ người học).
Chạy sau forks.py (cần out/views.csv) và segments.py (cần out/users.csv)."""
import json
import sys
import numpy as np
import pandas as pd
from common import *

sys.stdout.reconfigure(encoding="utf-8")
t = load()
L, S, V, C, N, E, VD = (t[k] for k in "L S V C N E VD".split())
K = keep_ids(L)
ACT = set(any_trace(t, K, WIN_START).ma_hv)
LAST_FULL = pd.Timestamp("2026-11-29 23:59:59")
P = lambda a, b: round(100 * a / b, 1) if b else None
W = lambda s: s.dt.to_period("W-SUN")
GROUPS = {
    "all": ("Tất cả", ACT),
    "lv34": ("AI20K Level 3-4", ACT & set(L[L.nhom_lop == "AI20K Level 3-4"].ma_hv)),
    "k4": ("K4 (3A, 3B)", ACT & set(L[L.nhom_lop.isin(["3A", "3B"])].ma_hv)),
    "khac": ("Nhóm khác", ACT - set(L[L.nhom_lop.isin(["AI20K Level 3-4", "3A", "3B"])].ma_hv)),
}

# bảng dùng chung, tính một lần
Cw = C[C.ma_hv.isin(ACT) & (C.ts >= WIN_START)].copy()
Cw["tu_choi"], Cw["hoi_lai"] = refusal(Cw.cau_ai_tra_loi)
Cw["w"] = W(Cw.ts)
vw = pd.read_csv(OUT / "views.csv")
vw = vw[vw.ma_hv.isin(ACT) & vw.do_dai_giay.notna()]
t_open = V[V.ma_hv.isin(ACT)].groupby(["ma_hv", "video"]).ts.min().rename("t_open")
fv = full_times(V[V.ma_hv.isin(ACT)], VD)
vw = vw.merge(t_open.reset_index(), on=["ma_hv", "video"], how="left").merge(fv.reset_index(), on=["ma_hv", "video"], how="left")
vw["w"] = W(vw.t_open)
ld = learning_days(t, ACT)
ld["w"] = W(ld.d)
NN = N[N.ma_hv.isin(ACT)].copy()
NN["w"] = W(NN.ts)
expr = pd.concat([Cw[~Cw.bam_nut & ~Cw.tu_choi & ~Cw.hoi_lai][["ma_hv", "w"]],
                  NN[NN.su_kien == "so_hieu_bai_reviewed"][["ma_hv", "w"]]]).drop_duplicates()
full_wk = vw.dropna(subset=["t_full"]).assign(w=lambda x: W(pd.to_datetime(x.t_full)))[["ma_hv", "w"]].drop_duplicates()
act_nb = set(any_trace(t, ACT, NB_LAUNCH).ma_hv)
users = pd.read_csv(OUT / "users.csv", index_col=0)
weeks = sorted(ld.w.unique())

# đoạn đã phát, cho đường bỏ dở
f = V[(V.su_kien == "video_segments_flushed") & V.ma_hv.isin(ACT)].dropna(subset=["cac_doan_da_xem"])
sp = f.groupby(["ma_hv", "video"]).cac_doan_da_xem.apply(lambda s: [x for v in s for x in parse_spans(v)]).reset_index()
sp = sp.merge(VD[["video", "do_dai_giay"]], on="video").dropna()
BINS = np.arange(0, 100, 5)
sp["cov_bins"] = [[any(a <= (b + 2.5) / 100 * d <= e for a, e in s) for b in BINS] for s, d in zip(sp.cac_doan_da_xem, sp.do_dai_giay)]
Cw["stem"] = Cw.video.astype(str).str.split("/").str[-1].str.replace(".txt", "", regex=False)
q = Cw[~Cw.bam_nut].merge(VD[["video", "do_dai_giay"]], left_on="stem", right_on="video", how="inner")
q["pos"] = (100 * q.vi_tri_trong_video_giay / q.do_dai_giay).clip(0, 100)
q = q.dropna(subset=["pos", "ngay_hoc"])
q["pb"] = (q.pos // 10 * 10).astype(int).clip(0, 90)


def panel(ids):
    o = {"n_active": len(ids)}
    c, v, l = Cw[Cw.ma_hv.isin(ids)], vw[vw.ma_hv.isin(ids)], ld[ld.ma_hv.isin(ids)]
    # activation
    first_day = l.groupby("ma_hv").d.min()
    first_full = v.dropna(subset=["t_full"]).groupby("ma_hv").t_full.min()
    elig = first_day[first_day <= pd.Timestamp("2026-11-23")]
    a7 = int(((pd.to_datetime(first_full.reindex(elig.index)) - elig) <= pd.Timedelta(days=7)).sum())
    o["activation"] = [a7, len(elig), P(a7, len(elig))]
    # retention
    lr = l[l.d <= LAST_FULL]
    w0 = lr.groupby("ma_hv").w.min()
    lastw = lr.w.max() if len(lr) else None
    for k in (1, 2):
        e = w0[w0 <= lastw - k] if lastw is not None else w0.iloc[:0]
        b = lr[lr.ma_hv.isin(e.index)].merge(w0.rename("w0"), on="ma_hv")
        n = int(b[b.w == b.w0 + k].ma_hv.nunique())
        o[f"ret_w{k}"] = [n, len(e), P(n, len(e))]
    o["video_full"] = [int(v.full_cov.sum()), len(v), P(v.full_cov.sum(), len(v))]
    for lab, m in [("video_before", v.t_open < NB_LAUNCH), ("video_after", v.t_open >= NB_LAUNCH)]:
        g = v[m]
        o[lab] = [int(g.full_cov.sum()), len(g), P(g.full_cov.sum(), len(g))]
    su = c[~c.bam_nut].ma_hv.nunique()
    o["ai_self"] = [int(su), len(ids), P(su, len(ids))]
    o["ai_button"] = [int(c.bam_nut.sum()), len(c), P(c.bam_nut.sum(), len(c))]
    sw = c[~c.bam_nut]
    o["ai_refusal"] = [int(sw.tu_choi.sum()), len(sw), P(sw.tu_choi.sum(), len(sw))]
    o["ai_clarify"] = [int(sw.hoi_lai.sum()), len(sw), P(sw.hoi_lai.sum(), len(sw))]
    o["ai_reply_users"] = [int(c[c.kieu == "reply"].ma_hv.nunique()), len(ids), P(c[c.kieu == "reply"].ma_hv.nunique(), len(ids))]
    o["ai_latency"] = [round(c.do_tre_ms.median() / 1000, 1) if len(c) else None,
                       round(c.do_tre_ms.quantile(.9) / 1000, 1) if len(c) else None]
    nb_den = ids & act_nb
    wr = set(E[E.ma_hv.isin(ids)].ma_hv) & nb_den
    op = set(NN[(NN.su_kien == "so_hieu_bai_opened") & NN.ma_hv.isin(ids)].ma_hv) & nb_den
    o["nb_writers"] = [len(wr), len(nb_den), P(len(wr), len(nb_den))]
    o["nb_openers"] = [len(op), len(nb_den), P(len(op), len(nb_den))]
    ee = E[E.ma_hv.isin(ids)]
    o["nb_rewrite"] = [int((ee.so_lan_nho_nhan_xet >= 2).sum()), len(ee), P((ee.so_lan_nho_nhan_xet >= 2).sum(), len(ee))]
    # theo tuần
    ns = full_wk[full_wk.ma_hv.isin(ids)].merge(expr[expr.ma_hv.isin(ids)], on=["ma_hv", "w"])
    wk = []
    for w in weeks:
        act_w = l[l.w == w].ma_hv.nunique()
        vv = v[v.w == w]
        cc = c[(c.w == w) & ~c.bam_nut]
        wk.append({"w": str(w.start_time.date()), "active": int(act_w), "north_star": int(ns[ns.w == w].ma_hv.nunique()),
                   "video_full": P(vv.full_cov.sum(), len(vv)), "video_pairs": len(vv),
                   "ai_users": int(cc.ma_hv.nunique()), "refusal": P(cc.tu_choi.sum(), len(cc)), "self_msgs": len(cc)})
    o["weekly"] = wk
    # phần B
    s = sp[sp.ma_hv.isin(ids)]
    o["dropoff"] = [round(100 * x / len(s), 1) for x in np.array(s.cov_bins.tolist()).sum(axis=0)] if len(s) else []
    o["dropoff_n"] = len(s)
    qq = q[q.ma_hv.isin(ids)]
    o["heat"] = qq.groupby(["ngay_hoc", "pb"]).size().rename("n").reset_index().astype(int).values.tolist()
    o["heat_n"] = len(qq)
    o["heat_second0"] = int((qq.vi_tri_trong_video_giay == 0).sum())
    n2 = NN[NN.ma_hv.isin(ids)].assign(d=lambda x: x.ts.dt.date.astype(str))
    nbd = pd.DataFrame({
        "mo_so": n2[n2.su_kien == "so_hieu_bai_opened"].groupby("d").ma_hv.nunique(),
        "viet": n2[n2.su_kien == "so_hieu_bai_reviewed"].groupby("d").ma_hv.nunique(),
        "viet_lai": n2[(n2.su_kien == "so_hieu_bai_reviewed") & (n2.lan_nho_nhan_xet >= 2)].groupby("d").ma_hv.nunique(),
    }).fillna(0).astype(int)
    o["nb_daily"] = nbd.reset_index(names="d").values.tolist()
    # phần C
    u = users[users.index.isin(ids)]
    seg = []
    for name, g in u.groupby("nhom"):
        seg.append({"nhom": name[2:], "n": len(g), "pct": P(len(g), len(u)),
                    "xem_het": P(g.video_xem_het.sum(), g.cap_video.sum()), "video_tb": round(g.video_xem_het.mean(), 1),
                    "tin_tb": round(g.tin_tu_viet.mean(), 1), "hoi_ai": P((g.tin_tu_viet > 0).sum(), len(g)),
                    "tra_loi_ai": P((g.tra_loi_ai > 0).sum(), len(g)), "nut_tb": round(g.tin_bam_nut.mean(), 1),
                    "viet_so": P((g.y_so > 0).sum(), len(g))})
    o["segments"] = seg
    return o


out = {"groups": {k: {"label": lab, **panel(ids)} for k, (lab, ids) in GROUPS.items()}}

# --- ngã rẽ: số theo phương án chọn và phương án bỏ (chỉ cho "Tất cả")
ALLIDS = set(L.ma_hv)
def act_of(ids, start): return set(any_trace(t, ids, start).ma_hv)
def self_msgs(ids): c = C[C.ma_hv.isin(ids) & (C.ts >= WIN_START)]; return int((~c.bam_nut).sum())
a_keep_all, a_drop_ng = act_of(ALLIDS, WIN_START), act_of(keep_ids(L, True), WIN_START)
a_alltime = act_of(K, "2026-09-01")
vA = vw  # 595 người, cửa sổ
ld2 = ld[ld.d <= LAST_FULL]
w0 = ld2.groupby("ma_hv").w.min(); lastw = ld2.w.max(); e1 = w0[w0 <= lastw - 1]
b = ld2[ld2.ma_hv.isin(e1.index)].merge(w0.rename("w0"), on="ma_hv")
ret_days = [int(b[b.w == b.w0 + 1].ma_hv.nunique()), len(e1)]
ss = S[(S.su_kien == "session_started") & S.ma_hv.isin(ACT) & (S.ts >= WIN_START) & (S.ts < "2026-11-30")][["ma_hv", "ts"]].copy()
ss["w"] = W(ss.ts); f2 = ss.groupby("ma_hv").w.min(); el2 = f2[f2 <= ss.w.max() - 1]
b2 = ss[ss.ma_hv.isin(el2.index)].merge(f2.rename("w0"), on="ma_hv")
ret_sess = [int(b2[b2.w == b2.w0 + 1].ma_hv.nunique()), len(el2)]
sess_n = S[(S.su_kien == "session_started") & S.ma_hv.isin(ACT) & (S.ts >= WIN_START)].groupby("ma_hv").size()
days_n = ld.groupby("ma_hv").size()
nb_w = out["groups"]["all"]["nb_writers"]; nb_o = out["groups"]["all"]["nb_openers"]
out["forks"] = [
    {"id": "N1", "ten": "Lọc tài khoản", "anh_huong": "Người hoạt động, tin tự viết",
     "chon": {"ten": "Bỏ dev + labcoach-k3", "so": f"{len(ACT)} người · {self_msgs(ACT)} tin tự viết"},
     "bo": [{"ten": "Giữ hết", "so": f"{len(a_keep_all)} người · {self_msgs(a_keep_all)} tin tự viết"},
            {"ten": "Bỏ thêm (không ghi)", "so": f"{len(a_drop_ng)} người · {self_msgs(a_drop_ng)} tin tự viết"}]},
    {"id": "N2", "ten": "Người hoạt động, khoảng thời gian", "anh_huong": "Mẫu số của mọi tỷ lệ theo người",
     "chon": {"ten": "Có dấu vết 07/10–30/11", "so": f"{len(ACT)} người"},
     "bo": [{"ten": "Có dấu vết bất kỳ lúc nào 10/09–30/11", "so": f"{len(a_alltime)} người"}]},
    {"id": "N3", "ten": "Thế nào là xem hết", "anh_huong": "Thẻ Xem hết video",
     "chon": {"ten": "Phát ≥90%, đoạn trùng tính 1 lần", "so": f"{int(vA.full_cov.sum())}/{len(vA)} = {P(vA.full_cov.sum(), len(vA))}%"},
     "bo": [{"ten": "Có sự kiện video_ended", "so": f"{int(vA.full_ended.sum())}/{len(vA)} = {P(vA.full_ended.sum(), len(vA))}%"},
            {"ten": "Cộng thẳng các đoạn ≥90%", "so": f"{int((vA.cov_sum >= .9).sum())}/{len(vA)} = {P((vA.cov_sum >= .9).sum(), len(vA))}% · {int((vA.cov_sum > 1.0001).sum())} cặp vượt 100%"},
            {"ten": "Ngưỡng 80%", "so": f"{P((vA['cov'] >= .8).sum(), len(vA))}%"}]},
    {"id": "N4", "ten": "Ai dùng Sổ hiểu bài, mẫu số", "anh_huong": "Thẻ Sổ hiểu bài",
     "chon": {"ten": "Viết ≥1 ý / người hoạt động từ 17/11", "so": f"{nb_w[0]}/{nb_w[1]} = {nb_w[2]}%"},
     "bo": [{"ten": "Mở tab sổ / người hoạt động từ 17/11", "so": f"{nb_o[0]}/{nb_o[1]} = {nb_o[2]}%"},
            {"ten": "Viết ≥1 ý / mọi tài khoản", "so": f"{nb_w[0]}/{len(K)} = {P(nb_w[0], len(K))}%"}]},
    {"id": "N5", "ten": "Thế nào là quay lại", "anh_huong": "Thẻ Retention",
     "chon": {"ten": "Ngày có hành động học", "so": f"retention tuần 1 {ret_days[0]}/{ret_days[1]} = {P(*ret_days)}% · ≥2 ngày: {P((days_n >= 2).sum(), len(ACT))}%"},
     "bo": [{"ten": "Số phiên mở app", "so": f"retention tuần 1 {ret_sess[0]}/{ret_sess[1]} = {P(*ret_sess)}% · ≥2 phiên: {P((sess_n >= 2).sum(), len(ACT))}%"}]},
]
d0 = json.load(open(OUT / "metrics.json", encoding="utf-8"))
out["label_dist"] = d0.get("label_dist")
json.dump(out, open(ROOT / "work/dashboard/dash_data.json", "w", encoding="utf-8"), ensure_ascii=False)
a = out["groups"]["all"]
print({k: a[k] for k in ("n_active", "activation", "ret_w1", "video_full", "ai_self", "ai_refusal", "nb_writers")})
print("NS tuần:", [(x["w"][5:], x["north_star"], x["active"]) for x in a["weekly"]])
for k in ("lv34", "k4", "khac"):
    g = out["groups"][k]; print(k, g["n_active"], g["video_full"], g["ai_self"], g["ret_w1"])
for fk in out["forks"]: print(fk["id"], fk["chon"]["so"], "|", [x["so"] for x in fk["bo"]])
# bản .js để dashboard.html mở thẳng từ ổ đĩa (không cần server)
(ROOT / "work/dashboard/dash_data.js").write_text("window.DATA = " + json.dumps(out, ensure_ascii=False) + ";\n", encoding="utf-8")
