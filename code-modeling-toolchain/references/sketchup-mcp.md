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

## SU 2022 导入限制（原环境 2026-12-29 实测）

- `SketchUp 2022` 的 `Importers` 目录默认没有 FBX/OBJ 导入器，只有 DAE、DWG、DXF、IFC、KMZ、STL、3DS；装没装别的导入器以本机为准。跨软件默认走 DAE。
- DAE 导入会忽略材质名（显示 `<auto>`）并把颜色按线性值处理，程序节点/噪波不会带入；必须在 Blender 先做 UV 与 PBR 贴图烘焙，再导出带贴图的 DAE。
- 导入后按材质清单核对颜色、贴图、透明度并改名；必要时按编码色识别材质，再在 SU 里还原 sRGB 色并重新链接贴图。透明玻璃要单独重设 alpha，并在 Enscape 材质编辑器里复核。
- 不把 DAE 导入成功等同于材质正确；细节见 `references/precision-workflow.md` 的 G3–G5 与烘焙硬门。

## 使用注意

- 执行 `eval_ruby` 前先保存当前文档副本，写入范围只限目标组/目标实体，避免整场景改动。
- 执行后用 Ruby 实测包围盒、厚度、净空、分组与材质贴图状态，不把工具返回 success 当作正确。
- 适合作为只读查询、导出和受控测试的 MCP 入口；复杂建模仍按 `references/precision-workflow.md` 的参数表与数值退出门走。