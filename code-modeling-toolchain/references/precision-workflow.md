# 精密建模工作流

这套流程只解决“可见、可控、可回滚”，不自动保证精度，也不保证多轮迭代收敛。精度来自参数表有真值、回读拿实测值和目标值对账。

## 真值顺序

1. 用户明确给出的尺寸。
2. 现有 SketchUp 模型里可实测的壁龛/墙体尺寸。
3. 用户手模或白模上可量取的尺寸。
4. 参考图只能给比例、轮廓和结构关系；分辨率不足的细节标 `TBD`。

不要从 110×270 这类小图反推毫米级绝对尺寸。

## 参数表模板

```markdown
| ID | 部件 | 目标值 | 公差 | 来源 | 状态 |
|---|---|---|---|---|---|
| P01 | 挂饰总高 | 待填 mm | ±1 mm | 用户/白模 | TBD |
| P02 | 单段宽度 | 待填 mm | ±1 mm | 用户/白模 | TBD |
| P03 | 单段厚度 | 待填 mm | ±1 mm | 用户/白模 | TBD |
| P04 | 挂饰背面到龛背净空 | 待填 mm | ±1 mm | SU 实测 | TBD |
```

每个尺寸写来源。参数表未确认前，不进入建模；TBD 不能在回读时偷偷当成 0 或估算值。

## 数值退出门

- G1 结构与参数：部件清单、数量、可见/推断关系、单位、原点、轴向已锁定。
- G2 主形尺寸：包围盒、总高总宽、各段高宽厚、圆环内外径、总深与径向尺寸等于参数表；闭合实体无非流形边；段间无穿插；与龛体有正净空。
- G3 细节、拓扑与 UV：倒角宽度、子件分组、闭合/非流形、UV 拉伸和接缝通过检查；硬表面件过拓扑体检（非流形 0、边界 0、孤立点 0、退化面 0、非平面多边面 0、scale=1、**四边面 100% / 三角面 0 / N 边面 0**）；每个待导出 mesh 有 UV 层且无重叠；不用贴图或材质伪装几何。
- G4 材质、烘焙与观感：程序材质必须在导出前烘成图像（BaseColor、Roughness、Normal、Metallic 按需、Alpha/Opacity），同时产出材质清单（材质名、贴图文件、金属度、UV 说明）；材质参数、凹凸/粗糙度、透明/磨砂单独验收；失败时回到材质或几何来源定位，不靠加亮或加贴图掩盖尺寸问题。
- G5 SketchUp/Enscape 交付：SU 2022 只是原环境实测基线，不是版本要求；其他版本先确认导入器与 Enscape 联动。导出/导入后的包围盒、原点、比例、净空、材质贴图存在与透明度由 SU 实测确认；导入后按材质清单把 `<auto>` 材质改名、重链贴图、按 sRGB 核对颜色；在 Enscape 材质编辑器里设参数并按 Enscape 实际画面验收；保存后能重开。缺 UV、缺烘焙贴图或只在 SU 里补纯色都不算通过。

`look` 截图只能作为 G1/G2 的轮廓和位置辅助证据。曲率、绝对厚度、间隙、UV 拉伸和干涉用数值查询；没有查询结果就写未验证。

## 全四边面布线硬门（不可跳过）

- 导出网格所有面必须是四边形：四边面 100%，三角面 0，N 边面 0。布线阶段就按四边环线布，不靠最后三角化或“大部分四边面”收尾；三角面会在细分/倒角/布尔后带出破面、夹点和不平整高光。
- 转面顺序：选三角面 → `bpy.ops.mesh.tris_convert_to_quads()` → 用 LoopTools / EdgeFlow 整理环线 → 残余局部手工加环切线或 Grid Fill / 局部重布；圆柱端盖、球面、倒角收口同样用四边面环线封口，不留三角扇和 N 边面。
- 验收以拓扑体检输出为准：`tri_n=0`、`ngon_n=0`、`quad=100.0`。出三角面或 N 边面判 FAIL，先修复再进 UV；无法转四边面的局部先停下来说明，取得用户同意前不得交付。
- Bevel 段数实测：立方体类块体用 Bevel 修改器 Segments 3 时，每个三边交汇角会生成三角面（每个方块 8 个三角面）；硬门下用 Segments 2 即可全四边面，确需 3 段要先修角部再体检。

## 导出到 SketchUp 前的 UV/烘焙硬门（不可跳过）

1. **UV**：每个导出网格都要有 UV 层；同材质面可合并，按构件/材质分缝；无重叠（多物体共用一套 0–1 贴图时按 2×2 等分块摆 UV，不要叠在一起烘），纹理方向正确（例如木纹竖梃竖纹、横档横纹），随机检查拉伸。UV 没过不进入材质。
2. **烘焙**：把 Blender 程序节点（噪波、渐变、凹凸、粗糙度变化、玻璃磨砂）烘成 2K PNG；常规清单是 BaseColor、Roughness、Normal，金属加 Metallic，玻璃/半透加 Alpha/Opacity。贴图命名与材质对应，打包进 `.blend`，最终材质改为 Image Texture → Principled BSDF。同时写一份材质清单（JSON 或表格：材质名、贴图文件、金属度、UV 说明），供 SU 导入后重映射。
3. **跨软件**：先确认目标 SketchUp 实际能选到的导入格式：SU 2022 默认仅 DAE 可用（Importers 目录里没有 FBX/OBJ 导入器）。**有必要用 FBX/OBJ 时，请先给对方的 SketchUp 安装 FBX 和 OBJ 导入器并确认可导入；为什么要提醒：** SU 2022 默认没有这两个导入器，FBX/OBJ 导不进去；而 DAE 会丢材质名（显示 `<auto>`）并把颜色按线性值处理，FBX 通常能保留材质名，能少一轮改名与重链贴图。走 DAE 时：Blender 5.x 先装官方扩展 Collada Support，导出勾选复制纹理、相对路径，检查 DAE `<library_images>` 指向贴图；导入后按材质清单改名、重链贴图、核对透明度与 sRGB 色。
4. **验收**：SU 里回读包围盒、原点、比例、面数与材质清单；进 Enscape 材质编辑器重设金属度/粗糙度/透明磨砂，按 Enscape 实际画面看图验收；保存再重开确认。未完成这四步就写“未完成”，不能塞进“待确认/后续可做”。

## 停止条件与回滚

- 一次只改一个局部 patch，并在改动前保存副本。
- 同一道门最多做三版；每版记录目标、改动、实测值和结论。
- 若关键指标没改善，或任一已通过指标回退，立即回到上一版。
- 三版后仍不过门，停止继续磨，报告卡在哪一项、需要用户补哪个尺寸或人工决定。
- 不要把“多截几张图”当收敛；截图读不出的问题直接改用几何查询。

## bpy 回读示例

通过 `mcp-for-blender` 的 `execute_blender_code` 执行。只做尺寸和拓扑检查，不修改模型。

```python
import bpy, bmesh, json
from mathutils import Vector

def audit_object(name):
    obj = bpy.data.objects[name]
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mn = [min(v[i] for v in corners) for i in range(3)]
    mx = [max(v[i] for v in corners) for i in range(3)]

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    non_manifold = sum(1 for e in bm.edges if not e.is_manifold)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    faces = len(bm.faces)
    volume_m3 = bm.calc_volume(signed=False)
    bm.free()

    return {
        "name": name,
        "bbox_min_m": [round(x, 6) for x in mn],
        "bbox_max_m": [round(x, 6) for x in mx],
        "size_mm": [round((mx[i] - mn[i]) * 1000, 2) for i in range(3)],
        "faces": faces,
        "non_manifold_edges": non_manifold,
        "boundary_edges": boundary,
        "volume_mm3": round(volume_m3 * 1e9, 3),
    }

print(json.dumps([audit_object(o.name) for o in bpy.data.objects if o.type == 'MESH'], ensure_ascii=False, indent=2))
```

间隙/落地检测不要依赖视觉判断：对目标网格和参照面建立 BVH，查询顶点到参照面的最近距离或做射线投射，输出最小/最大间隙和穿透数量。`get_scene_info(fields=["placement", "health", "settings"])` 可先拿到包围盒、地面关系和拓扑摘要，但它不替代自定义干涉检查。

## 跨软件校验

- Blender 以米为内部单位时，把参数表毫米值只换算一次（`mm * 0.001`）；导出前应用对象变换。
- SU 2022 默认没有 FBX/OBJ 导入器，走 DAE；若换机器用 FBX/OBJ，先确认对方有对应 importer。DAE 进 SketchUp 后先量包围盒、面数、材质清单与贴图，和参数表按毫米对账；误差超公差或材质缺失就回导出设置修正。
- 最终与壁龛的净空、定位、材质贴图和透明度以 SketchUp Ruby 在真实模型中实测为准，显示观感以 Enscape 实际画面为准。
- 不把“导出成功”写成“导入后尺寸正确”；两步分别记录。