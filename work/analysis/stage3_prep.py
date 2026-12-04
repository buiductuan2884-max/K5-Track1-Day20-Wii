"""Chặng 3: lấy mẫu tin để dựng bộ nhãn B (50) và để model gắn nhãn (300), kèm ngữ cảnh.
File mẫu có chữ người học nên ghi vào work/analysis/private/ (đã .gitignore), không nộp."""
import sys
import pandas as pd
from common import *

sys.stdout.reconfigure(encoding="utf-8")
t = load()
L, C = t["L"], t["C"]
K = keep_ids(L)
SEED = 20
C = C[C.ma_hv.isin(K)].sort_values(["ma_hv", "video", "ts"]).copy()
# tin trước của cùng người, cùng video, cách không quá 45 phút (giống phiếu gắn tay)
prev = C.groupby(["ma_hv", "video"]).cau_hoc_vien_viet.shift()
gap = C.ts - C.groupby(["ma_hv", "video"]).ts.shift()
C["tin_truoc"] = prev.where(gap <= pd.Timedelta(minutes=45))
cols = ["ma_tin", "kieu", "agent_duoc_goi", "loi_ai_dang_duoc_tra_loi", "tin_truoc", "cau_hoc_vien_viet"]
priv = ROOT / "work/analysis/private"
priv.mkdir(exist_ok=True)
hand = set(pd.read_csv(ROOT / "data/hand_label_sheet.csv", encoding="utf-8-sig").ma_tin)
pool = C[~C.ma_tin.isin(hand)]
s50 = pool.sample(50, random_state=SEED)
s300 = pool.sample(300, random_state=SEED + 1)
s50[cols].sort_values("ma_tin").to_csv(priv / "sample50.csv", index=False, encoding="utf-8-sig")
s300[cols].sort_values("ma_tin").to_csv(priv / "sample300.csv", index=False, encoding="utf-8-sig")
C[cols].to_csv(priv / "all_msgs_context.csv", index=False, encoding="utf-8-sig")
print("pool", len(pool), "| 50 và 300 lấy ngẫu nhiên, random_state", SEED, SEED + 1, "| trùng giữa hai mẫu:", len(set(s50.ma_tin) & set(s300.ma_tin)))
print("tỷ lệ bấm nút trong mẫu 300:", f"{s300.bam_nut.mean():.0%}", "| toàn bộ:", f"{pool.bam_nut.mean():.0%}")
