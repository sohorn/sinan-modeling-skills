# 本机 Blender 插件清单（2026-12-29 核实）

Blender 5.3.1，MCP 9876 在跑。`bpy.context.preferences.addons` 当前启用 29 项：19 个 `bl_ext.blender_org` 扩展，加 `blender_mcp`、`node_wrangler`、`bl_pkg`、`cycles` 及内置导入导出插件。`userpref.blend` 已保存（13:29），扩展目录 `%APPDATA%\Blender Foundation\Blender\5.3\extensions\blender_org`。**不要重复安装已启用插件。**

## 硬表面 / 布尔 / 倒角

| 扩展 key | 名称与版本 | 已知可用入口 |
|---|---|---|
| `bl_ext.blender_org.hardflow` | Hardflow 1.24.1 | `object.hardflow_boolean`、`object.hardflow_apply_cutters`、`object.hardflow_fix_shading`、`object.hardflow_audit`、`object.hardflow_sort_modifiers`；`mesh.hardflow_draw`、`mesh.hardflow_edge_bevel`、`mesh.hardflow_panel_line` |
| `bl_ext.blender_org.nd` | ND 2.2.1（61 个算子） | `nd.bool_vanilla`、`nd.bool_slice`、`nd.bool_inset`、`nd.bevel`、`nd.edge_bevel`、`nd.wn`、`nd.weld`、`nd.clean_utils`、`nd.make_manifold`、`nd.decimate`、`nd.smooth` |
| `bl_ext.blender_org.EdgeFlow` | EdgeFlow 1.1.2 | `mesh.set_edge_flow`（曲面上把环线贴过去） |
| `bl_ext.blender_org.bool_tool` | Bool Tool 2.1.0 | `object.boolean_*` |
| `bl_ext.blender_org.looptools` | LoopTools 4.7.7 | 环线/桥接/圆形化等，菜单或 `mesh.loop_*` 类算子按实时查询调用 |
| `bl_ext.blender_org.boltfactory` | BoltFactory 0.7.1 | 螺栓/螺母参数化添加 |

## 拓扑 / 重拓扑 / 辅助

| 扩展 key | 名称与版本 | 用途与边界 |
|---|---|---|
| `bl_ext.blender_org.PolyQuilt_Fork` | PolyQuilt Retopology Tool 1.46.8 | 重拓扑交互笔刷，N 面板/工具菜单；MCP 不模拟鼠标，靠 `keyconfigs.addon.keymaps` 确认工具栏注册 |
| `bl_ext.blender_org.topopot_retopo_tool` | TopoPot - Retopology Tool 1.3.1 | 重拓扑笔刷；同上，不拿 `bpy.ops` 假调 |
| `bl_ext.blender_org.auto_mirror` | Auto Mirror 2.5.4 | 对称件修整与镜像辅助 |
| `bl_ext.blender_org.f2` | F2 1.8.5 | 从选中顶点/边生成面；脚本要 `bpy.ops.mesh.f2('INVOKE_DEFAULT')` 才生效 |
| `bl_ext.blender_org.simple_renaming_panel` | Simple Renaming 2.1.9 | 批量改名/加后缀 |
| `bl_ext.blender_org.archimesh` | Archimesh 1.2.5 | 建筑构件辅助（门、窗、楼梯等） |
| `bl_ext.blender_org.extra_mesh_objects` | Extra Mesh Objects 0.4.1 | 额外基础网格体 |
| `bl_ext.blender_org.extra_curve_objectes` | Extra Curve Objects 0.2.0 | 额外曲线体 |
| `bl_ext.blender_org.clothdrop_reborn` | ClothDrop Reborn 2.0.4 | 布料/软包模拟辅助；真实褶皱优先几何/模拟，不拿贴图冒充 |
| `bl_ext.blender_org.keymesh` | Keymesh 2.3.2 | 逐帧网格动画（非静态建模必需） |
| `bl_ext.blender_org.screencast_keys` | Screencast Keys 4.2.2 | 录屏按键显示 |
| `bl_ext.blender_org.quick_sidebar_switcher` | Quick Sidebar Switcher 1.5.1 | N 面板切换 |
| `bl_ext.blender_org.mmd_tools` | MMD Tools 4.5.14 | 仅 MMD 用 |

## 控制与内置

- `blender_mcp`：MCP for Blender，`localhost:9876`，通过 `E:\司南总控\tools\bl_mcp.py` 调 `execute_blender_code` / `get_scene_info` / `look`。
- `node_wrangler`：材质节点整理。
- 其余启用的内置项：`bl_pkg`、`cycles`、`io_anim_bvh`、`io_curve_svg`、`io_mesh_uv_layout`、`io_scene_fbx`、`io_scene_gltf2`、`pose_library`。

## 未装的付费项（不要假设可用）

Hard Ops + BoxCutter（Superhive 套装约 $38）、MACHIN3tools（$8 起，2024 起不再免费）、Flip Fluids、Auto-Rig Pro、BlenderGPT；官方扩展 `bezier_curve_editor` 也未装。

## 检查与调用约定

```python
# execute_blender_code 只读核对
import bpy, json
keys = sorted(bpy.context.preferences.addons.keys())
ext = [k for k in keys if k.startswith('bl_ext.blender_org.')]
print(json.dumps({"count": len(keys), "extensions": ext}, ensure_ascii=False))
```

- 使用前先验证扩展已启用、算子存在：`getattr(bpy.ops.nd, 'bool_vanilla', None)` 等；不存在就明确说没有，不编造工具名。
- 新扩展的安装/启用走 Blender 官方扩展平台（可经 MCP `bpy.ops.extensions.package_install` / `package_install_files`），装完 `bpy.ops.wm.save_userpref()` 并检查返回；不要走后台脚本或重复安装。
- 硬表面交付前跑 `E:\司南总控\tools\bl_topology_audit.py`（只读），不达标先修再进 UV；布线门槛是全四边面（四边面 100%、三角面 0、N 边面 0），用 LoopTools / EdgeFlow / Tris to Quads 转面并整理环线，圆柱端盖与球面也不留三角扇或 N 边面。