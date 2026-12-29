# ADAI SketchUp Skill + MCP

仓库：https://github.com/laowang-wy/adai-sketchup-skill-mcp  
版本：0.5.39  
许可：CPAL-1.0（归属要求见仓库 `LICENSE`、`NOTICE`）  
来源：https://github.com/laowang-wy/adai-sketchup-skill-mcp

## 仓库里有什么

- 官方 Skill：`skill\professional-sketchup-modeling\SKILL.md`，配套 `agents/`、`references/`、`scripts/`、`templates/`。
- MCP 运行包：`mcp\sketchup-managed-mcp\launch.cjs`（stdio）。
- SketchUp 桥接插件：`mcp\sketchup-managed-mcp\mcp\sketchup-mcp\plugin\su_mcp.rbz`。
- 安装说明：`skill\professional-sketchup-modeling\INSTALL.md`。
- 兼容说明：`mcp\sketchup-managed-mcp\docs\COMPATIBILITY.md`。

## 值得借鉴的控制设计

- 受管 Ruby 事务、操作 ID、回执和未知结果恢复：写入失败时不盲目重放。
- 按范围限定 `entities/context`，局部修改需提供目标；几何回读与来源尺寸目标对账。
- guided 六阶段：完整主形 → 代表构件 → 复制 → 变体 → 表皮细节 → 收尾；每步看图审核。
- 视觉 review 需要 Agent 实际看图，不是自动相似度评分。

这些设计可用于改进自己的 SketchUp Ruby 桥校验层；但不要把 ADAI 的流程描述当成已在本地跑通的证明。

## 兼容与使用边界

- 仓库 README 明确：面向 Windows、Codex/PipClaw；SketchUp 2018/2019 是列出目标，真机验证集中在 2019；2021+ 不作为已验证兼容承诺。
- 在 SketchUp 2022 上只当候选参考，不直接装它的桥替换其他 Ruby 桥，也不宣称已验证可用。
- 它和 `mhyrr/sketchup-mcp` 都是 SketchUp 桥，不能同时装入同一个 SketchUp 实例。
- 如要试用，先复制当前 SKP 并在独立环境测试：保存文档 → 装 `su_mcp.rbz` → 配置 `node ...\launch.cjs` → `sketchup_ping`/模型摘要核对版本；任何一步失败就停，不动原模型。

## 参考读取顺序

1. `skill\professional-sketchup-modeling\SKILL.md`：建模流程与看图纠错。
2. `skill\professional-sketchup-modeling\references\scoped-operations.md`：局部修改和参数单位。
3. `skill\professional-sketchup-modeling\references\managed-ruby-api.md`：受管 Ruby 入口。
4. `skill\professional-sketchup-modeling\scripts\validate_geometry_measurements.py`、`audit_subject_bounds.rb`：看它如何做尺寸回读。
5. `mcp\sketchup-managed-mcp\docs\COMPATIBILITY.md`：确认版本边界。