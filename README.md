# Atri 鼠标指针

Atri 主题的动态鼠标指针，包含 15 种指针状态。Windows 10 / 11 使用 `.ani`，macOS 通过 Mousecape 安装（见 [mac/README.md](mac/README.md)）

## 目录结构

```
├── Atri-Setup.exe   一键安装程序（Windows）
├── Install.inf      安装脚本（右键安装，自动弹出鼠标属性）
├── cursors/         15 个 .ani 动态光标文件 + 平铺布局 install.inf（供 macOS 整包导入）
├── mac/             macOS 安装教程 + 序列帧 PNG
├── tools/           .ani → 序列帧转换脚本
└── README.md
```

## Windows 安装方式

### 方式一：一键安装

双击运行 `Atri-Setup.exe`，按提示完成安装。若出现 SmartScreen 提示，选择「更多信息 → 仍要运行」

### 方式二：INF 右键安装（推荐）

1. 右键 `Install.inf` → 选择「安装」（Windows 11 需先点「显示更多选项」）
2. 确认 UAC 后，光标被复制到 `C:\Windows\Cursors\Atri`，注册并应用 **Atri** 方案
3. 安装完成后会自动弹出「鼠标属性」的「指针」选项卡，点击「确定」即可看到新指针

### 方式三：完全手动

1. 将 `cursors/` 整个文件夹复制到 `C:\Windows\Cursors\Atri`
2. 打开鼠标属性 →「指针」选项卡，逐项选中指针状态，点「浏览」指定对应的 `.ani` 文件（对照下方映射表）
3. 点「另存为」，将方案命名为 `Atri`，然后应用

## macOS 安装

见 [mac/README.md](mac/README.md)。推荐用 [Mousecape-swiftUI](https://github.com/sdmj76/Mousecape-swiftUI)（macOS 14+）直接导入 `cursors/` 文件夹；旧系统可用经典 Mousecape 配合 `mac/frames/` 序列帧

## 光标映射表

| 文件            | 指针状态（中文）   | 注册表键名  |
| --------------- | ------------------ | ----------- |
| Normal.ani      | 正常选择           | Arrow       |
| Help.ani        | 帮助选择           | Help        |
| Working.ani     | 后台运行           | AppStarting |
| Busy.ani        | 忙                 | Wait        |
| Precision.ani   | 精确选择           | Crosshair   |
| Text.ani        | 文本选择           | IBeam       |
| Handwriting.ani | 手写               | NWPen       |
| Unavailable.ani | 不可用             | No          |
| Vertical.ani    | 垂直调整大小       | SizeNS      |
| Horizontal.ani  | 水平调整大小       | SizeWE      |
| Diagonal1.ani   | 沿对角线调整大小 1 | SizeNWSE    |
| Diagonal2.ani   | 沿对角线调整大小 2 | SizeNESW    |
| Move.ani        | 移动               | SizeAll     |
| Alternate.ani   | 候选               | UpArrow     |
| Link.ani        | 链接选择           | Hand        |

> 注：本包不含「位置选择」（Pin）与「人员选择」（Person），这两项保留系统默认光标

## 卸载

1. 在鼠标属性 →「指针」中将方案切换回「Windows 默认」
2. 删除 `C:\Windows\Cursors\Atri` 文件夹
3. （可选）删除注册表 `HKEY_CURRENT_USER\Control Panel\Cursors\Schemes` 下的 `Atri` 值
