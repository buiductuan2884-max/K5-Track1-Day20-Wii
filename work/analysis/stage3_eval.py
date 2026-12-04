"""Chặng 3: phân bố nhãn model, độ khớp với nhãn tay (khi đã có), bảng nhầm lẫn.
Nhãn tay đọc từ work/3-labeling/hand-labels.csv. Chạy: python stage3_eval.py [v1|v2]"""
import json
import shutil
import sys
import pandas as pd
from common import *

sys.stdout.reconfigure(encoding="utf-8")
ver = sys.argv[1] if len(sys.argv) > 1 else "v1"
PRIV = ROOT / "work/analysis/private"
A_ORDER = ["coc_loc", "ngoai_bai", "bam_nut", "dap_ngan", "tu_hoi", "hoi_sau", "neu_y_rieng"]
LEVEL = {"coc_loc": 0, "ngoai_bai": 0, "bam_nut": 1, "dap_ngan": 1, "tu_hoi": 2, "hoi_sau": 3, "neu_y_rieng": 4}

# v2 chỉ chạy lại trên 30 tin phiếu tay, không chạy lại mẫu 300
if (PRIV / f"labels_{ver}_s300.csv").exists():
    s300 = pd.read_csv(PRIV / f"labels_{ver}_s300.csv")
    dA, dB = s300.nhan_A.value_counts(), s300.nhan_B.value_counts()
    print(f"== Mẫu 300 ({ver})\nA:", dA.reindex(A_ORDER).fillna(0).astype(int).to_dict(), "\nB:", dB.to_dict())
    lv = s300.nhan_A.map(LEVEL).value_counts().sort_index()
    print("theo mức 0–4:", lv.to_dict(), "| mức 0–1 (bị động/không về bài):", f"{lv.loc[[0, 1]].sum()}/300 = {lv.loc[[0, 1]].sum() / 3:.1f}%",
          "| mức 3–4:", f"{lv.reindex([3, 4]).sum()}/300 = {lv.reindex([3, 4]).sum() / 3:.1f}%")
    # luật nút (tiền tố) so với nhãn bam_nut của model
    t = load()
    btn = t["C"].set_index("ma_tin").bam_nut
    s300["btn_rule"] = s300.ma_tin.map(btn)
    print("bam_nut model:", int((s300.nhan_A == "bam_nut").sum()), "| có tiền tố nút:", int(s300.btn_rule.sum()),
          "| model gắn bam_nut dù không có tiền tố:", int(((s300.nhan_A == "bam_nut") & ~s300.btn_rule).sum()),
          "| có tiền tố mà model không gắn bam_nut:", int(((s300.nhan_A != "bam_nut") & s300.btn_rule).sum()))
    print("B theo nhãn A (chỉ tin tự viết, bỏ bam_nut):", s300[s300.nhan_A != "bam_nut"].nhan_B.value_counts().to_dict())

    if ver == "v1":  # labels.csv nộp bài: chỉ mã tin và nhãn
        s300[["ma_tin", "nhan_A", "nhan_B"]].to_csv(ROOT / "work/3-labeling/labels.csv", index=False)
        d = json.load(open(OUT / "metrics.json", encoding="utf-8"))
        d["label_dist"] = {"A": dA.reindex(A_ORDER).fillna(0).astype(int).to_dict(), "n": len(s300)}
        json.dump(d, open(OUT / "metrics.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

hand = pd.read_csv(ROOT / "work/3-labeling/hand-labels.csv")
if hand.nhan_chot.notna().sum() < 30:
    print("\n(chưa đủ 30 nhãn chốt trong hand-labels.csv, chưa tính độ khớp)")
    sys.exit()
m = pd.read_csv(PRIV / f"labels_{ver}_hand30.csv")
h = hand.merge(m[["ma_tin", "nhan_A"]].rename(columns={"nhan_A": "model"}), on="ma_tin")
people = [c for c in hand.columns if c.startswith("nhan_nguoi_")]
for i, a in enumerate(people):
    for b in people[i + 1:]:
        print(f"{a} vs {b}: {(h[a] == h[b]).sum()}/30")
print(f"model {ver} vs chốt: {(h.model == h.nhan_chot).sum()}/30 | 15 đầu: {(h.model == h.nhan_chot)[:15].sum()}/15 | 15 sau: {(h.model == h.nhan_chot)[15:].sum()}/15")
print(pd.crosstab(h.nhan_chot, h.model).reindex(index=A_ORDER, columns=A_ORDER, fill_value=0).to_string())
print("sai:", h[h.model != h.nhan_chot][["stt", "ma_tin", "nhan_chot", "model"]].to_string(index=False))
