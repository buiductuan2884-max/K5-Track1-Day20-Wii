"""Gộp phiếu chốt nhãn của 3 người vào cột nhan_chot / ghi_chu.

Tin 3 người khớp ngay từ đầu: nhan_chot = nhãn chung.
Tin lệch: lấy đa số phiếu chốt (bỏ phiếu trống); không có đa số thì để trống.
Chạy: python merge_chot.py private/chot
"""
import csv, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEN = {"nhan_nguoi_1": "Tuấn", "nhan_nguoi_2": "Huy", "nhan_nguoi_3": "Nguyên"}
NHOM_CHOT = {"T01075": "bam_nut"}  # phiếu chia 3 hướng, nhóm bàn và chốt chung
# Nhóm làm rõ nhãn sau khi Huy mở app kiểm slide: tin chép đủ, đúng từng chữ câu gợi ý = bam_nut
CHOT_LAI = {"T01544": "bam_nut", "T02188": "bam_nut"}


def doc_phieu(thu_muc):
    phieu = {}
    for f in Path(thu_muc).glob("*.csv"):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            phieu.setdefault(r["ma_tin"], {})[r["nguoi"]] = r["nhan"].strip()
    return phieu


def chot(row, phieu):
    nhan, ghi_chu = chot_hop(row, phieu)
    if row["ma_tin"] in CHOT_LAI:
        return CHOT_LAI[row["ma_tin"]], f"{ghi_chu}; nhóm chốt lại {CHOT_LAI[row['ma_tin']]} (chép đủ, đúng từng chữ câu gợi ý trên slide)"
    return nhan, ghi_chu


def chot_hop(row, phieu):
    goc = [row[c] for c in TEN]
    if len(set(goc)) == 1:
        return goc[0], "khớp 3/3 khi gắn nhãn"
    p = phieu.get(row["ma_tin"], {})
    dem = Counter(v for v in p.values() if v)
    nhan, so = dem.most_common(1)[0] if dem else ("", 0)
    if so * 2 <= sum(dem.values()):
        ds = ", ".join(f"{k} {v}" for k, v in p.items())
        if row["ma_tin"] in NHOM_CHOT:
            return NHOM_CHOT[row["ma_tin"]], f"phiếu chia ba ({ds}), nhóm bàn rồi chốt"
        return "", "chưa chốt: " + ds
    khac = [f"{k}: {v}" for k, v in p.items() if v and v != nhan]
    return nhan, f"chốt sau họp {so}/{sum(dem.values())}" + (f" ({'; '.join(khac)})" if khac else "")


def ghi(path, phieu, bom):
    enc = "utf-8-sig" if bom else "utf-8"
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    cols = list(rows[0].keys())
    for r in rows:
        r["nhan_chot"], r["ghi_chu"] = chot(r, phieu)
    with open(path, "w", encoding=enc, newline="") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    phieu = doc_phieu(sys.argv[1])
    ghi(ROOT / "data/hand_label_sheet.csv", phieu, bom=True)
    rows = ghi(ROOT / "work/3-labeling/hand-labels.csv", phieu, bom=False)
    assert len(rows) == 30
    for r in rows:
        if not r["ghi_chu"].startswith("khớp"):
            print(r["ma_tin"], r["nhan_chot"] or "-", "|", r["ghi_chu"])
    print("đã chốt:", sum(bool(r["nhan_chot"]) for r in rows), "/ 30")
