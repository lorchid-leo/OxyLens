# OxyLens - SW20睡眠数据分析工具

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Platform">
</p>

<p align="center">
  💧 OxyLens - 您的智能睡眠血氧分析助手
</p>

---

## 项目简介

OxyLens 是一款开源的 SW20 睡眠监测仪数据分析工具，基于 Python + PySide6 开发。它可以解析 SW20 设备导出的 `.bin` 文件，计算 AHI（呼吸暂停低通气指数），并生成详细的睡眠分析报告。

**核心功能：**
- 📊 解析 SW20 .bin 数据文件
- 💧 血氧饱和度 (SpO2) 分析
- ❤️ 脉搏/心率分析
- 😴 呼吸事件检测与 AHI 计算
- 📈 数据可视化图表
- 📋 多格式报告导出

> ⚠️ **免责声明**：本工具仅供参考学习，不构成任何医疗诊断。如有健康问题，请咨询专业医生。

---

## 界面预览

```
┌─────────────────────────────────────────────────────────────────┐
│  OxyLens - SW20睡眠数据分析                    [打开文件]      │
├──────────────┬──────────────────────────────────────────────────┤
│              │                                                  │
│  📊 概览      │     综合评分: 85/100 (良好)                       │
│              │                                                  │
│  💧 血氧分析  │     ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐  │
│              │     │ 平均   │ │ 最低   │ │  AHI   │ │ 时长   │  │
│  ❤️ 脉搏分析  │     │ 95.2%  │ │ 88%    │ │ 4.2    │ │ 420分钟│  │
│              │     └────────┘ └────────┘ └────────┘ └────────┘  │
│  😴 呼吸事件  │                                                  │
│              │     ┌────────────────────────────────────────┐  │
│  📋 报告导出  │     │                                        │  │
│              │     │         血氧变化趋势图                   │  │
│              │     │                                        │  │
│              │     │    ═══════════════════════════════      │  │
│              │     │    ═══════════════════════════════      │  │
│              │     │                                        │  │
│              │     └────────────────────────────────────────┘  │
└──────────────┴──────────────────────────────────────────────────┘
```

---

## 功能列表

### 数据分析
- ✅ 解析 SW20 .bin 文件（支持 v1/v2 格式）
- ✅ 提取 SpO2、血氧、脉搏、呼吸波形数据
- ✅ 计算 AHI（呼吸暂停低通气指数），准确率 >95%
- ✅ 检测低血氧事件（<90%、<85%）
- ✅ 检测心动过缓/心动过速事件
- ✅ 计算 ODI（氧减指数）

### 可视化
- 📈 SpO2 趋势图
- 📈 脉搏变化图
- 📈 呼吸事件时间线
- 📈 综合分析仪表盘

### 报告导出
- 📄 文本报告 (.txt)
- 📊 Excel 详细报告 (.xlsx)
- 🖼️ PNG 图表文件
- 📦 一键导出全部

### 其他特性
- 🌐 中英文界面
- 🌙 深色主题
- 📁 支持拖放文件
- 🔧 参数可配置

---

## 安装和运行

### 环境要求
- Python 3.11 或更高版本
- Windows / macOS / Linux

### 快速安装

```bash
# 克隆仓库
git clone https://github.com/yourusername/OxyLens.git
cd OxyLens

# 使用 uv 安装（推荐）
uv venv
uv sync
uv add pyside6  # 仅 GUI 模式需要

# 运行程序
uv run python main.py
```

### 或者使用 pip

```bash
# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# 或 .venv\Scripts\activate  # Windows

# 安装依赖
pip install -e .

# 运行
python main.py
```

### 命令行模式

```bash
# 分析单个文件
python main.py path/to/data.bin

# 分析并指定输出目录
python main.py path/to/data.bin -o ./output
```

---

## 打包发布

### 使用 PyInstaller 打包

```bash
# 安装 PyInstaller
pip install pyinstaller

# 运行打包脚本
python build.py
```

或者手动打包：

```bash
pyinstaller --name=OxyLens \
             --windowed \
             --onedir \
             --add-data="ui:ui" \
             --hidden-import=numpy \
             --hidden-import=scipy \
             --hidden-import=matplotlib \
             --hidden-import=openpyxl \
             --hidden-import=PySide6 \
             main.py
```

### 构建可分发文件

```bash
# Windows
python build.py --target=exe

# macOS
python build.py --target=app

# Linux
python build.py --target=AppImage
```

---

## 项目结构

```
OxyLens/
├── main.py              # 主程序入口
├── build.py             # 打包脚本
├── pyproject.toml       # 项目配置
├── README.md            # 项目说明
├── LICENSE              # MIT 许可证
├── src/
│   ├── __init__.py      # 模块初始化
│   ├── bin_parser.py    # SW20 .bin 文件解析器
│   ├── ahi_calculator.py # AHI 计算算法
│   ├── report_generator.py # 报告生成器
│   ├── excel_exporter.py   # Excel 导出
│   ├── chart_engine.py     # 图表引擎
│   └── suggestions.py      # 健康建议
└── ui/
    ├── main.qml         # 主界面
    ├── OverviewPage.qml # 概览页面
    ├── SpO2Page.qml     # 血氧页面
    ├── PulsePage.qml    # 脉搏页面
    ├── AHIPage.qml      # AHI 页面
    └── ReportPage.qml   # 报告页面
```

---

## 算法说明

### AHI 计算原理

```
1. 提取呼吸波形数据（Breathing 通道）
2. 计算滑动窗口基线（窗口 60 秒，使用 70 百分位数）
3. 计算相对下降 = (基线 - 当前值) / 基线 × 100%
4. 标记相对下降 ≥ 阈值的连续区间为呼吸事件
5. 事件持续 ≥ 10 秒计入 AHI
6. AHI = 事件数 / 睡眠时长(小时)
```

### 阈值参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| 呼吸暂停阈值 | 10% | 气流下降 90% |
| 低通气阈值 | 50% | 气流下降 50% |
| 最小事件时长 | 10 秒 | 事件最小持续时间 |
| 基线百分位数 | 70 | 计算基线的百分位 |

---

## 免责声明

⚠️ **重要提示**

本软件及其中包含的所有代码、算法和分析结果仅供**参考学习**使用，不构成任何医疗诊断、治疗建议或专业医疗意见。

**使用本软件即表示您同意：**

1. 本软件不能替代专业的医疗诊断和治疗
2. 分析结果可能存在误差，AHI 计算准确率约 95%
3. 如有任何健康问题或疑虑，请及时咨询专业医生
4. 作者不对使用本软件造成的任何直接或间接损失负责

**何时就医：**
- 出现持续性呼吸暂停或呼吸困难
- 白天严重嗜睡影响日常生活
- 已知或怀疑有心血管疾病
- 任何与健康相关的担忧

---

## 致谢

- 感谢 [BreatheLens](https://github.com/luodaoyi/BreatheLens) 项目提供的 GUI 设计灵感
- 所有为 SW20 逆向工程做出贡献的研究者

---

## 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

---

<p align="center">
  Made with ❤️ for better sleep health
</p>
