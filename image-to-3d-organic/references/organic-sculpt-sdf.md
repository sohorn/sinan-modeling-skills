# 有机雕塑参考图复刻（SDF 网格化 + SketchUp 导入）

适用：液态金属飘带/枝杈雕塑、骷髅头、熔融玻璃体这类 SketchUp 原生工具做不出的有机体，又不能接受卡通/低模近似。

## 流程（对应 SKILL 的四道门禁）
0. 输入体检：列出视图数量、透视、反光/光照干扰、尺度参照；缺的写假设。
1. 写骨架 + 出 2–3 个粗模候选（8–12mm 步长，单个 < 30s，每个 1 张预览）→ 主人确认。
2. C# 写 SDF（ps1 内嵌编译，powershell.exe 5.1 跑），行进四面体网格化 → txt（第一行 顶点数 三角数，然后顶点 mm，然后 0 起始三角索引）。
3. 三角面绕序在 AddTri 里用 SDF 数值梯度定向，Ruby 端不翻面。
4. Ruby 读 txt 进 `Geom::PolygonMesh`（`add_point` 返回的 1 起始 id 必须存下来传给 `add_polygon(id,id,id)`），`add_faces_from_mesh(mesh, 0)`，全部边 soft+smooth，赋材质写 Enscape XML，设相机背景，`write_image` 出预览，`model.save`。
5. 过门禁 3 的工程验收与四项视觉对比后再交付。

## 参数三件套（必须匹配）
- 体素步长 ≤ 最细特征/3：牙宽 5–8mm → 步长 ≤ 2mm；10mm 厚带子用 3.9mm 全是台阶。细特征可以局部加密或改用参数化曲面。
- Smin 融合半径：大 k 是"糊"的元凶，会把眼窝、颧下、颅缝填成浮肿圆包；五官硬并或小 k（1–3mm），凹腔用 `Smax(d, -cavity, 小k)`。
- 顶点合并容差：共享面顶点按 `round(coord*(1/容差))` 合并，取 0.1mm（10/mm）。40/mm 太严 → 重复顶点 → 微缝 + 麻点。表面台阶是网格太粗，不是容差问题。
- 绕序：`dot(面法线, SDF梯度) < 0` 就翻转；别用"面法线·(面心−中心)"，凹陷区必判错（骷髅整片发黑）。

## 构造思路
- 先读拓扑再选构造：液态金属飘带是"主干 + 分叉枝杈围出圆孔 + 末端尖刺 + 分叉处薄片"，不是"厚带打六个圆孔"。`Smax(带子, -圆柱)` 出来的是带孔厚板 + 椭球鼓包，一眼不沾边。
- 圆孔 = 枝杈之间的负空间：主干中心线 + 3–4 条分叉支管，管间自然留空；尖刺从枝杈末端收细。
- 曲率/厚度渐变：主干粗、根部细、边缘薄。

## 材质（Enscape GENERIC XML）
- 铬/液态金属：Metallic 1、Roughness 0.06、Specular 1.0、BumpAmount 0.08、色 #C6CAD2。
- 石膏/骨：Roughness 0.58、Specular 0.32、BumpAmount 0.12、色 #E8E5DD，背景近黑 (18,18,20)。

## 成本与节奏
- 12 万面导入 SketchUp 约 4–5 分钟，期间 Responding=False、CPU 涨属正常；轮询结果文件，别重复发。
- 粗模阶段禁止进入细网格/SDF 高分辨率，禁止跑 > 1 分钟的自动化。
- 命令桥（Windows）：SU 2022 `E:\a\su2022\SketchUp.exe`，桥文件 `%APPDATA%\SketchUp\SketchUp 2022\SketchUp\Plugins\zz_dev_bridge.rb`，轮询 `E:\a\_diag_clothworks\cmd\next.rb`；SU 重启后必须重写 next.rb 才会触发；日志 `cmd\bridge.log`。
- Ruby 坑：顶层局部变量在方法里不可见（用 `$` 全局）；PowerShell 写含 `$` 的串用单引号；txt/rb 用 UTF-8。

## 自检
把预览与原图并排比四项：拓扑结构、凹腔/凸起位置、最细特征（牙/尖刺/薄片）清晰度、表面是否台阶或噪点。只"能看出是什么"不算过。
