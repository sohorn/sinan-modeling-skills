# blender-skills 工作流包

本地仓库：`E:\工具\建模开源\blender-skills`  
版本：2.1.0  
许可：MIT  
来源：https://github.com/arjun988/blender-skills

## 用法边界

这是 95 个 Blender 技能和共享参考的工作流包，不是 MCP server。不要复制全部 95 个目录进 `.user_skills`，否则技能列表和上下文会被无关题材撑满。

需要时直接 Read 仓库里的文件：

- 总路由：`E:\工具\建模开源\blender-skills\.claude\skills\blender-director\SKILL.md`
- 通用建模：`.claude\skills\blender-modeler\SKILL.md`
- 道具/软装块体：`.claude\skills\prop-artist\SKILL.md`
- 硬表面件（圆环、外框、扣件）：`.claude\skills\hard-surface\SKILL.md`
- 布料模拟：`.claude\skills\cloth-sim\SKILL.md`
- UV：`.claude\skills\uv-workflow\SKILL.md`
- 材质：`.claude\skills\materials\SKILL.md`
- 贴图：`.claude\skills\texture-workflow\SKILL.md`
- 验收：`.claude\skills\qa-review\SKILL.md`
- 导出：`.claude\skills\export-pipeline\SKILL.md`
- 参考图匹配：`.claude\skills\references\reference-image-match.md`
- 参考分析模板：`.claude\skills\references\reference-analysis-template.md`
- 视觉/结构检查：`.claude\skills\references\visual-match-checklist.md`、`validation-checklist.md`

完整索引见仓库 `SKILLS_GUIDE.md`。

## 本任务常用路线

分段挂饰和厚圆环这类对象，按需组合：

```text
blender-director（只做路由）
→ blender-modeler（主形、分件、闭合与命名）
→ prop-artist（道具级层次，必要时）
→ cloth-sim（真实布料褶皱；不能拿贴图冒充）
→ uv-workflow → materials → texture-workflow（程序材质烘 PNG）
→ qa-review → export-pipeline
```

硬表面件（门、门框、五金、家具）走：

```text
hard-surface（非破坏布尔/倒角/法线）
→ 本机插件 Hardflow / ND / EdgeFlow / Bool Tool / LoopTools + bl_topology_audit.py
→ uv-workflow（分缝、无重叠、查拉伸）
→ materials → texture-workflow（烘 BaseColor/Roughness/Normal/Metallic/Alpha）
→ export-pipeline（DAE 或已确认可用的 importer）
→ SketchUp Ruby 回读 + Enscape 实际画面验收
```

- UV 展开与贴图烘焙是 SU 交付的必走项：程序节点不烘成贴图就进 DAE，SU 里只剩纯色，属于未完成，不得写成“后续可做”。
- 布线是四边面硬门：四边面 100%、三角面 0、N 边面 0，先过 `bl_topology_audit.py` 再进 UV；不允许留三角面等后期修破面。
- 本机插件与算子清单见 `references/local-blender-addons.md`，不要重复安装扩展平台已有插件。

- `references/reference-image-match.md` 的顺序可借鉴：先写参考分析，再定相机、主形、二级结构、材质、灯光，最后截图比对。它明确限制截图比对最多三轮。
- 包里的流程是参考，不覆盖用户参数表、真实现有模型尺寸或现场检查结果。
- 包内文档有时仍写 `get_viewport_screenshot`、`save_mainfile` 等旧工具名；当前 `mcp-for-blender` 用 `look` 和 `execute_blender_code`。调用时以实时 MCP schema 为准，不照抄旧名。
- 包内截图闭环不能证明厚度、曲率、间隙或闭合；这些用 `references/precision-workflow.md` 的数值回读。
- 不要整包安装它自带的 `.mcp.json`；它指向旧包名/默认 9876，避免与已用的 `mcp-for-blender` 重复注册。