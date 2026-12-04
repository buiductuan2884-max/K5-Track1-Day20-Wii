"""Chặng 4: chia nhóm theo số đếm hành vi, so ba tính năng giữa các nhóm, chọn pro user."""
import json
import sys
import pandas as pd
from common import *

sys.stdout.reconfigure(encoding="utf-8")
t = load()
L, S, V, C, A, N, E, VD = (t[k] for k in "L S V C A N E VD".split())
K = keep_ids(L)
ACT = set(any_trace(t, K, WIN_START).ma_hv)
C = C[C.ma_hv.isin(ACT) & (C.ts >= WIN_START)]
vw = pd.read_csv(OUT / "views.csv")
vw = vw[vw.ma_hv.isin(ACT)]
ld = learning_days(t, ACT)

u = pd.DataFrame(index=sorted(ACT))
u["ngay_hoc"] = ld.groupby("ma_hv").size()
u["tin_tu_viet"] = C[~C.bam_nut].groupby("ma_hv").size()
u["tra_loi_ai"] = C[C.kieu == "reply"].groupby("ma_hv").size()
u["tin_bam_nut"] = C[C.bam_nut].groupby("ma_hv").size()
u["y_so"] = E.groupby("ma_hv").size()
u["nho_nhan_xet"] = E.groupby("ma_hv").so_lan_nho_nhan_xet.sum()
u["cap_video"] = vw.groupby("ma_hv").size()
u["video_xem_het"] = vw.groupby("ma_hv").full_cov.sum()
u = u.fillna(0)
u["nhom_lop"] = L.set_index("ma_hv").nhom_lop.reindex(u.index)

# Trục chia: độ đều đặn (ngày học) + mức chủ động (tin tự viết, sổ). Video xem hết KHÔNG dùng để chia.
REG, PRO_MSG = 3, 5
def seg(r):
    if r.ngay_hoc < REG:
        return "1 Ghé qua"
    if r.tin_tu_viet >= PRO_MSG or r.y_so >= 1:
        return "3 Học chủ động"
    return "2 Học đều"
u["nhom"] = u.apply(seg, axis=1)

g = u.groupby("nhom")
tab = pd.DataFrame({
    "so_nguoi": g.size(),
    "pct": (100 * g.size() / len(u)).round(1),
    "ty_le_xem_het_%": (100 * g.video_xem_het.sum() / g.cap_video.sum()).round(1),
    "video_xem_het_tb": g.video_xem_het.mean().round(1),
    "tin_tu_viet_tb": g.tin_tu_viet.mean().round(1),
    "%_co_hoi_ai": (100 * g.tin_tu_viet.apply(lambda s: (s > 0).mean())).round(1),
    "%_tra_loi_ban_ai": (100 * g.tra_loi_ai.apply(lambda s: (s > 0).mean())).round(1),
    "tin_bam_nut_tb": g.tin_bam_nut.mean().round(1),
    "%_viet_so": (100 * g.y_so.apply(lambda s: (s > 0).mean())).round(1),
})
print(tab.to_string())
print("ngưỡng khác (độ nhạy): đều >=2 ngày / chủ động >=3 tin:",
      u.assign(n=u.apply(lambda r: "1" if r.ngay_hoc < 2 else ("3" if r.tin_tu_viet >= 3 or r.y_so >= 1 else "2"), axis=1)).n.value_counts().sort_index().to_dict())

pro = u[u.nhom == "3 Học chủ động"]
print("\nnhóm lớp của nhóm chủ động:", pro.nhom_lop.value_counts().to_dict())
cols = ["nhom_lop", "ngay_hoc", "tin_tu_viet", "tra_loi_ai", "tin_bam_nut", "y_so", "nho_nhan_xet", "cap_video", "video_xem_het"]
pro = pro.assign(score=pro.tin_tu_viet + 3 * pro.y_so + pro.ngay_hoc)
print(pro.sort_values("score", ascending=False)[cols].head(12).to_string())

d = json.load(open(OUT / "metrics.json", encoding="utf-8"))
d["segments"] = tab.reset_index().to_dict("records")
json.dump(d, open(OUT / "metrics.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
u.to_csv(OUT / "users.csv")
