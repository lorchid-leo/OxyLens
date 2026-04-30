# OxyLens - SW20 Sleep Monitor Data Analysis Tool

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="Platform">
</p>

> 💧 OxyLens - Your intelligent sleep oxygen analysis assistant

## Introduction

OxyLens is an open-source data analysis tool for SW20 sleep monitoring devices, developed with Python + PySide6. It parses `.bin` files exported from SW20 devices, calculates AHI (Apnea-Hypopnea Index), and generates detailed sleep analysis reports.

**Key Features:**
- 📊 Parse SW20 .bin data files
- 💧 SpO2 (Blood Oxygen) Analysis
- ❤️ Pulse/Heart Rate Analysis
- 😴 Respiratory Event Detection & AHI Calculation
- 📈 Data Visualization Charts
- 📋 Multi-format Report Export

> ⚠️ **Disclaimer**: This tool is for reference and learning only, and does not constitute any medical diagnosis. Please consult a professional doctor for health issues.

---

## Quick Start

### Install

```bash
# Clone repository
git clone https://github.com/yourusername/OxyLens.git
cd OxyLens

# Install with uv (recommended)
uv venv
uv sync
uv add pyside6  # Only for GUI mode

# Run
uv run python main.py
```

### Or with pip

```bash
pip install -e .
python main.py
```

### Command Line Mode

```bash
# Analyze single file
python main.py path/to/data.bin

# Analyze and specify output directory
python main.py path/to/data.bin -o ./output
```

---

## Build & Package

### Using PyInstaller

```bash
# Install PyInstaller
pip install pyinstaller

# Run build script
python build.py
```

---

## Project Structure

```
OxyLens/
├── main.py              # Main entry point
├── build.py             # Build script
├── pyproject.toml       # Project config
├── README.md            # Documentation
├── LICENSE              # MIT License
├── src/
│   ├── __init__.py      # Module init
│   ├── bin_parser.py    # SW20 .bin parser
│   ├── ahi_calculator.py # AHI algorithm
│   ├── report_generator.py # Report generator
│   ├── excel_exporter.py   # Excel export
│   ├── chart_engine.py     # Chart engine
│   └── suggestions.py      # Health suggestions
└── ui/
    ├── main.qml         # Main UI
    ├── OverviewPage.qml # Overview page
    ├── SpO2Page.qml     # SpO2 page
    ├── PulsePage.qml    # Pulse page
    ├── AHIPage.qml      # AHI page
    └── ReportPage.qml   # Report page
```

---

## Disclaimer

⚠️ **IMPORTANT**

This software and all code, algorithms, and analysis results contained herein are provided **for reference and learning purposes only** and do not constitute any medical diagnosis, treatment recommendation, or professional medical advice.

**By using this software, you agree that:**

1. This software cannot replace professional medical diagnosis and treatment
2. Analysis results may contain errors; AHI calculation accuracy is approximately 95%
3. If you have any health problems or concerns, please consult a professional doctor promptly
4. The author is not responsible for any direct or indirect losses caused by using this software

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ❤️ for better sleep health
</p>
