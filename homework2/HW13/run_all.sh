#!/usr/bin/env bash
# 執行 HW13 的所有 Python 範例與測試
set -euo pipefail

cd "$(dirname "$0")"

echo "== 範例 1：命題邏輯 =="
python3 examples/01_logic_proofs.py

echo
echo "== 範例 2：自然數與歸納法 =="
python3 examples/02_nat_induction.py

echo
echo "== 範例 3：代數結構 =="
python3 examples/03_algebra_proofs.py

echo
echo "== 範例 4：集合 =="
python3 examples/04_set_proofs.py

echo
echo "== 範例 5：AI + kernel =="
python3 examples/05_ai_loop.py

echo
echo "== 單元測試 =="
python3 -m unittest -v test_hw13.py
