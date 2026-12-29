# 司南建模 Skill 库

司南建模 skill 的公开版：在豆包里通过 MCP 连接操控 Blender（SketchUp 走本地 Ruby 桥）完成三维建模。

## 作用

- `code-modeling-toolchain/`：用代码驱动 Blender 或 SketchUp 做精密建模。给出从参数表到验收的硬顺序：环境确认 → 造型结构（硬表面非破坏流程）→ 数值与拓扑验收（100% 四边面、三角面 0）→ UV 展开 → PBR 贴图烘焙 → 跨软件导出导入 → Enscape 实看验收。附本机已装 Blender 插件清单与算子入口、数值回读示例。
- `image-to-3d-organic/`：把参考图做成三维异形有机体（雕塑、异形摆件、液态金属等）的门禁流程。先做输入体检与拓扑骨架判断，再出 2–3 个粗模候选，确认方向后才进 SDF 体素精修，最后按尺寸误差、网格体检、最细特征等工程指标验收。

## 用法

1. 把对应 skill 目录放进你的 skills 目录（例如 `.user_skills/`）。每个 skill 的入口是 `SKILL.md`，细则在 `references/`，脚本在 `scripts/`。
2. 在豆包（或其它支持 skill 的 agent）里点名使用，说明建模任务。
3. Blender 需先打开并启用 MCP for Blender，监听 localhost:9876；`code-modeling-toolchain` 通过 MCP 控制 Blender，SketchUp 走本地 Ruby 桥。

## 建议安装的插件

Blender 端（走 Blender 官方扩展平台 extensions.blender.org，装完保存偏好）：

- MCP for Blender（mcp-for-blender 2.7.0）：豆包连接 Blender 的入口，来源 https://github.com/ahujasid/mcp-for-blender 。用 `uvx mcp-for-blender install-addon` 安装，或在 Blender 里启用 `Interface: MCP for Blender`；3D 视图按 N 在面板里启动服务，默认 localhost:9876。前置：Blender 3.0+、Python 3.10+、uv。
- 硬表面 / 布尔 / 倒角：Hardflow、ND、EdgeFlow、Bool Tool、LoopTools、BoltFactory
- 拓扑 / 重拓扑 / 辅助：PolyQuilt Retopology Tool、TopoPot、Auto Mirror、F2、Simple Renaming、Extra Mesh Objects、Extra Curve Objects、Archimesh、ClothDrop Reborn
- 材质辅助：Node Wrangler（Blender 自带）

SketchUp 端：

- SketchUp 2022 + Enscape：材质与画面验收；SU 2022 没有 FBX/OBJ 导入器，跨软件走 DAE。
- 可选 sketchup-mcp 0.1.17（https://github.com/mhyrr/sketchup-mcp ）：默认端口也是 9876，与 mcp-for-blender 冲突，同一时间只能开一个；已有可用的 SU Ruby 桥时不必装。

未装、不要假设可用的付费插件：Hard Ops、BoxCutter、MACHIN3tools、Flip Fluids、Auto-Rig Pro、BlenderGPT。

`image-to-3d-organic` 另需：PowerShell 5.1 内嵌 C# 编译做 SDF 网格化、SketchUp Ruby 导入；AI 图生 3D 服务（Tripo、Meshy 等）只作粗模候选，需联网并经同意；坯子库加密插件（起泡泡、RoundCorner、TrueBend 等）不能脚本调用，只能人工在界面点。

## 弊端

- 路径写死在本机：多处引用 `E:\司南总控\...`、`E:\工具\建模开源\...` 等绝对路径，换机器要自己改。
- 依赖特定环境：Blender 5.3.1 加 MCP for Blender 插件（9876 端口）、SketchUp 2022 加本地 Ruby 桥；没有这些环境，skill 读了也跑不动。
- 流程重、门槛硬：全四边面、三角面 0、UV 和烘焙为必走项，缺项判未完成；不是一键出模型的自动化，照做耗时。
- 图生异形只覆盖有机体路线（SDF 体素网格化），不适用于硬表面、建筑和室内；只有单图时只能定正面比例，背面和厚度靠假设。
- 部分环节要人手动：坯子库加密插件不能脚本调用，必须本人到界面点；AI 图生 3D 服务只作粗模候选，且要联网并经同意。
- 会过时：插件版本、端口、路径按 2026-12 的本机环境核实，软件升级后可能对不上。
