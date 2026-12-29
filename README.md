# 司南建模 Skill 库

司南建模 skill 的公开版：在豆包里通过 MCP 连接操控 Blender（SketchUp 走本地 Ruby 桥）完成三维建模。

## 包含

- `code-modeling-toolchain/`：用代码驱动 Blender 或 SketchUp 做精密建模，覆盖硬表面非破坏流程、全四边面布线、拓扑体检、UV 展开与 PBR 贴图烘焙、SketchUp 导入与 Enscape 材质验收、参数表与数值回读。
- `image-to-3d-organic/`：把参考图做成三维异形模型的门禁与验收流程，覆盖骨架拓扑优先、粗模多候选确认、SDF 体素网格化与工程指标验收。

## 使用

把对应的 skill 目录放进你的 skills 目录（例如 `.user_skills/`）即可。每个 skill 的入口是 `SKILL.md`，细则在 `references/`，脚本在 `scripts/`。Blender 控制走 MCP 连接本机正在运行的 Blender。