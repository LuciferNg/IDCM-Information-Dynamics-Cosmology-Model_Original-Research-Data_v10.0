# 07 — MR7 上游修正規格：`p4_cmb_cold_spot/scripts/09` 5-fold 軸

## 狀態: 🟡 規格已備（跨 O，本 O 不修）

> **本檔只寫規格，唔改上游任何檔**（closeout 硬規則 2）。上游修正由 `p4` 承接。

## 一、問題精確定位

**上游檔**：`main_problems/p4_cmb_cold_spot/scripts/09_healpix_simulation.py`
（`open_problems_fresh/cmb_cold_spot` 係 symlink → `../main_problems/p4_cmb_cold_spot`）

```python
# L69-75（現行，錯）
faces = []
for sx in [-1, 1]:
    for sy in [-1, 1]:
        faces.append((0, sx, sy*phi))       # ← 呢 12 點唔係 dodecahedron 面中心
        faces.append((sx, sy*phi, 0))
        faces.append((sx*phi, 0, sy))
faces_n = np.array([norm(v) for v in faces])

# L86（錯軸）
g1 = rot_matrix(faces_n[0], 2*math.pi/5)
g2 = rot_matrix(verts_n[0], 2*math.pi/3)    # ← verts_n 正確，g2 無問題
```

## 二、缺陷判定（三項獨立證據）

| # | 檢驗 | 現行 `(0,±1,±φ)` | 真面中心 |
|:-:|:---|:---|:---|
| 1 | 距最近**真**面中心 | **26.5651°** ❌ | 0° ✅ |
| 2 | 距最近**頂點** | **10.8123°**（太近，唔可能係面心）| 37.377368° ✅ |
| 3 | 繞該軸轉 72° 後保持幾多頂點 | **2/20** ❌（非對稱操作）| **20/20** ✅ |

**根因**：`(0,±1,±φ)` 係 **icosahedron 頂點方向**，但對本 `verts` 約定（8 個 `(±1,±1,±1)` ＋ 12 個 `(0,±1/φ,±φ)`）其對偶方向並非 `(0,±1,±φ)`。真面中心必須由 verts 嘅 5-cycle 平均算出。

**後果鏈**：
```
g1 用錯軸 ⟹ 「A₅ 群」雖有 60 元素但非真 A₅（唔保持頂點集）
        ⟹ orbit 60 點非真 A₅ orbit（δ3 有 4 群：14.15 / 15.11 / 16.39 / 33.41°）
        ⟹ a5_nodes.txt 60 點身份錯（下游 12 個 O 受影響）
```

## 三、修正代碼（可直接套用，替換 L69-75 與 L86）

```python
# ── dodecahedron 真面中心：由 verts 之 5-cycle 平均（勿用 (0,±1,±φ)）──
def _ang(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(np.dot(a, b))))))

EDGE = min(_ang(verts_n[i], verts_n[j])
           for i in range(20) for j in range(i+1, 20))
adj = [[j for j in range(20)
        if j != i and abs(_ang(verts_n[i], verts_n[j]) - EDGE) < 1e-9]
       for i in range(20)]

faces_set = set()
for st in range(20):
    def _dfs(p):
        if len(p) == 5:
            if p[0] in adj[p[-1]]:
                faces_set.add(tuple(sorted(p)))
            return
        for w in adj[p[-1]]:
            if w in p or w < st: continue
            if len(p) >= 2 and w in adj[p[-2]]: continue
            _dfs(p + [w])
    _dfs([st])

faces = sorted(faces_set)                            # 12 個 5-cycle
Fc = [np.mean([verts_n[v] for v in f], axis=0) for f in faces]
faces_n = np.array([norm(v) for v in Fc])            # 真面中心方向（12 個）

g1 = rot_matrix(faces_n[0], 2*math.pi/5)             # 繞真面中心
g2 = rot_matrix(verts_n[0], 2*math.pi/3)             # 不變
```

## 四、驗收判準（三條，缺一即修正未成立）

| # | 判據 | 期望值 |
|:-:|:---|:---|
| 1 | `min_j _ang(verts_n[i], faces_n[j])` 對**所有** i | 單一值 **37.377368140650°** |
| 2 | `g1` 作用後保持頂點數 | **20/20** |
| 3 | 重跑後 `data/a5_nodes.txt` 之 δ3（冷斑到最近頂點）| **單一值 15.108515743685°**（現行有 4 群）|

## 五、影響範圍（已發 handoff 12 個 O）

`O2 · O3 · O4 · O5 · O7 · O26 · O136 · O137 · O143 · O150 · O182 · O223`

各自需評估「用 a5_nodes 之節點位置／軸／最近鄰」之結論。已回覆者：**O2**（核心結論零依賴 a5_nodes ⟹ 不受影響；節點項降標 🟡）。

## 六、本 O 已驗證之正確版本（供上游對照）

本 O `scripts/17_audit_true_axes.py` 已完整實作上述修正並驗證：

```
真 12 面中心（verts 5-cycle 平均）：頂點→最近面心 = 37.3773681406497°（20 頂點單一值）
g1 = 繞真面心 72° ⟹ 保持 20/20 頂點
真 A₅ 群 = 60 元素，orbit δ3 invariant = 15.108515743685°
真 orbit 最近鄰 = 2δ2 = 19.468188878198°（degree 3，90 邊）
```

## 七、邊界

- **本 O 不修上游**（硬規則 2）；本檔只作規格與驗收判準
- 上游檔路徑以 `main_problems/p4_cmb_cold_spot/` 為正本（`open_problems_fresh/cmb_cold_spot` 係 symlink）
- register：`O1/MR7` = **partial**（本 O 規格已完成；上游 P4 待修）