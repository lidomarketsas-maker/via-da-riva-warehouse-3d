# VIA J. DA RIVA 仓库全区 2D CAD & 第一人称 3D 漫游模型

- **在线第一人称 3D 漫游（GitHub Pages）**：https://lidomarketsas-maker.github.io/via-da-riva-warehouse-3d/
- **交互式 2D CAD 图纸**：https://lidomarketsas-maker.github.io/via-da-riva-warehouse-3d/2d-floorplan.html
- **3D 鸟瞰透视对比（103 组 vs 原 44 组）**：https://lidomarketsas-maker.github.io/via-da-riva-warehouse-3d/3d-overview.html

---

## 核心规划方案（黄白隔墙拆除 · 103 组全局最优）

- **拆除隔墙**：原黄白区之间 `x = 875..905` 黑色砖墙及东窗全部拆除，中央柱子、L 型隔墙与玻璃隔断全部消除，形成全联通 Open Space。
- **有效库区净使用面积**：**192.97 m²**（不含 WC/更衣室 `9.32 m²` 净地；室内加原 TETTOIA 棚屋总净面积 `202.29 m²` / 建筑外包络约 `210.5 m²`）。
- **货架总规模**：**103 组 · 169.70 延米**（较初始 44 组提升 **+141.1%**），2500 mm 五层总层板面积 **`509.1 m²`**（包络容积 **`254.6 m³`**），地面空间占比 **`52.8%`**（`101.82 m²`）。

### 极简三规格采购清单（200 kg 系列，5 层）
| 货架尺寸 (mm) | 数量 |
|---|---:|
| `2000 × 600 × 2500` | **46 组** |
| `1500 × 600 × 2500` | **31 组** |
| `1200 × 600 × 2500` | **26 组** |
| **合计** | **103 组（169.70 m）** |

### 主要文件说明
- `index.html` / `walkthrough.html`：WebGL2 零依赖第一人称 360° 可漫游 3D 仓库（支持 `WASD`、鼠标拖拽/锁定、手机触屏与虚拟按键、碰撞检测、白天/夜景、隐藏屋顶、实时小地图与 7 个区域传送点）。
- `2d-floorplan.html`：交互式 2D 工程平面图与分区分层开关。
- `3d-overview.html`：WebGL 3D 全局鸟瞰与 103 组 vs 44 组对比视图。
- `warehouse_3d_model.glb`：水密 glTF 2.0 3D 模型（含内嵌碰撞盒与漫游传送点）。
- `warehouse_floorplan_pro.svg` / `warehouse_floorplan_pro.png`：2D CAD 高清矢量图纸与成图。
