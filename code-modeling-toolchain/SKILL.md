---
name: code-modeling-toolchain
description: 用代码驱动 Blender 或 SketchUp 做精密建模时使用；覆盖 Blender 插件建议清单与硬表面非破坏流程、全四边面布线（三角面 0）、拓扑体检、UV 展开与 PBR 贴图烘焙、SketchUp 导入与 Enscape 材质验收、参数表与数值回读、停止条件。交付到 SU 的活，UV/烘焙/重导/Enscape 验收是必走项。
---

# 代码建模工具链

控制入口：Blender 走 MCP for Blender（localhost:9876，必须控制当前打开的 Blender；在支持 MCP 的宿主/客户端里注册 stdio 命令 `mcp-for-blender --port 9876` 即可，见 `references/mcp-for-blender.md`；宿主没有原生 MCP 客户端时用随附的命令行入口 `scripts/blender_mcp.py`，先跑 `python scripts/blender_mcp.py tools` 确认连通）；SketchUp 走 SketchUp 侧 Ruby 桥，自行配置，或选装仓库根目录 `安装包/SketchUp/` 里的插件。核心原则：可见、可量、可回滚；没过的门不能写成“以后做”。

参考仓库（可选，自行克隆）：mcp-for-blender（https://github.com/ahujasid/mcp-for-blender ，执行层）、blender-skills（https://github.com/arjun988/blender-skills ，95 个工作流包，按需读）、sketchup-mcp（https://github.com/mhyrr/sketchup-mcp ，候选）、adai-sketchup-skill-mcp（https://github.com/laowang-wy/adai-sketchup-skill-mcp ，受管事务参考）。

## 建议安装的 Blender 插件（原环境 2026-12-29 在 Blender 5.3.1 核实）

原环境启用 29 项：19 个 `bl_ext.blender_org` 扩展，加 MCP for Blender、Node Wrangler 等内置。**先在 Blender 里查一下是否已装，已装的不要重复装；这份清单是建议与算子入口参考，不要求同版本。**

- 硬表面/布尔/倒角：Hardflow 1.24.1、ND 2.2.1、EdgeFlow 1.1.2、Bool Tool 2.1.0、LoopTools 4.7.7、BoltFactory 0.7.1
- 拓扑/重拓扑：PolyQuilt Retopology Tool 1.46.8、TopoPot 1.3.1、Auto Mirror 2.5.4、F2 1.8.5、Simple Renaming 2.1.9
- 其他：Archimesh、Extra Mesh Objects、Extra Curve Objects、ClothDrop Reborn 2.0.4、Keymesh 2.3.2、MMD Tools（仅 MMD 用）、Node Wrangler、Screencast Keys、Quick Sidebar Switcher
- 控制：MCP for Blender（localhost:9876）

完整清单、算子入口、未装付费项见 `references/local-blender-addons.md`。算子名以实时 `dir(bpy.ops.*)`/`getattr` 校验为准，不凭记忆猜。

## 默认工作流（硬顺序）

1. **环境与真值**：先确认 Blender 进程与 9876 端口；断连就停并报告“MCP 未连通”，不退回 `--background` 后台脚本。先写参数表与来源；参考图只取比例、轮廓和结构关系，量不到的标 `TBD`，不估算当真是。
2. **造型与结构**：Blender MCP 实时控制。硬表面走非破坏路线：干净块体底模 → 修改器布尔（Bool Tool / `nd.bool_*` / `object.hardflow_boolean`）→ Bevel 修改器（Angle 30–40°、Segments 2、Clamp Overlap、Harden Normals）→ Weighted Normal（或 `nd.wn`）→ 导出前按 `Mirror → Boolean → Bevel → Weighted Normal` 顺序 apply。Bevel 段数用 2：实测立方体类块体用 Segments 3 时，每个三边交汇角会生成三角面（每个方块 8 个），过不了四边面硬门；确需 3 段必须先修角部再验收。禁止用 `bmesh.ops` 的布尔/倒角把结果烘死进顶点；禁止把 `generate_3d` 的 AI 网格当硬表面成品。
3. **数值与拓扑验收**：回读包围盒、分段尺寸、净空/落地、体积、非流形、法线。硬表面件先跑拓扑体检（只读；可用 bmesh 自查，逐项按以下门槛核），门槛：非流形边 0、边界边 0、孤立点 0、退化面 0、非平面多边面 0、scale=1、**全四边面布线：四边面 100%、三角面 0、N 边面 0**。发现三角面先用 `tris_convert_to_quads`、LoopTools/EdgeFlow 加环切线或局部重布转成四边面，残余要手工切开重布；不设比例容忍，不用三角面或“>95%”交差。不过门先修复，不进入材质。圆柱端盖、球面、倒角收口也用四边面环线封口，不留三角扇或 N 边面。
4. **UV 展开（必走）**：要导出的 mesh 必须有 UV 层；按材质/构件分缝，无重叠，texel density 与尺寸匹配，检查拉伸和接缝（参考包内 `uv-workflow/SKILL.md`）。多个物体共用一套 0–1 贴图时要给它们分块摆 UV（如按 2×2 分格），不要叠在一起烘。没有 UV 不得进入导出。
5. **贴图烘焙与材质（必走）**：Blender 里的噪波/渐变/凹凸等程序材质，导出前必须烘成图像：BaseColor、Roughness、Normal、Metallic（按需）、Alpha/Opacity（玻璃、半透、磨砂）。默认 2048 PNG，文件名与材质一一对应；最终材质节点只保留 Image Texture → Principled BSDF 的导出兼容结构；贴图打包进 `.blend`。同时写一份材质清单（JSON 或表格：材质名、贴图文件、金属度、UV 说明），供 SU 导入后重映射。禁止把纯程序材质或纯色材质留到 SU 里靠事后补图。
6. **跨软件导出与导入**：先确认目标 SketchUp 装了什么导入器：SU 2022 默认只有 DAE（以及 DWG/DXF/IFC/KMZ/STL/3DS），没有 FBX/OBJ 导入器。**如果要用 FBX/OBJ 路线，请先给对方的 SketchUp 安装 FBX 和 OBJ 导入器并确认 File → Import 能选到这两个格式。为什么要提醒：** SU 2022 默认缺这两个导入器，FBX/OBJ 根本导不进去；而 DAE 导入会丢材质名（显示 `<auto>`）并把颜色按线性值处理，FBX 通常能保留材质名，可以省掉改名和重链贴图。没有 FBX/OBJ 导入器就走 DAE：导出勾选复制纹理、相对路径，导入后按材质清单把 `<auto>` 材质改名、按 sRGB 核对颜色、重链贴图，贴图必须随 UV 一起带入。Blender 5.0 起内置 Collada 导出被移除，导 DAE 要先装官方扩展 Collada Support。不把“导入成功”写成“尺寸/材质正确”，分别回读包围盒、面数与材质。
7. **SU/Enscape 验收（必走）**：SU 2022 是原环境实测基线，不是版本要求，其他 SU 版本未实测、先确认导入器与 Enscape 联动。导入后在 SU 查包围盒、原点、比例和组件命名；在 Enscape 材质编辑器里设金属度、粗糙度、透明/磨砂，按 **Enscape 实际画面**验收，不拿 SU 视口缩略图定稿；保存后重开确认。G3/G4/G5 未过不称成品。

## 硬门（不可降级）

- 必走项固定为：参数表 → 几何 → 全四边面布线 → 数值回读 → UV → 烘焙 → 跨软件回读 → Enscape 实看 → 重开验证。
- 布线硬门：导出网格必须是 100% 四边面，三角面=0、N 边面=0；不得用“主体四边面占比”替代，也不得把三角化当收尾。确实无法转四边面的局部先停下来说明原因并取得用户同意，不擅自保留三角面。
- 不得把未做项写进“待确认/后续可做”后照常交付；缺项就判未完成，并在交付说明单列缺哪项。
- 同一道门/局部最多三版；关键指标无改善或任一通过项回退，立即回滚上一版并报告卡点。
- 截图只作轮廓与位置辅助，厚度、曲率、间隙、UV 拉伸和材质效果用数值查询或 Enscape 实际画面核对。
- `mcp-for-blender` 与 `sketchup-mcp` 默认都监听 9876，同一时间只能一方占用；`sketchup-mcp` 与 ADAI 桥不要同时装进同一个 SU 实例。当前截图工具是 `look`，不是旧文档里的 `get_viewport_screenshot`；`execute_blender_code` 动模型前先存副本。

## 参考文件

- `references/precision-workflow.md`：参数表、G1–G5 退出门、UV/烘焙硬门与 bpy 回读示例
- `references/local-blender-addons.md`：Blender 插件建议清单、算子入口与使用边界
- `references/mcp-for-blender.md`：MCP 连接、工具面与截图限制
- `references/blender-skills.md`：95 个外部工作流包的按需路由；含硬表面与 UV/材质/导出路线
- `references/sketchup-mcp.md`：SU 版本与导入器（含 FBX/OBJ 导入器提醒）、现有 Ruby 桥与 DAE 注意事项
- `references/adai-sketchup.md`：ADAI 的受管事务参考与兼容边界