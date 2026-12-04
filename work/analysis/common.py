"""Nạp data và các luật dùng chung cho mọi chặng. Chạy từ gốc repo."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
D = str(ROOT / "data") + "/"
OUT = ROOT / "work" / "analysis" / "out"
WIN_START = "2026-10-07"  # ngày đầu mà 02, 04, 05, 06 đều đang ghi (06 bắt đầu 07/10)
WIN_END = "2026-11-30 23:59:59"
NB_LAUNCH = "2026-11-17"
DROP_GROUPS = {"dev", "labcoach-k3"}  # N1, phương án chọn
NO_GROUP = "(không ghi)"
BTN_PREFIX = "giải thích giúp mình đoạn này"
BTN_WRONG = "Vì sao mình chọn sai câu này"
FULL = 0.9  # N3: ngưỡng xem hết, tính trên phần video đã phát, đoạn trùng tính 1 lần


def read(name):
    return pd.read_csv(D + name, encoding="utf-8-sig")


def load():
    t = {k: read(f) for k, f in {
        "L": "01_learners.csv", "S": "02_app_sessions.csv", "VD": "03_videos.csv",
        "V": "04_video_events.csv", "C": "05_tutor_chat.csv", "A": "06_ai_classmate_messages.csv",
        "E": "07_notebook_entries.csv", "N": "08_notebook_events.csv"}.items()}
    for k in ("S", "V", "C", "A", "N"):
        t[k]["ts"] = pd.to_datetime(t[k]["thoi_diem_vn"])
    t["E"]["ts"] = pd.to_datetime(t["E"]["tao_luc_vn"])
    t["C"]["bam_nut"] = is_button(t["C"]["cau_hoc_vien_viet"])
    return t


def is_button(s):
    s = s.astype(str).str.strip()
    return s.str.lower().str.startswith(BTN_PREFIX) | s.str.contains(BTN_WRONG, regex=False)


# Luật "AI không trả lời" (bản 3, đọc tay từng nhóm câu để chỉnh):
# - bản 1 bắt nhầm "Phần này ngoài bài giảng, mình bổ sung: ..." (AI vẫn trả lời) -> loại SUPPLEMENT
# - bản 2 sót câu hay gặp nhất "mình chỉ trả lời trong phạm vi bài đang học" -> thêm vào REFUSE
# - tách câu AI hỏi lại vì tin mơ hồ (CLARIFY) khỏi câu từ chối vì ngoài bài
REFUSE = (r"ngoài phạm vi|ngoài bài|không thuộc phạm vi|không có thông tin trong bài"
          r"|nằm ngoài (?:phạm vi|bài|phần|nội dung|video|đoạn)|chưa có căn cứ|không có căn cứ"
          r"|chưa trả lời được|không trả lời được|không có trong bài|không nằm trong (?:bài|đoạn)"
          r"|chỉ (?:trả lời|giải đáp|nói được|giải thích)(?: các câu hỏi liên quan| trong phạm vi)")
SUPPLEMENT = "ngoài bài giảng, mình bổ sung"
CLARIFY = r"chưa rõ|mơ hồ|chưa biết bạn|chưa đủ để mình biết|nói rõ hơn|nêu cụ thể"


def refusal(answers):
    """Trả về (từ chối vì ngoài bài, hỏi lại vì tin mơ hồ); cả hai đều là AI không trả lời."""
    a = answers.astype(str).str.lower()
    no = a.str.contains(REFUSE) & ~a.str.contains(SUPPLEMENT, regex=False)
    clar = no & a.str.contains(CLARIFY)
    return no & ~clar, clar


def full_times(V, VD, thr=FULL):
    """Thời điểm mỗi cặp người×video lần đầu đạt >= thr thời lượng (hợp các đoạn, theo thứ tự thời gian)."""
    f = V[(V.su_kien == "video_segments_flushed") & V.cac_doan_da_xem.notna()].sort_values("ts")
    dur = VD.set_index("video").do_dai_giay
    out = {}
    for (h, v), g in f.groupby(["ma_hv", "video"]):
        d = dur.get(v)
        if not d or d != d:
            continue
        spans = []
        for ts, s in zip(g.ts, g.cac_doan_da_xem):
            spans += parse_spans(s)
            if merge_len(spans) >= thr * d:
                out[(h, v)] = ts
                break
    return pd.Series(out, name="t_full").rename_axis(["ma_hv", "video"])


def keep_ids(L, drop_no_group=False):
    drop = set(DROP_GROUPS) | ({NO_GROUP} if drop_no_group else set())
    return set(L.loc[~L.nhom_lop.isin(drop), "ma_hv"])


def merge_len(spans):
    """Tổng độ dài hợp các đoạn [a,b] (đoạn trùng tính 1 lần)."""
    tot, cur_a, cur_b = 0.0, None, None
    for a, b in sorted(spans):
        if cur_b is None or a > cur_b:
            if cur_b is not None:
                tot += cur_b - cur_a
            cur_a, cur_b = a, b
        else:
            cur_b = max(cur_b, b)
    return tot + ((cur_b - cur_a) if cur_b is not None else 0.0)


def parse_spans(s):
    out = []
    for p in str(s).split(";"):
        if "-" in p:
            a, b = p.split("-", 1)
            try:
                a, b = float(a), float(b)
            except ValueError:
                continue
            if b > a:
                out.append((a, b))
    return out


def views(V, VD):
    """Một dòng = một cặp người × video: phần đã phát (hợp, và cộng thẳng), có sự kiện ended không."""
    f = V[V.su_kien == "video_segments_flushed"].dropna(subset=["cac_doan_da_xem"])
    spans = f.groupby(["ma_hv", "video"]).cac_doan_da_xem.apply(
        lambda s: [x for v in s for x in parse_spans(v)])
    out = spans.to_frame("spans").reset_index()
    out["union_s"] = out.spans.apply(merge_len)
    out["sum_s"] = out.spans.apply(lambda sp: sum(b - a for a, b in sp))
    opened = V[V.su_kien == "video_opened"].groupby(["ma_hv", "video"]).size().rename("n_open")
    ended = V[V.su_kien == "video_ended"].groupby(["ma_hv", "video"]).size().rename("n_ended")
    keys = pd.concat([opened, ended], axis=1).reset_index()
    out = keys.merge(out, on=["ma_hv", "video"], how="outer")
    out[["n_open", "n_ended", "union_s", "sum_s"]] = out[["n_open", "n_ended", "union_s", "sum_s"]].fillna(0)
    out = out.merge(VD[["video", "ngay_hoc", "do_dai_giay"]], on="video", how="left")
    out["cov"] = out.union_s / out.do_dai_giay
    out["cov_sum"] = out.sum_s / out.do_dai_giay
    out["full_cov"] = out["cov"] >= FULL
    out["full_ended"] = out.n_ended > 0
    return out


def learning_days(t, ids, start=WIN_START):
    """Ngày có hành động học: phát video có đoạn, gửi tin tự viết, viết hoặc nhờ nhận xét sổ."""
    V, C, N = t["V"], t["C"], t["N"]
    v = V[(V.su_kien == "video_segments_flushed") & V.cac_doan_da_xem.notna()][["ma_hv", "ts"]]
    c = C[~C.bam_nut][["ma_hv", "ts"]]
    n = N[N.su_kien == "so_hieu_bai_reviewed"][["ma_hv", "ts"]]
    x = pd.concat([v, c, n])
    x = x[x.ma_hv.isin(ids) & (x.ts >= start) & (x.ts <= WIN_END)]
    x["d"] = x.ts.dt.normalize()
    return x[["ma_hv", "d"]].drop_duplicates()


def any_trace(t, ids, start):
    parts = [t[k][["ma_hv", "ts"]] for k in ("S", "V", "C", "A", "N")]
    x = pd.concat(parts)
    x = x[x.ma_hv.isin(ids) & (x.ts >= start) & (x.ts <= WIN_END)]
    return x
