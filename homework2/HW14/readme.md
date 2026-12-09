# HW14 - Lambda Calculus in Lean 4

本專案使用 **Lean 4** 實作並形式化驗證 **無型別 Lambda Calculus（Untyped Lambda Calculus）**，採用 **de Bruijn indices** 表示變數以避免變數捕獲（variable capture）與 $\alpha$-等價的複雜度，並包含正規序（Normal-Order）求值器、求值器正確性證明（Soundness）、SKI 組合子與 Church 編碼（Booleans 與 Numerals）的形式化定理證明。

## 專案結構

```text
HW14/
├── lean-toolchain               # Lean 4 版本設定 (v4.14.0)
├── lakefile.toml                # Lake 專案設定檔
├── LambdaCalculus.lean          # 函式庫根模組
├── LambdaCalculus/
│   ├── Syntax.lean              # Term 語法定義 (de Bruijn indices)、shift、capture-avoiding substitution
│   ├── Semantics.lean           # 單步/多步 β-歸約 (Step / MultiStep)、Normal-Order 求值器與 Soundness 證明
│   └── Church.lean              # SKI 組合子、Ω、Church Booleans / Numerals 與形式化證明定理
├── Main.lean                    # 可執行範例程式 (展示歸約結果與步驟追蹤)
└── readme.md                    # 專案說明文件
```

## 核心內容

### 1. 語法與替換 (`LambdaCalculus/Syntax.lean`)
- **`Term`**：使用 de Bruijn indices 定義 `var Nat`、`lam Term`、`app Term Term`。
- **`shiftUp` / `shiftDown`**：在替換過程中維持自由變數索引的正確性。
- **`subst` / `betaSubst`**：避免變數捕獲的替換（Capture-Avoiding Substitution）。

### 2. 操作語意與正確性證明 (`LambdaCalculus/Semantics.lean`)
- **`Step`**：完整單步 $\beta$-歸約關係（包含 `beta`、`appL`、`appR`、`lam`）。
- **`MultiStep`**：`Step` 的自反遞移閉包（Reflexive-Transitive Closure），並證明了 `single` 與 `trans` 定理。
- **`step?` / `eval` / `evalTrace`**：可執行的正規序（Leftmost-Outermost）求值器。
- **`step?_sound` 與 `eval_sound`**：形式化證明求值器每一步與多步求值結果皆符合 `Step` / `MultiStep` 語意關係。

### 3. 組合子與 Church 編碼 (`LambdaCalculus/Church.lean`)
- **經典組合子**：`combI` ($\lambda x. x$)、`combK` ($\lambda x.\lambda y. x$)、`combS` ($\lambda x.\lambda y.\lambda z. x z (y z)$)、以及不終止項 `omega` ($\Omega = (\lambda x. x x)(\lambda x. x x)$)。
- **Church Booleans**：`cTrue`、`cFalse`、`cIf`、`cNot`、`cAnd`、`cOr`。
- **Church Numerals**：`cNat`、`cSucc`、`cAdd`、`cMul` 與解碼函式 `decodeNat`。
- **已通過 Lean 4 驗證的定理**：
  - `omega_step`：`Step omega omega`
  - `cNot_true` / `cNot_false`
  - `cAnd_true_false` / `cAnd_true_true`
  - `cOr_false_true`
  - `cSucc_two`：$\text{succ } 2 \to^* 3$
  - `cAdd_one_two`：$1 + 2 \to^* 3$
  - `cMul_two_three`：$2 \times 3 \to^* 6$

## 環境需求與執行方式

1. 安裝 Lean 4 版本管理工具 [elan](https://github.com/leanprover/elan)。
2. 進入 `HW14` 資料夾並建置專案（同時會由 Lean 4 編譯器驗證所有形式化證明）：

```bash
cd homework2/HW14
lake build
```

3. 執行範例程式查看 Lambda Calculus 歸約結果：

```bash
lake exe lambda_calc
```

### 預期輸出範例

```text
=== Untyped Lambda Calculus in Lean 4 ===

[not true]
  Term:   ((λ. (λ. (λ. ((#2 #0) #1)))) (λ. (λ. #1)))
  Result: (λ. (λ. #0))
  As Bool: false

[and true false]
  Term:   (((λ. (λ. ((#1 #0) #1))) (λ. (λ. #1))) (λ. (λ. #0)))
  Result: (λ. (λ. #0))
  As Bool: false

[1 + 2]
  ...
  As Nat: 3

[2 * 3]
  ...
  As Nat: 6
```
