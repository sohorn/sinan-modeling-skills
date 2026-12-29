# 安装包

本目录是随仓库分发的插件安装包，方便直接安装。版权归各原作者，许可文本一并附在同目录。

## Blender

- `Blender/blender_mcp.py`：MCP for Blender 插件（对应 mcp-for-blender 仓库的 addon.py），豆包连接 Blender 的入口。
  - 安装：Blender → 编辑 → 偏好设置 → 插件 → 从磁盘安装，选这个 .py 文件；启用后在 3D 视图按 N 打开 MCP for Blender 面板启动服务，默认 localhost:9876。
  - 前置：Blender 3.0+。
  - 许可：GPL-3.0-or-later，见 `Blender/LICENSE-mcp-for-blender.txt`。
  - 来源：https://github.com/ahujasid/mcp-for-blender

## SketchUp

- `SketchUp/mhyrr_sketchup-mcp_0.1.17.rbz`：sketchup-mcp 0.1.17 的 SketchUp 端插件。
  - 安装：SketchUp → 扩展程序 → 扩展程序管理器 → 安装扩展程序，选这个 .rbz。
  - 注意：默认端口 9876，与 MCP for Blender 冲突，同一时间只能开一个；已有可用的 SketchUp Ruby 桥时不必装。
  - 许可：MIT，来源见 https://github.com/mhyrr/sketchup-mcp
- `SketchUp/ADAI_su_mcp_0.5.39.rbz`：ADAI SketchUp MCP 0.5.39，未验证候选。
  - 安装：SketchUp → 扩展程序 → 扩展程序管理器 → 安装扩展程序。
  - 注意：不要和 sketchup-mcp 装进同一个 SketchUp 实例。
  - 许可：CPAL-1.0，见 `SketchUp/LICENSE-ADAI.txt` 与 `SketchUp/NOTICE-ADAI.txt`。
  - 来源：https://github.com/laowang-wy/adai-sketchup-skill-mcp

## 不在本目录的 Blender 扩展

Hardflow、ND、EdgeFlow、Bool Tool、LoopTools、BoltFactory、PolyQuilt Retopology Tool、TopoPot、Auto Mirror、F2、Simple Renaming、Extra Mesh Objects、Extra Curve Objects、Archimesh、ClothDrop Reborn 等属于 Blender 官方扩展平台（extensions.blender.org）的扩展，没有离线安装包；在 Blender 偏好设置 → 获取扩展 里按名字搜索安装即可。原环境的已装版本与算子入口见 `code-modeling-toolchain/references/local-blender-addons.md`。