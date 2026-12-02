# HW13：用 AI 與 lean4py（minilib）學 Lean 數學證明

> 這份作業把「Gemini 對 Lean 是什麼的回答」和課程的迷你函式庫
> [`04-理論/02-數學/_ai/lean4py`](https://github.com/ccc115a/alg/tree/main/04-%E7%90%86%E8%AB%96/02-%E6%95%B8%E5%AD%B8/_ai/lean4py)
> 結合起來。Gemini 的回答把這個迷你函式庫稱作 **lean-minilib**；
> 在課程原始碼中它的名字是 **lean4py**，本作業直接沿用 `lean4py` 套件。
>
> 一句話：**Lean 把「寫證明」變成「寫程式」；lean4py 則用 Python 把 Lean 的形狀縮小到可以在一堂課裡看完。**

---

## 0. 這份作業在做什麼？

| 問題 | 本作業的回答 |
|------|--------------|
| Lean 是什麼？ | 一個兼具程式語言與定理證明器雙重身分的工具 |
| 證明的本質是什麼？ | 命題即型別，證明即程式（Curry–Howard 同構） |
| 沒有 Mathlib 怎麼學？ | 用課程的 lean4py（minilib）從邏輯、自然數、代數、集合一路往上蓋 |
| AI 在這裡的角色？ | AI 負責「猜」證明，kernel／檢查器負責「驗」證明 |
| 本作業的成果？ | 5 個可執行範例、1 份真 Lean 4 對照檔、28 個單元測試 |

---

## 1. Lean 是什麼？（整理自 Gemini 的回答）

### 1.1 核心思想：證明就是程式

在傳統數學課上，證明寫在紙上，由老師人工批改；在 Lean 裡，
數學命題和程式碼是一體兩面的：

| 數學世界 | Lean／型別理論世界 |
|----------|-------------------|
| 命題 `P` | 型別 `P : Prop` |
| `P` 的證明 | 型別為 `P` 的程式項（term） |
| `P → Q` | 函數型別 `P → Q` |
| `P ∧ Q` | 乘積型別 `P × Q`（Lean 寫成 `P ∧ Q`） |
| `P ∨ Q` | 和型別 `P ⊕ Q`（Lean 寫成 `P ∨ Q`） |
| `True` | `Unit`（只有一個元素） |
| `False` | `Empty`（沒有元素） |

所以只要寫得出一個「吃進 `P` 的證明、吐出 `Q` 的證明」的函數，
而且能通過 Lean 的型別檢查器，就代表 `P → Q` 這個定理成立。
這就是希爾伯特「形式化公理系統」夢想的現代數位版，底層是
**依值型別理論（Dependent Type Theory）** 與丘奇的 **λ 演算**。

### 1.2 Lean 具體在做哪三件事？

1. **定義數學物件**：Lean 連自然數都不是內建的，而是用歸納型別
   （inductive type）從皮亞諾公理建出來：

   ```lean
   inductive Nat where
     | zero : Nat
     | succ : Nat → Nat
   ```

2. **陳述定理**：用 `theorem` 寫出想證明的性質，例如
   `∀ n : Nat, 0 + n = n`。

3. **一步步消滅目標**：用 tactic（`intro`、`induction`、`rw`、`simp` 等）
   把大目標拆成已知條件；當所有目標都變成 `No goals`，編譯器亮綠燈。

### 1.3 為什麼現在學界和 AI 都在用 Lean？

| 用途 | 說明 |
|------|------|
| 驗證關鍵軟硬體 | 測試只能說「試過的輸入沒問題」；證明能說「所有輸入都沒問題」 |
| AI 數學推理的裁判 | LLM 會產生幻覺，但 Lean 編譯器對就對、錯就錯 |
| 大型形式化專案 | Mathlib、CompCert、seL4、四色定理、Kepler 猜想等 |
| AI 數學競賽 | Google DeepMind 的 AlphaProof 用 Lean 達到 IMO 銀牌等級 |

Gemini 的回答把這個流程說得很清楚：

```text
LLM 提出猜想／證明
        ↓
寫成 Lean 程式
        ↓
Lean kernel 型別檢查
        ↓
過了才算定理；沒過就退回
```

---

## 2. 從計算理論看 Lean（接續 HW12）

HW12 整理了 Hilbert → Gödel → Church → Turing → Cook 的歷史線。
Lean 正好站在這條線的終點附近：

| 人物／理論 | 主張 | 和 Lean 的關係 |
|------------|------|----------------|
| Hilbert | 想把數學形式化、可判定 | Lean 是現代互動式形式化工具 |
| Gödel | 夠強的算術系統一定不完備 | Lean 不試圖自動證明一切；它只檢查你給的證明 |
| Church | λ 演算定義「計算」 | Lean 的證明項與底層語言都建立在 λ 演算上 |
| Turing | 停機問題不可判定 | tactic 可能不收斂；kernel 只負責檢查最後的證明項 |
| Cook–Levin | SAT 是 NP-Complete | Lean 的 `decide`／自動化策略也會碰到計算複雜度 |

一個重要的觀念轉換：

> **Lean 不是「自動證明所有定理」的魔法機器。**
> 它是「你寫證明，我幫你嚴格檢查」的證明助手。
> 這正好避開了「AI 胡說八道」的問題：AI 可以亂猜，但 kernel 不會亂放行。

---

## 3. minilib 在哪裡？lean4py 的定位

課程的 lean4py 是一個「用 Python 寫的迷你 mathlib」。
它沒有 Mathlib 那種上百萬行的規模，而是把 Lean 的核心觀念縮小成
幾個可以讀完的模組：

| lean4py 模組 | 對應的 Lean 概念 | 內容 |
|--------------|------------------|------|
| `logic.py` | `Prop`、`→`、`∧`、`∨`、`¬`、`↔` | 命題、聯結詞、`Theorem`、證明步驟 |
| `prover.py` | `decide`／自動化策略 | 真值表、語意 tableau、反例搜尋 |
| `tactics.py` | `intro`、`apply`、`cases`、`induction`… | tactic 的資料結構 |
| `nat.py` | `Nat`、`succ`、`Nat.rec` | 自然數、加法、乘法、有限歸納 |
| `sets.py` | `Set α := α → Prop` | 集合、聯集、交集、子集、卡氏積、冪集 |
| `algebra.py` | `class Group`／`Ring`／`Field` | 巖、半群、么半群、群、環、體 |
| `number_theory.py` | `Nat`／`Int` 數論 | gcd、質數、歐拉函數、中國餘數定理 |
| `linear_algebra.py` | `Module`／`Matrix` | 向量、矩陣、行列式、特徵值 |
| `real_analysis.py` | `Real`／極限／微積分 | 極限、導數、積分、泰勒展開 |
| `probability.py` | 機率空間 | 期望值、變異數、常態分布、貝氏定理 |
| `graph_theory.py` | 圖論 | BFS、DFS、Dijkstra、最小生成樹 |

### 3.1 但要誠實：lean4py 不是真正的 proof kernel

| 項目 | 真正的 Lean 4 | lean4py |
|------|---------------|---------|
| 命題 | `Prop` 是真實型別 | `Prop` 是 Python 物件 |
| 證明 | 證明項會被 kernel 檢查 | `Theorem` 只記錄 tactic 步驟，不檢查 |
| 命題邏輯 | `decide`／`simp`／tactic | 真值表、語意 tableau |
| 自然數 | 歸納型別，可證 `∀ n` | Python `int` 包裝，只能檢查具體的 `0..n` |
| 代數 | type class + 公理 | 有限 carrier 的窮舉檢查 |
| 集合 | `Set α := α → Prop` | Python `set`，只適合有限集合 |

**所以本作業的定位是：用 lean4py 觀察 Lean 的形狀與工作流，
再用 `lean/HW13.lean` 對照真正的 Lean 4 語法。**
真正的保證仍然要交給 Lean 的 kernel。

---

## 4. 專案結構

```text
homework2/HW13/
├── readme.md                 # 本文件
├── lean4py/                  # 課程的迷你函式庫（vendored，可直接 import）
│   ├── logic.py
│   ├── prover.py             # 本作業修正了 tableau 的展開 bug
│   ├── tactics.py
│   ├── nat.py
│   ├── sets.py
│   ├── algebra.py
│   └── ...                   # number_theory / linear_algebra / real_analysis / ...
├── examples/
│   ├── 01_logic_proofs.py    # 命題邏輯
│   ├── 02_nat_induction.py    # 自然數與歸納法
│   ├── 03_algebra_proofs.py   # 代數結構
│   ├── 04_set_proofs.py       # 集合
│   └── 05_ai_loop.py          # AI 提案、kernel 把關
├── lean/
│   └── HW13.lean             # 真正的 Lean 4 對照範例（core Lean，不需 Mathlib）
├── test_hw13.py              # 28 個 unittest
└── run_all.sh                # 一次跑完所有範例與測試
```

| 檔案 | 內容 |
|------|------|
| `lean4py/` | 從課程 repo 取出的迷你函式庫；本作業直接 vendored，不必 `pip install` |
| `examples/01_logic_proofs.py` | 命題、聯結詞、Lean 風格證明腳本、真值表／tableau、反例 |
| `examples/02_nat_induction.py` | 皮亞諾自然數、加法／乘法、`NatInduction`、與真 Lean `induction` 對照 |
| `examples/03_algebra_proofs.py` | Z5 交換群、Z6 環、S3 非交換群、減法不是半群 |
| `examples/04_set_proofs.py` | 集合律、子集、卡氏積、冪集 |
| `examples/05_ai_loop.py` | 模擬「AI 提出定理 → kernel 接受／退回」 |
| `lean/HW13.lean` | 真 Lean 4 的命題邏輯與 `Nat` 範例 |
| `test_hw13.py` | 邏輯、自然數、代數、集合、`Theorem` 物件共 28 個測試 |

---

## 5. 安裝與執行

### 5.1 Python 範例（不需要安裝任何套件）

需求：Python 3.10 以上。`lean4py` 已經放在 `HW13/lean4py/`，
所以不需要 `pip install lean4py`。

```bash
cd homework2/HW13

python3 examples/01_logic_proofs.py
python3 examples/02_nat_induction.py
python3 examples/03_algebra_proofs.py
python3 examples/04_set_proofs.py
python3 examples/05_ai_loop.py

python3 -m unittest -v test_hw13.py
```

或一次跑完：

```bash
cd homework2/HW13
./run_all.sh
```

### 5.2 真正的 Lean 4（可選）

`lean/HW13.lean` 只用 core Lean，不需要 Mathlib。安裝 Lean 4 後：

```bash
cd homework2/HW13/lean
lean HW13.lean
```

若沒有任何輸出，代表所有定理都被 Lean kernel 接受。
本作業的執行環境沒有可用的 Lean toolchain（下載逾時），
所以 `HW13.lean` 是「對照用」而非「本作業已驗證」；
Python 範例與測試則全部實際跑過。

---

## 6. lean4py 速查表

```python
from lean4py.logic import Prop, implies, and_, or_, not_, iff
from lean4py.logic import Theorem, assume, have, apply, exact
from lean4py.prover import truth_table_prove, tableau_prove, find_counterexample
from lean4py.nat import nat, succ, pred, nat_add, nat_mul, NatInduction
from lean4py.sets import Set_from, union, intersection, subset, cartesian, power_set
from lean4py.algebra import Magma, Semigroup, Monoid, Group, AbelianGroup, Ring
```

| 函式／類別 | 用途 | Lean 對應 |
|------------|------|-----------|
| `Prop('p')` | 建立命題變數 | `p : Prop` |
| `p >> q`／`implies(p, q)` | 蘊含 | `p → q` |
| `p & q`／`and_(p, q)` | 且 | `p ∧ q` |
| `p | q`／`or_(p, q)` | 或 | `p ∨ q` |
| `~p`／`not_(p)` | 非 | `¬p` |
| `iff(p, q)` | 若且唯若 | `p ↔ q` |
| `Theorem(name, prop, steps)` | 定理物件 | `theorem name : prop := by ...` |
| `assume`／`have`／`apply`／`exact` | 證明步驟 | `intro`／`have`／`apply`／`exact` |
| `truth_table_prove(f)` | 真值表檢查恆真 | `decide` |
| `tableau_prove(f)` | 語意 tableau 檢查 | 自動化策略 |
| `find_counterexample(f)` | 找反例 | 反例搜尋 |
| `nat(n)`／`succ(n)` | 自然數 | `Nat`／`Nat.succ` |
| `NatInduction.prove(P, n)` | 檢查 `P(0)..P(n)` | `induction n with ...` |
| `Set_from([...])` | 建立集合 | `{...} : Set α` |
| `union`／`intersection`／`subset` | 集合運算 | `∪`／`∩`／`⊆` |
| `Group(...)`／`Ring(...)` | 代數結構 | `class Group`／`class Ring` |

> 注意：`lean4py/__init__.py` 同時匯出了 `nat.zero` 和 `number_theory.zero`，
> 後者會覆蓋前者。本作業一律從子模組 import，或直接用 `nat(0)`，
> 避免 `zero()` 變成 `Integer(0)`。

---

## 7. 範例 1：命題邏輯

### 7.1 命題與聯結詞

```python
from lean4py.logic import Prop, implies, and_, or_, not_, iff

p, q = Prop('p'), Prop('q')
print(p >> q)   # Prop('(p → q)')
print(p & q)    # Prop('(p ∧ q)')
print(p | q)    # Prop('(p ∨ q)')
print(~p)       # Prop('¬p')
print(iff(p, q))  # Prop('((p → q) ∧ (q → p))')
```

### 7.2 Lean 風格的證明腳本

```python
from lean4py.logic import Theorem, assume, have, apply, exact

modus_ponens = Theorem(
    'modus_ponens',
    implies(and_(p, implies(p, q)), q),
    [
        assume('h', and_(p, implies(p, q))),
        have('hp', p, from_='h'),
        have('hpq', implies(p, q), from_='h'),
        apply('hpq'),
        exact(p),
    ],
)
```

輸出：

```text
theorem modus_ponens : ((p ∧ (p → q)) → q)
  assume 'h', (p ∧ (p → q))
  have 'hp', p, 'h'
  have 'hpq', (p → q), 'h'
  apply 'hpq'
  exact p
```

**重要**：`Theorem` 只是把步驟記錄下來，不會自動檢查。
真正負責判定的是 `truth_table_prove` 或 `tableau_prove`。

### 7.3 交給檢查器

| 命題 | 真值表 | tableau | 反例 |
|------|--------|---------|------|
| `p → p` | True | True | — |
| `(p ∧ q) → p` | True | True | — |
| modus ponens | True | True | — |
| 排中律 `p ∨ ¬p` | True | True | — |
| De Morgan 1 | True | True | — |
| De Morgan 2 | True | True | — |
| 逆否命題 | True | True | — |
| 三段論 | True | True | — |
| `p → q`（不成立） | False | False | `{'p': True, 'q': False}` |
| `(p → q) → (q → p)`（不成立） | False | False | `{'p': False, 'q': True}` |

### 7.4 真 Lean 4 對照

```lean
theorem id_imp (p : Prop) : p → p := by
  intro h
  exact h

theorem and_comm (p q : Prop) : p ∧ q → q ∧ p := by
  intro h
  exact ⟨h.2, h.1⟩

theorem modus_ponens (p q : Prop) : (p → q) → p → q := by
  intro hpq hp
  exact hpq hp
```

| lean4py | Lean 4 |
|---------|--------|
| `assume('h', p)` | `intro h` |
| `exact(p)` | `exact h` |
| `apply('hpq')` | `apply hpq` |
| `truth_table_prove(f)` | kernel 檢查證明項 |

---

## 8. 範例 2：自然數與數學歸納法

### 8.1 用 `succ` 造自然數

```python
from lean4py.nat import nat, succ, pred

def numeral(n):
    result = nat(0)
    for _ in range(n):
        result = succ(result)
    return result

print(numeral(3))       # Nat(3)
print(pred(numeral(3))) # Nat(2)
```

### 8.2 有限範圍的歸納驗證

```python
from lean4py.nat import nat, nat_add, nat_mul, NatInduction

P = lambda k: nat_add(nat(0), k) == k
print(NatInduction.prove(P, nat(8)))  # True

bad = lambda k: nat_add(k, nat(0)) == nat_add(k, nat(1))
print(NatInduction.prove(bad, nat(8)))  # False
```

`NatInduction.prove(P, n)` 會真的檢查 `P(0), P(1), ..., P(n)`。
這不是對「所有 `n`」的符號證明，而是有限範圍的驗證：

| n | `0+n=n` | `n+0=n` | `n*1=n` | `n+n=2*n` | `n+0=n+1`（錯） |
|---|---------|---------|---------|-----------|------------------|
| 0 | True | True | True | True | False |
| 1 | True | True | True | True | False |
| 2 | True | True | True | True | False |
| … | … | … | … | … | … |
| 8 | True | True | True | True | False |

### 8.3 真 Lean 4 的 `induction`

```lean
theorem zero_add (n : Nat) : 0 + n = n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [Nat.add_succ, ih]
```

差異：

- Lean 的 `induction` 會產生「任意 `n`」的符號目標：
  base case 證 `P(0)`，step case 用 `ih : P(n)` 證 `P(n+1)`。
- lean4py 只能對具體的 `0..n` 逐一檢查。
- 有限枚舉可以抓錯，但不能取代真正的 `∀ n` 歸納證明。

---

## 9. 範例 3：代數結構

### 9.1 Z5：交換群

```python
from lean4py.algebra import AbelianGroup

Z5 = AbelianGroup(
    'Z5', set(range(5)),
    lambda a, b: (a + b) % 5,
    0,
    lambda a: (5 - a) % 5,
)

print(Z5.is_group())    # True
print(Z5.is_abelian())  # True
```

| 公理 | 結果 |
|------|------|
| 封閉性 | True |
| 結合律 | True |
| 單位元 | True（`e = 0`） |
| 反元素 | True |
| 交換律 | True |

### 9.2 Z6：環

```python
from lean4py.algebra import Ring

Z6 = Ring(
    'Z6', set(range(6)),
    lambda a, b: (a + b) % 6, 0,
    lambda a: (6 - a) % 6,
    lambda a, b: (a * b) % 6, 1,
)

print(Z6.is_ring())  # True
```

### 9.3 S3：非交換群

用三個元素的排列（permutation）實作 S3：

```python
import itertools
from lean4py.algebra import Group

def compose(a, b):
    return tuple(a[b[i]] for i in range(3))

def inverse(a):
    return tuple(a.index(i) for i in range(3))

S3 = Group(
    'S3',
    set(itertools.permutations(range(3))),
    compose,
    (0, 1, 2),
    inverse,
)

print(S3.is_group())    # True
print(S3.is_abelian())  # False
```

非交換的見證：

```text
a     = (0, 2, 1)
b     = (1, 2, 0)
a ∘ b = (2, 1, 0)
b ∘ a = (1, 0, 2)
```

### 9.4 反例：`(Z, -)` 不是半群

```python
from lean4py.algebra import Magma

Sub = Magma('Sub', set(range(-3, 4)), lambda a, b: a - b)
print(Sub.is_associative())  # False
```

取 `a=1, b=2, c=3`：

```text
(a - b) - c = -4
a - (b - c) =  2
```

兩者不相等，所以減法不滿足結合律。

> 為什麼有限窮舉可以算證明？
> 因為 carrier 是有限的，`is_associative()` 真的檢查了「所有」`a, b, c`
> 的組合。對這個有限結構來說，窮舉就是完整的證明。
> 無限結構（例如 `Nat`、`Int`）就需要真正的符號證明。

---

## 10. 範例 4：集合

### 10.1 集合律

```python
from lean4py.sets import Set_from, union, intersection

A = Set_from([1, 2, 3])
B = Set_from([2, 3, 4])
C = Set_from([3, 4, 5])

print(union(A, B))                    # {1, 2, 3, 4}
print(intersection(A, B))             # {2, 3}
print(union(A, B) == union(B, A))     # True
```

| 集合律 | 結果 |
|--------|------|
| `A ∪ B = B ∪ A`（交換律） | OK |
| `A ∩ B = B ∩ A`（交換律） | OK |
| `(A ∪ B) ∪ C = A ∪ (B ∪ C)`（結合律） | OK |
| `A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C)`（分配律） | OK |
| `A ∪ (B ∩ C) = (A ∪ B) ∩ (A ∪ C)`（分配律） | OK |
| `A ∪ A = A`（冪等律） | OK |
| `A ∩ A = A`（冪等律） | OK |

### 10.2 子集、卡氏積、冪集

```python
from lean4py.sets import subset, union, intersection, difference
from lean4py.sets import cartesian, power_set, Set_from

A = Set_from([1, 2])
D = Set_from([1, 4])

print(subset(A, union(A, D)))              # True
print(subset(intersection(A, D), A))       # True
print(subset(difference(A, D), A))         # True

print(cartesian(Set_from([1, 2]), Set_from(['a', 'b'])))
# {(1, 'a'), (1, 'b'), (2, 'a'), (2, 'b')}

for n in range(5):
    print(n, len(power_set(Set_from(range(n)))._elems))
# 0 1, 1 2, 2 4, 3 8, 4 16
```

### 10.3 注意：`complement` 只是佔位符

真正的補集需要一個全集 `U`，定義成 `U \ A`。
lean4py 的 `complement(A)` 目前直接回傳 `A`，
所以本作業不使用它證 De Morgan。這是 minilib 的一個已知限制。

---

## 11. 範例 5：AI 提案，kernel 把關

這個範例模擬「AI 提出一批定理，檢查器逐一判定」的流程：

| AI 的宣稱 | AI 認為 | kernel 判定 | 反例 |
|-----------|---------|-------------|------|
| `p → p` | True | True | — |
| `p → (q → p)` | True | True | — |
| `(p ∧ q) → p` | True | True | — |
| `p → (p ∧ q)` | False | False | `{'p': True, 'q': False}` |
| `(p → q) → (q → p)` | False | False | `{'p': False, 'q': True}` |
| `¬(p ∧ q) ↔ (¬p ∨ ¬q)` | True | True | — |
| `(p → q) ∧ (q → r) → (p → r)` | True | True | — |

kernel 接受 5 個，拒絕 2 個。被拒絕的不是「AI 不夠努力」，
而是命題本身不成立；反例就是最直接的反駁。

### 11.1 但 lean4py 只檢查命題，不檢查證明步驟

```python
theorem = Theorem(
    'modus_ponens',
    implies(and_(p, implies(p, q)), q),
    [assume('h', ...), have('hp', ...), apply('hpq'), exact(p)],
)

truth_table_prove(theorem.prop)  # True：命題正確
# 但 theorem.proof 裡的步驟沒有被驗證
```

真正的 Lean 會把每一步 tactic 展開成證明項，交給 kernel 做型別檢查。
所以就算 AI 亂寫證明步驟，Lean 也不會放行。這是 lean4py 和真 Lean
最大的差別，也是為什麼本作業要另外放一份 `lean/HW13.lean`。

### 11.2 AlphaProof 的策略

```text
LLM：負責「猜」——提出猜想、證明草稿、下一步 tactic
Lean：負責「驗」——kernel 檢查證明項是否真的具有該型別
```

這就是為什麼 AI 數學需要 Lean：**自然語言可以模糊，型別檢查不行。**

---

## 12. 真正的 Lean 4 對照檔

`lean/HW13.lean` 只用 core Lean，不需要 Mathlib：

```lean
namespace HW13

theorem id_imp (p : Prop) : p → p := by
  intro h
  exact h

theorem and_comm (p q : Prop) : p ∧ q → q ∧ p := by
  intro h
  exact ⟨h.2, h.1⟩

theorem modus_ponens (p q : Prop) : (p → q) → p → q := by
  intro hpq hp
  exact hpq hp

theorem or_comm (p q : Prop) : p ∨ q → q ∨ p := by
  intro h
  cases h with
  | inl hp => exact Or.inr hp
  | inr hq => exact Or.inl hq

example (p q : Prop) (h : p ∧ q) : q ∧ p := by
  constructor
  · exact h.2
  · exact h.1

theorem add_zero' (n : Nat) : n + 0 = n := rfl

end HW13
```

執行：

```bash
cd homework2/HW13/lean
lean HW13.lean
```

| lean4py | Lean 4 |
|---------|--------|
| `Prop('p')` | `p : Prop` |
| `implies(p, q)` | `p → q` |
| `and_(p, q)` | `p ∧ q` |
| `or_(p, q)` | `p ∨ q` |
| `not_(p)` | `¬p` |
| `assume('h', p)` | `intro h` |
| `have('hp', p, from_='h')` | `have hp : p := h` |
| `apply('hpq')` | `apply hpq` |
| `exact(p)` | `exact h` |
| `NatInduction.prove(P, n)` | `induction n with ...` |
| `truth_table_prove(f)` | kernel 檢查 |

---

## 13. 測試結果

```bash
cd homework2/HW13
python3 -m unittest -v test_hw13.py
```

實際輸出（節錄）：

```text
test_identity_is_valid ... ok
test_excluded_middle_is_valid ... ok
test_modus_ponens_is_valid ... ok
test_de_morgan ... ok
test_contrapositive ... ok
test_hypothetical_syllogism ... ok
test_invalid_p_implies_q ... ok
test_invalid_converse ... ok
test_truth_table_and_tableau_agree ... ok
test_induction_zero_add ... ok
test_induction_mul_one ... ok
test_induction_detects_false_claim ... ok
test_z5_is_abelian_group ... ok
test_z6_is_ring ... ok
test_s3_is_non_abelian_group ... ok
test_subtraction_not_associative ... ok
test_distributive_laws ... ok
test_cartesian_size ... ok
test_power_set_size ... ok
test_theorem_records_proof_steps ... ok

----------------------------------------------------------------------
Ran 28 tests in 0.010s

OK
```

| 測試類別 | 數量 | 內容 |
|----------|------|------|
| `TestLogic` | 13 | 命題、聯結詞、真值表、tableau、反例、可滿足性 |
| `TestNaturalNumbers` | 5 | `succ`／`pred`、加法乘法、有限歸納、錯誤命題 |
| `TestAlgebra` | 4 | Z5、Z6、S3、減法非結合 |
| `TestSets` | 6 | 交換律、分配律、子集、卡氏積、冪集、空集合 |
| `TestTheoremObject` | 1 | `Theorem` 是否正確記錄證明步驟 |

---

## 14. lean4py 的限制與本作業的修正

| 限制／問題 | 說明 | 本作業的處理 |
|------------|------|--------------|
| `Theorem` 不檢查證明 | 只記錄 tactic 步驟 | 用 `truth_table_prove`／`tableau_prove` 另外檢查命題 |
| `Nat` 是 Python `int` | 看不到 `succ(zero)` 的原始建構子 | 用 `numeral(n)` 示範；真歸納交給 Lean |
| `NatInduction` 只做有限檢查 | 不是 `∀ n` 的符號證明 | README 明確標示，並附真 Lean `induction` 對照 |
| 命題變數只抓單字母 | `_extract_var_names` 只認 `^[a-zA-Z]$` | 範例一律用 `p`、`q`、`r` |
| `tableau_prove` 的 `_expanded` 共享 bug | 同一個公式物件在多個分支間共用 `_expanded`，導致有效命題被誤判 | 本作業的 `lean4py/prover.py` 改成每個 branch 各自記錄 `expanded` |
| `complement` 是佔位符 | 直接回傳原集合，沒有全集概念 | 不使用它證 De Morgan，並在範例中說明 |
| `__init__.py` 的 `zero` 名稱衝突 | `number_theory.zero` 覆蓋 `nat.zero` | 一律從子模組 import，或使用 `nat(0)` |
| `probability.py` 需要 scipy | 部分函式會 `import scipy` | 本作業不使用機率模組，測試不需 scipy |

### 14.1 關於 `tableau_prove` 的修正

原始版本的 `_expand_branch` 會把 `_expanded` 標記在公式物件上。
同一個公式物件可能同時出現在多個分支，於是第一個分支展開後，
其他分支會誤以為「已經展開過」，造成有效命題被判定為 False。
本作業改成 `TableauBranch.expanded` 這個 per-branch 集合，
並在分支複製時一起帶走。修正後，真值表與 tableau 在範例中的
10 個命題上完全一致。

---

## 15. 習題

1. 用 `truth_table_prove` 證明 `(p → q) → (¬q → ¬p)`，並在 `lean/HW13.lean` 用 Lean 寫一次。
2. 證明 `¬(p ∨ q) ↔ (¬p ∧ ¬q)`；分別用真值表與 tableau 檢查。
3. 用 Lean 的 `induction` 證明 `0 + n = n`，再證明 `n + 0 = n`。
4. 用 Lean 證明加法結合律 `a + b + c = a + (b + c)`。
5. 在 lean4py 找一個「不是半群」的巖，並給出一個具體反例。
6. 用 Lean 證明 `A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C)`（提示：`ext x; simp [and_or_left]` 或 `tauto`）。
7. 請 AI 產生 `Nat.add_comm` 的 Lean 證明，實際丟進 Lean 檢查；若失敗，請 AI 根據錯誤訊息修正。
8. 解釋為什麼 `p → q` 不是定理，但 `p → (q → p)` 是定理。

---

## 16. 參考資料

- Gemini 對話（本作業的起點）：
  <https://share.gemini.google/KhMbQcdpIJeU>
- Lean 4 定理證明（中文版）：
  <https://www.leanprover.cn/tp-lean-zh/>
- Mathematics in Lean：
  <https://leanprover-community.github.io/mathematics_in_lean/>
- Lean 4 官方網站：
  <https://lean-lang.org/>
- Mathlib4：
  <https://github.com/leanprover-community/mathlib4>
- 課程 lean4py 原始碼：
  <https://github.com/ccc115a/alg/tree/main/04-%E7%90%86%E8%AB%96/02-%E6%95%B8%E5%AD%B8/_ai/lean4py>
- AlphaProof（DeepMind）：
  <https://deepmind.google/discover/blog/ai-solves-imo-problems-at-silver-medal-level/>

---

## 17. 來源與授權

- `lean4py/` 來自課程 repo 的 `04-理論/02-數學/_ai/lean4py`，
  作者為陳鍾誠（Chung-Chen Chen），授權為 MIT。
- 本作業的 `lean4py/prover.py` 修正了 `tableau_prove` 的
  per-branch `expanded` 問題；其餘模組保持原樣。
- 第 1 節的觀念整理自 Gemini 的回答，並改寫成適合本課程的說明。
- 本作業的 Python 範例與 28 個測試皆已實際執行通過。
