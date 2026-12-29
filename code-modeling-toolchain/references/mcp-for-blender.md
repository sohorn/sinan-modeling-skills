# mcp-for-blender

仓库：https://github.com/ahujasid/mcp-for-blender  
版本：2.7.0  
许可：GPL-3.0-or-later（2.4.0 起；旧版有 MIT）  
来源：https://github.com/ahujasid/mcp-for-blender

## 安装与启动

前置条件：Blender 3.0+、Python 3.10+、uv。`uv`/`blender` 不在默认 PATH 时，先跑 `scripts/check_env.ps1`，不要假定已安装。

命令入口来自仓库 README：

```powershell
uvx mcp-for-blender setup
uvx mcp-for-blender install-addon
uvx mcp-for-blender --port 9876
```

- `setup` 会尝试配置本机已安装的 MCP 客户端；当前宿主不在支持列表时，先确认它的 MCP 注册方式，不假装已连接。
- Blender 里在 `Edit → Preferences → Add-ons` 启用 `Interface: MCP for Blender`，在 3D 视图按 `N` 打开 `MCP for Blender` 面板启动/检查服务器。
- 默认 `localhost:9876`；可用 `BLENDER_HOST`、`BLENDER_PORT` 或 `--port` 改。改端口时 Blender 插件面板的端口也必须一致。
- 默认允许执行任意 Python。动模型前保存副本；需要限制文件、网络和子进程访问时设置 `BLENDER_MCP_SAFE_MODE=1`。

## 当前工具面

以实时 MCP tool schema 为准。仓库当前提供 14 个工具：

`execute_blender_code`、`look`、`get_scene_info`、`generate_3d`、`rig_model`、`generate_gaussian_world`、`generate_image`、`generate_video`、`render_cloud`、`search_assets`、`import_asset`、`get_addon_status`、`disable_telemetry`、`record_trajectory_feedback`。

建模校验主要用前三个：

- `execute_blender_code(code=...)`：在运行中的 Blender 执行 bpy；参数化生成、尺寸回读、BVH/射线间隙检查都走这里。
- `get_scene_info(query=..., root=..., fields=[...], limit=...)`：文本读取场景。常用字段：`placement`（location/size/ground/rotation/scale/parent）、`health`（topology/weights）、`settings`（单位、相机、引擎等）；先看摘要再决定是否执行自定义查询。
- `look(mode=..., target=..., views=..., shading=..., max_size=...)`：产出一张图。`mode` 可选 `viewport`、`camera`、`angles`、`frames`；`shading` 可选 `rendered`、`material`、`solid`、`wireframe`、`xray`。多角度核对可用 `mode="angles", views=["front","right","top","three_quarter"]`。

不要调用仓库里不存在的工具名：没有 `verify_object_grounded`，没有 `ortho-diag screenshot`。需要落地/间隙/曲率检测时，用 `execute_blender_code` 自己写 bmesh、BVH 或 raycast 查询；正交诊断图自己创建正交相机并渲染或导出。

## 调用入口

- 在支持 MCP 的宿主/客户端里注册 stdio 命令：`uvx mcp-for-blender --port 9876`；或直接指向本地安装的 `mcp-for-blender` 可执行文件加 `--port 9876`。
- 没有原生 MCP 客户端的宿主：用随附的 `scripts/blender_mcp.py`（Python 3 标准库，无额外依赖）。先 `python scripts/blender_mcp.py tools` 看工具列表，再 `python scripts/blender_mcp.py execute_blender_code @args.json` 调工具（`code` 放 args.json 的 `code` 字段，中文用 UTF-8）。可执行文件用环境变量 `MCP_FOR_BLENDER_EXE` 指定；不设时从 PATH 找 `mcp-for-blender` 或经 `uvx mcp-for-blender` 启动；端口用 `BLENDER_PORT`（默认 9876）。
- 连接前先确认 Blender 在运行且 127.0.0.1:9876 在监听；未连通就明确报告“MCP 未连通”，不改用 `--background` 后台脚本绕开。
- 原环境是 Blender 5.3.1，已启用 29 项插件（见 `references/local-blender-addons.md`）；装过 MCP 插件后不要重复装。
- `execute_blender_code` 动模型前先存副本；`look` 截图只作轮廓/遮挡辅助，不替代数值回读。

## 与精度流程的接口

1. 先 `get_scene_info(fields=["placement", "health", "settings"])` 记录变更前状态。
2. 用参数表生成几何；每轮一个 patch。
3. 执行 `references/precision-workflow.md` 中的 bpy 回读，拿尺寸、面数、非流形和体积。
4. 用 `look` 做轮廓和遮挡粗查，不用它代替数值验收。
5. 未连接或工具未暴露时，明确报告“MCP 未连通”，不要用自然语言模拟调用结果。