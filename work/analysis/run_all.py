"""Chạy lại toàn bộ số liệu theo đúng thứ tự. Chạy: python run_all.py (trong work/analysis)."""
import subprocess
import sys
for s in ["forks.py", "metrics.py", "segments.py", "stage3_eval.py", "dash_data.py"]:
    print("==>", s, flush=True)
    subprocess.run([sys.executable, s], check=True, stdout=subprocess.DEVNULL)
print("xong: work/dashboard/dash_data.js đã cập nhật")
