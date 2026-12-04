"""Gộp file nhan_nguoi_1/2/3.csv (tải từ trang gắn nhãn) vào phiếu data/hand_label_sheet.csv
và work/3-labeling/hand-labels.csv (chỉ mã tin và nhãn). In số khớp từng cặp người.
Chạy: python merge_hand_labels.py <thư mục chứa các file nhan_nguoi_*.csv>"""
import sys
from pathlib import Path
import pandas as pd
from common import ROOT

ALLOWED = {"coc_loc", "ngoai_bai", "bam_nut", "dap_ngan", "tu_hoi", "hoi_sau", "neu_y_rieng"}
src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads"
sheet_p, out_p = ROOT / "data/hand_label_sheet.csv", ROOT / "work/3-labeling/hand-labels.csv"
sheet = pd.read_csv(sheet_p, encoding="utf-8-sig", dtype=str)
hand = pd.read_csv(out_p, dtype=str)
notes = []
for n in (1, 2, 3):
    f = src / f"nhan_nguoi_{n}.csv"
    if not f.exists():
        print("chưa có", f)
        continue
    x = pd.read_csv(f, encoding="utf-8-sig", dtype=str).fillna("")
    assert len(x) == 30 and set(x.ma_tin) == set(sheet.ma_tin), f"{f.name}: phải đủ đúng 30 mã tin của phiếu"
    bad = set(x.nhan) - ALLOWED
    assert not bad, f"{f.name}: nhãn lạ {bad}"
    m = x.set_index("ma_tin").nhan
    col = f"nhan_nguoi_{n}"
    sheet[col] = sheet.ma_tin.map(m)
    hand[col] = hand.ma_tin.map(m)
    notes += [f"người {n}: {g}" for g in x.ghi_chu if g]
    print(f"{f.name}: đủ 30 nhãn")
sheet.to_csv(sheet_p, index=False, encoding="utf-8-sig")
hand.to_csv(out_p, index=False)
cols = [c for c in ("nhan_nguoi_1", "nhan_nguoi_2", "nhan_nguoi_3") if hand[c].notna().all()]
for a in range(len(cols)):
    for b in range(a + 1, len(cols)):
        print(f"{cols[a]} vs {cols[b]}: {(hand[cols[a]] == hand[cols[b]]).sum()}/30")
if len(cols) == 3:
    lech = hand[(hand.nhan_nguoi_1 != hand.nhan_nguoi_2) | (hand.nhan_nguoi_2 != hand.nhan_nguoi_3)]
    print(f"\n{len(lech)} tin cần bàn để chốt:\n", lech[["stt", "ma_tin"] + cols].to_string(index=False))
if notes:
    print("\nghi chú (chỉ để họp, không chép vào bài nộp):", *notes, sep="\n  ")
