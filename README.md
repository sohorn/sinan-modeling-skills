# Blender / SketchUp 建模 Skill 库

两个用于三维建模的 skill：在豆包里通过 MCP 连接操控 Blender（SketchUp 走 SketchUp 的 Ruby 桥）完成建模。

## 作用

- `code-modeling-toolchain/`：用代码驱动 Blender 或 SketchUp 做精密建模。给出从参数表到验收的硬顺序：环境确认 → 造型结构（硬表面非破坏流程）→ 数值与拓扑验收（100% 四边面、三角面 0）→ UV 展开 → PBR 贴图烘焙 → 跨软件导出导入 → Enscape 实看验收。附 Blender 插件建议清单与算子入口、数值回读示例。
- `image-to-3d-organic/`：把参考图做成三维异形有机体（雕塑、异形摆件、液态金属等）的门禁流程。先做输入体检与拓扑骨架判断，再出 2–3 个粗模候选，确认方向后才进 SDF 体素精修，最后按尺寸误差、网格体检、最细特征等工程指标验收。

## 用法

1. 装插件：Blender 里装 MCP for Blender（安装包在 `安装包/Blender/blender_mcp.py`，在 Blender 偏好设置 → 插件 → 从磁盘安装里选它；也可用 `uvx mcp-for-blender install-addon` 或扩展平台安装）。启用后在 3D 视图按 N，在 MCP for Blender 面板里启动服务，默认 localhost:9876。
2. 在你的 MCP 宿主/客户端里注册 `mcp-for-blender` 的 stdio 命令：`uvx mcp-for-blender --port 9876`，或本地可执行文件的路径加 `--port 9876`。宿主没有原生 MCP 客户端时，用随附的命令行入口：`python code-modeling-toolchain/scripts/blender_mcp.py tools` 看工具列表、`python code-modeling-toolchain/scripts/blender_mcp.py execute_blender_code @args.json` 调工具。
3. 把对应的 skill 目录放进你的 skills 目录（例如 `.user_skills/`）。每个 skill 的入口是 `SKILL.md`，细则在 `references/`，脚本在 `scripts/`。
4. 在对话里点名使用：Blender 侧通过 MCP 的 `execute_blender_code` / `get_scene_info` / `look` 操控；SketchUp 侧走 SketchUp 的 Ruby 桥（自行配置，或选装 `安装包/SketchUp/` 里的插件）。

## 建议安装的插件

Blender 端：

- MCP for Blender（mcp-for-blender）：豆包连接 Blender 的入口，来源 https://github.com/ahujasid/mcp-for-blender 。前置：Blender 3.0+，命令行方式还需要 Python 3.10+ 与 uv。
- 硬表面 / 布尔 / 倒角：Hardflow、ND、EdgeFlow、Bool Tool、LoopTools、BoltFactory
- 拓扑 / 重拓扑 / 辅助：PolyQuilt Retopology Tool、TopoPot、Auto Mirror、F2、Simple Renaming、Extra Mesh Objects、Extra Curve Objects、Archimesh、ClothDrop Reborn
- 材质辅助：Node Wrangler（Blender 自带）

这些 Blender 扩展走 Blender 官方扩展平台（extensions.blender.org）安装，没有离线包：在 Blender 偏好设置 → 获取扩展 里按名字搜索安装。

SketchUp 端：

- SketchUp 2022 + Enscape：材质与画面验收；SU 2022 默认没有 FBX/OBJ 导入器，跨软件走 DAE。
- 可选 sketchup-mcp 0.1.17：安装包在 `安装包/SketchUp/mhyrr_sketchup-mcp_0.1.17.rbz`，在 SketchUp 的扩展程序管理器里选安装扩展程序安装。默认端口也是 9876，与 mcp-for-blender 冲突，同一时间只能开一个。来源 https://github.com/mhyrr/sketchup-mcp
- 可选 ADAI_su_mcp 0.5.39：安装包在 `安装包/SketchUp/ADAI_su_mcp_0.5.39.rbz`，属未验证候选，不要和 sketchup-mcp 装进同一个 SketchUp 实例。来源 https://github.com/laowang-wy/adai-sketchup-skill-mcp

安装包的来源、许可与安装步骤见 `安装包/README.md`。

未装、不要假设可用的付费插件：Hard Ops、BoxCutter、MACHIN3tools、Flip Fluids、Auto-Rig Pro、BlenderGPT。

`image-to-3d-organic` 另需：PowerShell 5.1 内嵌 C# 编译做 SDF 网格化、SketchUp Ruby 导入；AI 图生 3D 服务（Tripo、Meshy 等）只作粗模候选，需联网并经同意；坯子库加密插件（起泡泡、RoundCorner、TrueBend 等）不能脚本调用，只能人工在界面点。

## 弊端

- 需要自己搭 MCP / Ruby 桥：仓库只带 skill 和插件安装包，不带 MCP 客户端脚本；不同宿主注册 MCP 的方式不一样，按你的宿主文档配置。
- 环境说明来自原环境快照：插件清单、端口、Blender 5.3.1 / SketchUp 2022 / Enscape 的说明按 2026-12 实测写成，版本不同可能对不上。
- 只在 Windows 上验证过，macOS / Linux 没试过。
- 流程重、门槛硬：全四边面、三角面 0、UV 和烘焙为必走项，缺项判未完成；不是一键出模型的自动化，照做耗时。
- 图生异形只覆盖有机体路线（SDF 体素网格化），不适用于硬表面、建筑和室内；只有单图时只能定正面比例，背面和厚度靠假设。
- 部分环节要人手动：坯子库加密插件不能脚本调用，必须本人到界面点；AI 图生 3D 服务只作粗模候选，且要联网并经同意。
- 参考仓库需自取：`references/` 里提到的 blender-skills（95 个工作流包）等可选仓库不在本仓库中，按文中链接自行克隆。