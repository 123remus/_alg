# HW12：計算理論導讀 —— 從希爾伯特到 P/NP

本週整理 [ccc115a/alg 的「04-理論/01-計算理論」](https://github.com/ccc115a/alg/tree/main/04-%E7%90%86%E8%AB%96/01-%E8%A8%88%E7%AE%97%E7%90%86%E8%AB%96) 與其中的 [`_book`](https://github.com/ccc115a/alg/tree/main/04-%E7%90%86%E8%AB%96/01-%E8%A8%88%E7%AE%97%E7%90%86%E8%AB%96/_book) 講義。

> 講義主軸：**數學能不能完全形式化？什麼是可以計算的？可計算的東西能不能快速計算？**

六章可以串成一條歷史線：

```text
Hilbert：希望數學完整、一致、可判定
   ↓
Gödel：完備定理成立，但含算術的系統一定不完備
   ↓
Church / Turing：定義「計算」；λ 演算 ≡ 圖靈機；停機問題不可判定
   ↓
Chomsky：語言依文法與自動機分成四層
   ↓
Cook / Levin：在可計算之上談效率；SAT 是 NP-Complete
```

> 註：`_book/README.md` 列有 `07-馮紐曼的報告`、`08-從語言到機器`，但目前講義資料夾中沒有這兩份 `.md`，所以本筆記只整理實際存在的 01～06 章。

---

## 1. 希爾伯特的問題：想把數學變成一套符號機器

### 1.1 歷史背景

- 1900 年，Hilbert 在巴黎國際數學家大會提出 23 個問題。
- 第 2 題問的是：**算術公理是否相容**。
- 靈感來自歐幾里得的公理化幾何、亞里斯多德的三段論，以及後來的一階邏輯、布林邏輯與 Modus Ponens。

### 1.2 Hilbert 計劃

Hilbert 希望數學可以變成形式系統：

| 目標 | 意思 |
|------|------|
| 形式化 | 數學命題與證明都變成嚴格符號序列 |
| 完備性 Completeness | 每個命題都能證明或反證 |
| 一致性 Consistency | 不能同時證明 `P` 與 `¬P` |
| 保守性 Conservativity | 理想方法不會推出新的古典數學矛盾 |
| 可判定性 Decidability | 有演算法能判斷任意命題真偽：Entscheidungsproblem |

講義中的 `inference.py` 用知識庫與前向推論示範「只靠符號規則推導」的想法：

```bash
cd _book/code/01-希爾伯特的問題/01-inference
python inference.py test.kb
python inference.py animal.kb
```

**本週結論**：Hilbert 的形式化理想很成功，但「完備且可判定」的夢想先後被 Gödel、Church、Turing 否定。

---

## 2. Gödel 的定理：完備與不完備不是同一件事

### 2.1 從悖論到 ZFC

羅素悖論（理髮師悖論）動搖了樸素集合論，後來 Zermelo 1908、Fraenkel 與 Skolem 1922 逐步形成 ZFC 公理系統。這說明了：直觀上合理的「集合」定義，形式化後可能自相矛盾。

### 2.2 完備定理 ≠ 不完備定理

**Gödel 完備定理（1929）**：

\[
\Gamma \models \varphi \iff \Gamma \vdash \varphi
\]

意思是：在一階邏輯中，「語意上有效」若且唯若「存在形式證明」。所以一階邏輯本身是完備的。

**Gödel 第一不完備定理（1931）**：

> 任何一致、可有效列舉，且足以表達基本算術的形式系統 `T`，都存在語句 `G`，使得 `T ⊬ G` 且 `T ⊬ ¬G`。

若系統可靠（或 ω-一致），這個 `G` 在標準自然數模型中為真，但系統內證明不了它。

直觀的自指形式：

```text
G 的意思大致是：「G 在這個系統中不可證明」
```

- 若 `T` 證明了 `G`，那 `G` 說的「不可證明」就是假的，系統出問題。
- 若 `T` 證明不了 `G`，那 `G` 說的內容正好是真的，但它無法在系統內被證明。

**第二不完備定理**：

> 這類系統若一致，就不能在系統內部證明自己的一致性 `Con(T)`。

### 2.3 常被講錯的地方

講義用「ZFC 完備、ZFC + PA 不完備」作教學對比，但嚴格來說：

- ZFC 本身已經能解釋足夠的算術。
- 因此若 ZFC 一致，ZFC 自己就不完備。
- 不完備不是因為「多加了 PA」才突然出現。

**記憶口訣**：

```text
完備定理：一階邏輯的「有效式」都有證明。
不完備定理：夠強的算術理論中，有「真的」命題無法在系統內證明。
```

---

## 3. Church 的函數：只用函數就能寫出計算

### 3.1 λ 演算語法

λ 項只有三種：

```text
x          變數
λx.M       抽象（定義單參數函數）
(M N)      應用（把 M 套用到 N）
```

兩個最重要規則：

| 規則 | 意思 | 例子 |
|------|------|------|
| α-conversion | 改名不改變意義 | `λx.x` ≡ `λy.y` |
| β-reduction | 代換參數 | `(λx.x+1) 2 → 2+1` |

λ 演算沒有 `if`、數字、bool、迴圈等內建東西，全部都要用函數編碼。

### 3.2 用函數編碼資料

| 概念 | Church 編碼 |
|------|-------------|
| TRUE | `λt.λf.t` |
| FALSE | `λt.λf.f` |
| IF | `λc.λt.λf.c t f` |
| NOT | `λc.c FALSE TRUE` |
| AND | `λp.λq.p q p` |
| OR | `λp.λq.p p q` |
| 數字 n | `λf.λx.fⁿ x` |
| 0 | `λf.λx.x` |
| SUCC | `λn.λf.λx.f (n f x)` |
| PLUS | `λm.λn.λf.λx.m f (n f x)` |
| PAIR | `λx.λy.λf.f x y` |
| CAR / CDR | `p TRUE` / `p FALSE` |

把 Church 數字轉回 Python 整數：

```python
church_to_int(n) = n(lambda x: x + 1)(0)
```

### 3.3 Y Combinator：沒有名字也能遞迴

λ 演算的函數沒有名字，但仍要寫階乘、Fibonacci。Y combinator 滿足：

\[
Y F = F (Y F)
\]

因此 `Y F` 就是 `F` 的不動點，可以製造遞迴。

純 call-by-name 版本：

```text
Y = λf.(λx.f (x x))(λx.f (x x))
```

Python 是 eager evaluation，直接寫 `x x` 會先無限展開，所以講義使用 η-展開或 Z combinator 延遲自應用：

```text
Y = λf.(λx.f (λy.x x y))(λx.f (λy.x x y))
```

### 3.4 不可判定性

Church 1936 證明：

> 不存在通用演算法能判斷兩個 λ 項是否等價（能否透過 α/β 轉換互相變形）。

這就是停機問題在 λ 演算世界中的 version：你無法靠一個控制器的「呼叫看看」判斷另一段程式會不會停。

### 3.5 程式示範

```bash
cd lambda/01-full && python lambdaCalculus.py
cd ../02-short && sh test.sh
cd ../03-interpreter && sh test.sh
cd ../03-interpreter && python lambda.py example/fact.lc

cd ../../_book/code/03-丘奇的函數
python lambdaCalculus.py
python 01-bool/bool.py
python 02-if/if.py
python 04-numerial/numerial.py
python 05-list/list.py
python 06-ycombinator/ycombinator.py
python 06-ycombinator/zcombinator.py
```

`03-interpreter/lambda.py` 是真正的 λ parser/evaluator：做 tokenize、left-associative application、`name = expr;` 定義、capture-avoiding substitution、call-by-name 與 normalize。

---

## 4. 圖靈的機器：把「計算」變成讀寫磁帶

### 4.1 從 FSM 到 Turing Machine

**有限狀態機 FSM / DFA**：

\[
M = (\Sigma, S, s_0, \delta, F), \qquad \delta: S \times \Sigma \to S
\]

- 記憶只有有限的狀態。
- 能記「奇偶」、「目前階段」、「前綴類型」。
- 不能記無限多個 `a` 的數量。

**圖靈機 TM**：

\[
M = (Q, \Sigma, \Gamma, \delta, q_0, q_{accept}, q_{reject})
\]

\[
\delta: Q \times \Gamma \to Q \times \Gamma \times \{L, R, -\}
\]

可以想成：

```text
FSM + 可讀寫、可左右移動的無限磁帶
```

### 4.2 FSM 範例

| 程式 | 狀態設計 | 接受語言 |
|------|----------|----------|
| `an.py` | `s0` 既是起點也是終點，`s0 --a--> s0` | `a*`，包含空字串 |
| `even0.py` | `s1` = 偶數個 0，`s2` = 奇數個 0 | 二進位字串中 0 的個數為偶數 |
| `anbm.py` | `s1` 讀 a，`s2` 讀 b | `a*b⁺`，至少一個 b |

```bash
cd finiteStateMachine
python finiteStateMachine.py
python an.py
python even0.py
python anbm.py
```

FSM 做不到 `aⁿbⁿ`，因為它不知道先前看過幾個 `a`。

### 4.3 用圖靈機辨識 `aⁿbⁿcⁿ`

`aⁿbⁿcⁿ` 需要「三堆計數同步」，FSM 做不到，PDA 也做不到。

講義的作法是反覆配對、用 `x` 標記已處理的字元：

```text
1. 在最左邊找一個還沒處理的 a，寫成 x
2. 向右找第一個還沒處理的 b，寫成 x
3. 向右找第一個還沒處理的 c，寫成 x
4. 回到最左邊，重複
5. 沒有 a 後，檢查剩下的 b、c 是否也全被標記成 x
```

`TuringMachine.py` 的實際結果：

```text
""       → True
"ab"     → False
"abtt"   → False
"abc"    → True
"aabbc"  → False
"aabbcc" → True
```

```bash
cd turingMachine
python TuringMachine.py
```

> 注意：講義 README 對 `n ≥ 1` 與空字串的說法不一致；以程式轉移表為準，空字串會被接受。

### 4.4 停機問題不可判定

假設存在完美的 `H(P, w)`，能對所有程式與輸入回答「停／不停」。構造：

```text
D(P):
    if H(P, P) == "停":
        while True: pass
    else:
        return
```

現在問 `H(D, D)`：

- 若 `H` 說 `D` 會停，則 `D(D)` 會無限迴圈 → 矛盾。
- 若 `H` 說 `D` 不停，則 `D(D)` 會立刻停 → 矛盾。

所以這樣的全體判定器不存在。

重要語言：

```text
HALT = {⟨P, w⟩ | P 在 w 上會停}
```

它是**半可判定**：模擬看看，停了就回答「是」；但不停時可能永遠等不到答案。

> timeout 不是解：只能說「到目前為止還沒停」，不能證明「永遠不會停」。

### 4.5 Church–Turing 論點

> 直觀上的「有效可計算」，恰好就是 λ 可定義、圖靈機可計算、一般遞迴函數可計算。

三個正式模型彼此等價；但「有效可計算」是直觀概念，所以這是廣泛接受的**論點（thesis）**，不是可證明的數學定理。

---

## 5. Chomsky 的語法：語言能力分成四層

### 5.1 形式文法

\[
G = (N, \Sigma, P, S)
\]

| 符號 | 意義 |
|------|------|
| `N` | Nonterminal，非終端符號 |
| `Σ` | Terminal，終端符號 |
| `P` | 產生規則 |
| `S` | 起始符號 |

推導寫成：

\[
S \Rightarrow \cdots \Rightarrow w
\]

### 5.2 Chomsky 階層

嚴格包含關係：

\[
\text{Type 3} \subsetneq \text{Type 2} \subsetneq \text{Type 1} \subsetneq \text{Type 0}
\]

| 層級 | 文法形式 | 自動機 | 典型語言 |
|------|----------|--------|----------|
| Type 3 正規 | `A → aB`、`A → a`（常加 `A → ε`） | DFA / NFA，等價於正規表達式 | `a*`、偶數個 0 |
| Type 2 上下文無關 | `A → γ` | 下推自動機 PDA | `aⁿbⁿ`、平衡括號、算式 |
| Type 1 上下文相關 | `αAβ → αγβ` | 線性有界自動機 LBA | `aⁿbⁿcⁿ` |
| Type 0 無限制 | `α → β` | 圖靈機 | 所有 recursively enumerable 語言，例如 HALT |

Type 0 不是「所有語言」：語言的數量比可數的文法／程式還多。

### 5.3 由小到大的直觀例子

**Type 3：`a*b*`**

```text
S → aS | bS | ε
```

FSM 只要記「還在 a 區」「已經到 b 區」即可。

**Type 2：`aⁿbⁿ`**

```text
S → aSb | ab
```

每加一個 `a` 就配一個 `b`。PDA 可用堆疊記住 `a` 的數量。

**Type 1：`aⁿbⁿcⁿ`**

```text
aⁿbⁿcⁿ 需要同時比較三段的數量
```

堆疊只能計數一層，無法直接比較三堆，需上下文相關規則或圖靈機。

**Type 0：停機語言**

```text
HALT = {⟨M, w⟩ | M 在 w 上會停}
```

可由圖靈機列舉，但沒有全體判定器。

### 5.4 講義程式的小提醒

| 程式 | 行為 |
|------|------|
| `grammar/grammar.py` | 是隨機**產生器**，不是 parser；以全小寫判斷展開完成 |
| `grammar/anbn.py` | 從 `ab` 開始，所以是 `n ≥ 1` |
| `grammar/anbm.py` | 沒有 `ε` 規則，所以是 `n, m ≥ 1` |
| `finiteStateMachine/anbm.py` | 接受 `a*b⁺`，與文法版不同 |
| `grammar.py` 重複同一右式 | 是加權，不是文法本身的一部分 |

```bash
cd grammar
python anbm.py
python anbn.py
python anbncn.py
python english.py
python english2.py
python english3.py
python exp.py
```

文法與自動機的對應，正是編譯器前端的基礎：**regex/DFA 做 lexer，CFG/PDA 做 parser**。

---

## 6. Cook 的證明：從「能不能算」到「能不能快算」

### 6.1 P、NP 與驗證器

| 類別 | 定義 | 等價說法 |
|------|------|----------|
| P | 確定型圖靈機多項式時間可判定 | 能在多項式時間內找到答案 |
| NP | 非確定型圖靈機多項式時間可判定 | 給一個多項式大小的 certificate，可在多項式時間內驗證 |

注意 NDTM 的標準語意：**只要存在一條接受分支就接受**；不是「任一分支拒絕就整機拒 yak」。

### 6.2 Reduction（歸約）

把問題 A 變成問題 B：

```text
A 的輸入 --多項式轉換--> B 的輸入
       --用 B 的解法--> B 的答案
       --轉回--> A 的答案
```

若 `A ≤p B` 且 `B` 有多項式解法，則 `A` 也有多項式解法。

講義以八皇后、背包、TSP、整數規劃、SAT 展示歸約。

### 6.3 SAT 與 Cook–Levin

**SAT**：給一個布林公式，問是否存在一組變數指派讓公式為真。

例如：

\[
(x_1 \lor \neg x_2) \land (x_2 \lor x_3)
\]

**Cook–Levin 定理**：

> SAT 是 NP-Complete。

也就是：

1. `SAT ∈ NP`：給一組指派，可多項式驗證。
2. 對任意 `L ∈ NP`，`L ≤p SAT`：任何 NP 計算都能多項式編成 SAT。

核心想法是把圖靈機的計算歷史（tableau）編成布林變數：

| 變數 | 意思 |
|------|------|
| `T_{i,j,k}` | 第 `i` 行第 `j` 格是否為符號 `k` |
| `H_{i,k}` | 第 `i` 行讀寫頭是否在位置 `k` |
| `Q_{q,k}` | 第 `i` 行是否處於狀態 `q` |

再寫限制式保證：初始組態正確、每一步轉移合法、最後到達接受狀態。

### 6.4 P = NP？

- 已知 `P ⊆ NP`。
- `P = NP` 至今未證實也未否證。
- Cook–Levin **沒有**證明 `P ≠ NP`。
- NP 不是「Non-Polynomial」；它是「Nondeterministic Polynomial」，且可用多項式驗證。

```bash
cd _book/code/06-庫克的證明/02-SAT
python expEval.py
python globalEval.py
python sat.py

cd ../01-IntegerProgramming
python queen8.py   # 需要 mip 套件
```

---

## 7. 語言與機器對照表

| 模型 | 記憶能力 | 對應語言 | 例子 |
|------|----------|----------|------|
| FSM / DFA | 有限狀態 | 正規語言 | `a*`、偶數個 0 |
| PDA | 一個堆疊 | 上下文無關語言 | `aⁿbⁿ`、平衡括號 |
| LBA | 受限於輸入長度的磁帶 | 上下文相關語言 | `aⁿbⁿcⁿ` |
| TM | 無限讀寫磁帶 | RE 語言 | HALT |

---

## 8. 考試／複習最容易錯的地方

1. **Gödel 完備定理與不完備定理不矛盾**：前者談一階邏輯有效性，後者談含算術的充分理論。
2. **Church–Turing 是論點，不是定理**：λ、TM、一般遞迴函數等價；「有效可計算」仍是直觀概念。
3. **停機問題不可判定，但半可判定**：能確認「會停」；不能一般性地確認「永遠不停」。
4. **timeout 不停機判定器**：只代表目前還沒停。
5. **Type 0 是 RE，不是所有語言**。
6. **`aⁿbⁿ` 不是正規語言**：FSM 做不到，需 PDA。
7. **`aⁿbⁿcⁿ` 不是上下文無關語言**：PDA 做不到。
8. **`grammar.py` 是產生器，不是 parser**。
9. **`anbm` 有兩個版本**：FSM 版是 `a*b⁺`，文法版是 `a⁺b⁺`。
10. **`halt.py`、`isHalt.py`、`provable.py` 是示意程式**：其中的 `H`、`isTheorem` 是 stub，不是真的判定器。
11. **Python lambda 不等於純 λ 演算**：Python eager evaluation 需要 η-delay 或 Z combinator。
12. **Cook–Levin 只證明 SAT NP-Complete**，沒有證明 P ≠ NP。
13. **NP 不是「非多項式時間」**，而是可在多項式時間驗證。

---

## 9. 一分鐘總結

```text
Hilbert 想把所有數學變成可判定符號系統。
Gödel 說：一階邏輯很漂亮，但夠強的算術系統必有不可判定命題。
Church 與 Turing 說：沒問題，我們先精確定義「計算」；結果發現 λ 與機器一樣強，
                    但連「程式會不會停」都無法全體判定。
Chomsky 說：語言也有層級，有限狀態 → 堆疊 → 線性有界 → 圖靈機。
Cook 與 Levin 說：可計算之後還要問快不快；SAT 是所有 NP 問題的共同代表。
```

一句話：**計算理論告訴我們，電腦不是萬能的；但它也精確告訴我們，它在哪裡萬能。**

---

## 10. 原始程式對照

本作業只整理筆記，沒有複製講義原始碼。若要對照實作，可到來源 repo 的以下目錄：

| 路徑 | 內容 |
|------|------|
| `04-理論/01-計算理論/finiteStateMachine/` | DFA、`an.py`、`even0.py`、`anbm.py` |
| `04-理論/01-計算理論/grammar/` | CFG、`anbn.py`、`anbncn.py`、`english.py`、`exp.py` |
| `04-理論/01-計算理論/lambda/` | λ 演算完整版、精簡版、直譯器 |
| `04-理論/01-計算理論/turingMachine/` | `TuringMachine.py`、`aⁿbⁿcⁿ` |
| `04-理論/01-計算理論/interpreter/` | BASIC / Lisp / Python / JS 等直譯器 |
| `04-理論/01-計算理論/_book/` | 六章講義與 `code/` 範例 |

來源：

- <https://github.com/ccc115a/alg/tree/main/04-%E7%90%86%E8%AB%96/01-%E8%A8%88%E7%AE%97%E7%90%86%E8%AB%96>
- <https://github.com/ccc115a/alg/tree/main/04-%E7%90%86%E8%AB%96/01-%E8%A8%88%E7%AE%97%E7%90%86%E8%AB%96/_book>
