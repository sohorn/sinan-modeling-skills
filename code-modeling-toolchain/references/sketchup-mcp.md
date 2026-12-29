# sketchup-mcp

仓库：https://github.com/mhyrr/sketchup-mcp  
版本：0.1.17  
许可：MIT  
来源：https://github.com/mhyrr/sketchup-mcp

## 安装与连接

- Python 端：需要 Python 3.10+，README 给出的命令是 `uvx sketchup-mcp`。
- SketchUp 端：把仓库根目录 `su_mcp.rb` 与 `su_mcp\` 文件夹放到 SketchUp 插件加载目录，或按 README 打包成 `.rbz` 后从扩展管理器安装；重启 SketchUp。
- 在 `Extensions → SketchupMCP → Start Server` 启动；Python MCP server 也要同时运行。
- 默认端口写死在两端：`src\sketchup_mcp\server.py` 是 `localhost:9876`，`su_mcp\su_mcp\main.rb` 是 `@port = 9876`。要改端口必须两边一起改。

## 端口与桥冲突

- 与 `mcp-for-blender` 默认端口 9876 冲突，同一时间只能监听一个；需要并用时先改其中一方的端口并核对两端一致。
- 不要和 ADAI 的 SketchUp Ruby 桥同时装进同一个 SketchUp 实例。
- 已有工作正常的 SketchUp Ruby 桥时，继续用它即可；sketchup-mcp 定位为可选的 MCP 标准接口实验，不为了“用 MCP”替换现有桥。

## 实际工具面

当前 `server.py` 中能看到的函数/工具入口：

- 基础：`create_component`、`delete_component`、`transform_component`、`get_selection`、`set_material`、`export_scene`
- 木工预设：`create_mortise_tenon`、`create_dovetail`、`create_finger_joint`
- 通用执行：`eval_ruby`

README 还提到 `get_scene_info`，但当前 `server.py` 的可见函数列表里没有看到对应实现；调用前以实时 MCP 工具列表为准，不凭 README 假调用。

对本任务的分段挂饰、厚圆环、真实凹龛这类几何，基础工具不够用，最终仍要通过 `eval_ruby` 写完整的 SketchUp Ruby API。它的价值在标准 MCP 接口和 Ruby 执行通道，不在高层几何工具。

## SketchUp 版本与导入器（原环境 2026-12-29 实测）

- 原环境用 `SketchUp 2022` + Enscape；SU 2022 是实测基线，不是版本要求。DAE 是 SketchUp 桌面版长期自带的 Collada 导入格式，一般跨版本可用（其他版本未实测）；如果目标版本有可用的 FBX/OBJ 导入器，可改走 FBX/OBJ 路线，导入前以目标版本实际能选到的格式为准。
- **提醒：要用 FBX/OBJ 路线，先给对方的 SketchUp 安装 FBX 和 OBJ 导入器，并确认 File → Import 能选到这两个格式。为什么要提醒：** SU 2022 的 `Importers` 目录默认没有 FBX/OBJ 导入器，只有 DAE、DWG、DXF、IFC、KMZ、STL、3DS，没装导入器时 FBX/OBJ 根本导不进去；而自带的 DAE 导入会丢材质名（显示 `<auto>`）并把颜色按线性值处理。FBX 通常能保留材质名，能省去改名与重链贴图的麻烦，所以推荐先装导入器走 FBX；装不上或不想装，就用下面的 DAE 流程兜底。
- **DAE 材质丢失怎么提前规避：** DAE 丢材质名、颜色线性化、程序节点/噪波不入 DAE，这些在导出端躲不掉，只能在 Blender 侧提前压小：先做 UV 展开（多物体共用贴图要分块不重叠），把程序材质烘成 2048 的 BaseColor / Roughness / Normal 贴图，最终节点只留 Image Texture → Principled BSDF；贴图命名与材质一一对应；导出时勾选复制纹理、用相对路径，并检查 DAE 的 `<library_images>` 确实指向贴图文件；同时导出/手写一份材质清单（材质名、贴图文件、金属度、UV 说明）。导入 SU 后按清单和贴图文件名把 `<auto>` 材质改名、重链贴图、按 sRGB 还原颜色。
- **Blender 5.x 的 DAE 导出：** Blender 5.0 起内置 Collada 导入导出被移除，需安装官方扩展 Collada Support（extensions.blender.org → Add-ons 搜 `collada-support`），启用后用 `bpy.ops.export_scene.collada` 导出；Blender 4.x 及以前用内置 `bpy.ops.wm.collada_export`。
- 透明玻璃要单独重设 alpha，并在 Enscape 材质编辑器里复核。
- 不把 DAE 导入成功等同于材质正确；细节见 `references/precision-workflow.md` 的 G3–G5 与烘焙硬门。

## 使用注意

- 执行 `eval_ruby` 前先保存当前文档副本，写入范围只限目标组/目标实体，避免整场景改动。
- 执行后用 Ruby 实测包围盒、厚度、净空、分组与材质贴图状态，不把工具返回 success 当作正确。
- 适合作为只读查询、导出和受控测试的 MCP 入口；复杂建模仍按 `references/precision-workflow.md` 的参数表与数值退出门走。