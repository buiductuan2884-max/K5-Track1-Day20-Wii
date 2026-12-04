"""Chặng 2 Bước 4: lấy ngẫu nhiên 10 cặp người×video (có phát), in toàn bộ dấu vết để đọc tay."""
import sys
import warnings
warnings.filterwarnings("ignore")
import pandas as pd
from common import *
sys.stdout.reconfigure(encoding="utf-8")
t = load(); V = t["V"]
vw = pd.read_csv(OUT / "views.csv")
vw = vw[vw.do_dai_giay.notna() & (vw.n_open > 0)]
s = vw.sample(10, random_state=7)
cols = ["thoi_diem_vn", "su_kien", "mo_tu_giay", "cac_doan_da_xem", "ly_do_ghi", "tua_tu_giay", "tua_den_giay"]
for i, r in enumerate(s.itertuples(), 1):
    print(f"\n### {i}. {r.ma_hv} × {r.video} · dài {r.do_dai_giay}s · luật: phát {r.cov:.0%} → {'XEM HẾT' if r.full_cov else 'chưa'} · ended={int(r.n_ended)}")
    e = V[(V.ma_hv == r.ma_hv) & (V.video == r.video)].sort_values("ts")[cols]
    print(e.fillna("").to_string(index=False, max_colwidth=70))
