# Atri 鼠标指针 — macOS 安装

macOS 原生不支持替换系统光标，需要借助 [Mousecape](https://github.com/alexzielenski/Mousecape) 或其现代重写版 [Mousecape-swiftUI](https://github.com/sdmj76/Mousecape-swiftUI)

## 方式一：Mousecape-swiftUI 一键导入（推荐，macOS 14+）

支持 Intel 与 Apple Silicon，可直接导入 Windows 光标包，动画帧率、热点自动读取

1. 下载 [最新版 Mousecape-swiftUI](https://github.com/sdmj76/Mousecape-swiftUI/releases/latest)，解压后拖入「应用程序」并打开
   - 若提示无法验证开发者：系统设置 → 隐私与安全性 → 点「仍要打开」
2. 菜单 **File → Import from Windows…（⇧⌘I）**，选择本仓库的 **`cursors/` 文件夹**（其中的 `install.inf` 为平铺布局，可直接被识别），或直接将该文件夹拖到主界面
3. 选中导入的 **Atri** 主题，点右上角 **Apply（对勾）**
4. 在 **Settings → General** 打开 **Apply at Login**，否则重启后会恢复系统光标

若整包导入失败，可在编辑器中新建主题，按下表把对应 `.ani` 文件逐个拖到各光标类型的预览区

恢复系统光标：**File → Reset System Cursor**

## 方式二：经典 Mousecape + 序列帧（旧系统 macOS 10.8–13）

经典版 [Mousecape 0.0.6b2](https://github.com/alexzielenski/Mousecape/releases/tag/0.0.6b2) 已停止维护，在新系统上可能部分失效（macOS 26 Tahoe 上箭头 / 文本光标会回退为系统默认，需要额外添加 `ArrowS` / `IBeamS` 别名，建议直接用方式一）

`mac/frames/` 内是为本仓库生成的竖排序列帧 PNG（32×256，8 帧 × 32×32，与 Windows 版动画一致）：

1. 打开 Mousecape，新建 Cape（命名为 Atri），双击进入编辑
2. 按下表为每个标识符添加光标：把对应 PNG 拖入 **1x** 图框（32×32 pt，偏大）；Retina 屏建议拖入 **2x** 图框（16×16 pt，接近系统默认大小，热点坐标减半）
3. 设置 **Frame Count = 8**，**Frame Duration = 0.1**，热点按下表填写
4. 保存后右键该 Cape → **Apply**

## 光标映射表

| 文件            | macOS 光标 | Mousecape 标识符             | 热点 (px) |
| --------------- | ---------- | ---------------------------- | --------- |
| Normal.ani      | 箭头       | com.apple.coregraphics.Arrow | (1, 1)    |
| Help.ani        | 帮助       | com.apple.cursor.2           | (1, 1)    |
| Busy.ani        | 等待       | com.apple.coregraphics.Wait  | (1, 1)    |
| Precision.ani   | 十字线     | com.apple.cursor.4           | (5, 5)    |
| Text.ani        | 文本       | com.apple.coregraphics.IBeam | (3, 8)    |
| Unavailable.ani | 不允许     | com.apple.cursor.24          | (1, 1)    |
| Vertical.ani    | 垂直缩放   | com.apple.cursor.12          | (16, 16)  |
| Horizontal.ani  | 水平缩放   | com.apple.cursor.11          | (16, 16)  |
| Diagonal1.ani   | 对角线 ↘↖  | com.apple.cursor.17          | (16, 16)  |
| Diagonal2.ani   | 对角线 ↙↗  | com.apple.cursor.18          | (16, 16)  |
| Move.ani        | 移动       | com.apple.coregraphics.Move  | (16, 16)  |
| Link.ani        | 链接       | com.apple.cursor.7           | (4, 1)    |

> - Working（后台运行）、Handwriting（手写）、Alternate（候选）在 macOS 中没有对应光标，序列帧仍保留在 `mac/frames/` 供自行分配
> - macOS 26（Tahoe）需要兼容别名：`com.apple.coregraphics.ArrowS` = Arrow、`com.apple.coregraphics.IBeamS` = IBeam、`com.apple.cursor.26`（竖排文本）= Text、`com.apple.cursor.20`（十字线族）= Precision
> - 部分应用（如浏览器、游戏）会强制使用自带光标，属于正常现象

## 重新生成序列帧

修改 `.ani` 后运行（无需第三方依赖）：

```
python tools/ani2frames.py
```

