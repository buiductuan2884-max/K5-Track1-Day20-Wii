"""Chặng 1: nhịp tự nhiên. Nội dung ngày học N được xem vào những ngày nào, người học vào app thế nào."""
import sys
import pandas as pd
from common import *
sys.stdout.reconfigure(encoding="utf-8")
t = load(); L, S, V = t["L"], t["S"], t["V"]
K = keep_ids(L)
lv34 = set(L[L.nhom_lop == "AI20K Level 3-4"].ma_hv) & K
op = V[(V.su_kien == "video_opened") & V.ma_hv.isin(lv34)].copy()
op["d"] = op.ts.dt.normalize()
mode = op.groupby("ngay_hoc").d.agg(lambda s: s.value_counts().index[0])
op["lag"] = (op.d - op.ngay_hoc.map(mode)).dt.days
print("Level 3-4: ngày đông nhất xem nội dung từng ngày học:", {k: str(v.date()) for k, v in mode.items() if k <= 15})
print("lượt mở video so với ngày đông nhất của ngày học đó: cùng ngày", f"{(op.lag == 0).mean():.0%}",
      "| trong ±1 ngày", f"{(op.lag.abs() <= 1).mean():.0%}", "| muộn hơn >=3 ngày", f"{(op.lag >= 3).mean():.0%}")
ss = S[(S.su_kien == "session_started") & S.ma_hv.isin(K)].copy()
print("phiên theo thứ (0=T2):", ss.ts.dt.day_of_week.value_counts().sort_index().to_dict())
h = ss.ts.dt.hour
print("phiên 7–10h:", f"{h.between(7, 9).mean():.0%}", "| 13–15h:", f"{h.between(13, 14).mean():.0%}", "| 20–24h:", f"{h.between(20, 23).mean():.0%}")
d = pd.concat([V[["ma_hv", "ts"]], S[["ma_hv", "ts"]]])
d = d[d.ma_hv.isin(lv34) & (d.ts >= "2026-11-09")]
d["d"] = d.ts.dt.normalize(); d["w"] = d.ts.dt.to_period("W-SUN")
pw = d.drop_duplicates(["ma_hv", "d"]).groupby(["ma_hv", "w"]).size()
print("Level 3-4 từ 09/11: số ngày có mặt mỗi tuần (trung vị, p75):", pw.median(), pw.quantile(.75))
