#!/usr/bin/env python3
"""
OxyLens - SW20睡眠监测仪数据分析工具
主程序入口

功能：PySide6 + QML 图形界面
"""

import sys
import os
import logging
from pathlib import Path
from typing import Optional
import asyncio

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 尝试导入 PySide6
try:
    from PySide6.QtCore import QCoreApplication, QTranslator, QLocale
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlApplicationEngine
    from PySide6.QtQuick import QQuickView
    PYSIDE6_AVAILABLE = True
except ImportError:
    logger.warning("PySide6未安装，GUI模式不可用")
    PYSIDE6_AVAILABLE = False

# 全局变量
_analyzer = None
_engine = None


def get_analyzer():
    """获取分析器实例"""
    global _analyzer
    if _analyzer is None:
        from src import OxyLensAnalyzer
        _analyzer = OxyLensAnalyzer()
    return _analyzer


def get_engine():
    """获取QML引擎"""
    global _engine
    if _engine is None and PYSIDE6_AVAILABLE:
        _engine = QQmlApplicationEngine()
    return _engine


class AnalysisWorker:
    """异步分析工作器"""
    
    def __init__(self):
        self._current_file: Optional[str] = None
        self._result: Optional[dict] = None
    
    def analyze(self, file_path: str) -> dict:
        """执行分析"""
        try:
            analyzer = get_analyzer()
            if analyzer.load_file(file_path):
                self._result = analyzer.analyze()
                return self._result
            else:
                return {'error': '文件加载失败'}
        except Exception as e:
            logger.error(f"分析失败: {e}")
            return {'error': str(e)}
    
    def get_summary(self) -> dict:
        """获取摘要"""
        analyzer = get_analyzer()
        return analyzer.get_summary()
    
    def export_excel(self, output_path: str) -> str:
        """导出Excel"""
        analyzer = get_analyzer()
        result = analyzer.export_excel(output_path)
        return result if result else ''
    
    def generate_charts(self, output_dir: str) -> dict:
        """生成图表"""
        analyzer = get_analyzer()
        return analyzer.generate_charts(output_dir)


# 全局工作器
_worker = AnalysisWorker()


def qml_register_types():
    """注册QML类型"""
    if not PYSIDE6_AVAILABLE:
        return
    
    # 导入需要暴露给QML的类
    from PySide6.QtCore import QObject, Slot, Signal, Property
    
    class OxyLensBridge(QObject):
        """QML桥接类"""
        
        # 信号定义
        analysisStarted = Signal()
        analysisCompleted = Signal(dict)
        analysisError = Signal(str)
        fileLoaded = Signal(dict)
        
        def __init__(self, parent=None):
            super().__init__(parent)
            self._worker = AnalysisWorker()
            self._current_summary = {}
        
        @Slot(str)
        def loadFile(self, file_path: str):
            """加载文件"""
            logger.info(f"加载文件: {file_path}")
            self.analysisStarted.emit()
            
            try:
                result = self._worker.analyze(file_path)
                if 'error' in result:
                    self.analysisError.emit(result['error'])
                else:
                    self._current_summary = self._worker.get_summary()
                    self.analysisCompleted.emit(self._current_summary)
                    self.fileLoaded.emit(self._current_summary)
            except Exception as e:
                logger.error(f"加载失败: {e}")
                self.analysisError.emit(str(e))
        
        @Slot(result=dict)
        def getSummary(self):
            """获取摘要"""
            return self._current_summary
        
        @Slot(str, result=str)
        def exportExcel(self, output_path: str):
            """导出Excel"""
            try:
                result = self._worker.export_excel(output_path)
                return result if result else ''
            except Exception as e:
                logger.error(f"导出失败: {e}")
                return ''
        
        @Slot(str, result=dict)
        def generateCharts(self, output_dir: str):
            """生成图表"""
            try:
                return self._worker.generate_charts(output_dir)
            except Exception as e:
                logger.error(f"图表生成失败: {e}")
                return {}
        
        @Slot(result=str)
        def getFullReport(self):
            """获取完整报告文本"""
            analyzer = get_analyzer()
            return analyzer.generate_report()
    
    # 注册类型
    from PySide6.QtQml import qmlRegisterType
    
    # 注册为单例
    qmlRegisterType(OxyLensBridge, 'OxyLens', 1, 0, 'OxyLensBridge')
    
    return OxyLensBridge


def run_gui():
    """运行GUI模式"""
    if not PYSIDE6_AVAILABLE:
        print("错误: PySide6未安装，无法启动GUI")
        print("请运行: uv add pyside6")
        return 1
    
    # 创建应用
    app = QGuiApplication(sys.argv)
    
    # 设置应用信息
    app.setApplicationName("OxyLens")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("OxyLens")
    
    # 注册QML类型
    qml_register_types()
    
    # 创建QML引擎
    engine = QQmlApplicationEngine()
    
    # 获取QML文件路径
    qml_file = Path(__file__).parent / 'ui' / 'main.qml'
    
    if not qml_file.exists():
        logger.error(f"QML文件不存在: {qml_file}")
        # 创建简单的备用QML
        create_emergency_qml()
        qml_file = Path(__file__).parent / 'ui' / 'main.qml'
    
    # 加载QML
    engine.load(str(qml_file))
    
    if not engine.rootObjects():
        logger.error("QML加载失败")
        return 1
    
    # 运行应用
    return app.exec()


def create_emergency_qml():
    """创建应急QML文件"""
    qml_dir = Path(__file__).parent / 'ui'
    qml_dir.mkdir(exist_ok=True)
    
    emergency_qml = '''import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import QtQuick.Window 2.15

ApplicationWindow {
    visible: true
    width: 1000
    height: 700
    title: "OxyLens - SW20睡眠数据分析"
    
    Rectangle {
        anchors.fill: parent
        color: "#1e1e1e"
        
        ColumnLayout {
            anchors.centerIn: parent
            spacing: 20
            
            Text {
                text: "OxyLens"
                font.pixelSize: 32
                font.bold: true
                color: "#00BFFF"
                Layout.alignment: Qt.AlignCenter
            }
            
            Text {
                text: "SW20睡眠监测仪数据分析工具"
                font.pixelSize: 18
                color: "#cccccc"
                Layout.alignment: Qt.AlignCenter
            }
            
            Button {
                text: "选择 .bin 文件"
                Layout.alignment: Qt.AlignCenter
                padding: 15
                font.pixelSize: 16
                
                contentItem: Text {
                    text: parent.text
                    color: "#ffffff"
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                
                background: Rectangle {
                    color: "#4472C4"
                    radius: 5
                }
                
                onClicked: fileDialog.open()
            }
            
            FileDialog {
                id: fileDialog
                title: "选择SW20 .bin文件"
                folder: shortcuts.home
                nameFilters: ["BIN files (*.bin)", "All files (*)"]
                onAccepted: console.log("Selected: " + fileDialog.fileUrl)
            }
        }
    }
}
'''
    with open(qml_dir / 'main.qml', 'w', encoding='utf-8') as f:
        f.write(emergency_qml)


def run_cli(file_path: str = None, output_dir: str = None):
    """运行命令行模式"""
    if file_path is None:
        print("用法: python main.py <bin文件路径> [-o <输出目录>]")
        return 1
    
    from src import OxyLensAnalyzer
    
    analyzer = OxyLensAnalyzer()
    
    # 加载文件
    print(f"加载文件: {file_path}")
    if not analyzer.load_file(file_path):
        print("错误: 文件加载失败")
        return 1
    
    # 执行分析
    print("正在分析...")
    analyzer.analyze()
    
    # 输出摘要
    summary = analyzer.get_summary()
    print("\n" + "=" * 50)
    print("分析结果摘要")
    print("=" * 50)
    print(f"文件: {summary['filename']}")
    print(f"记录时长: {summary['duration_minutes']:.1f} 分钟")
    print()
    print("【血氧】")
    print(f"  平均: {summary['spo2']['mean']:.1f}%")
    print(f"  最低: {summary['spo2']['min']:.0f}%")
    print(f"  T90: {summary['spo2']['T90']:.2f}%")
    print()
    print("【脉搏】")
    print(f"  平均: {summary['pulse']['mean']:.1f} BPM")
    print(f"  范围: {summary['pulse']['min']}-{summary['pulse']['max']} BPM")
    print()
    print("【AHI】")
    print(f"  AHI: {summary['ahi']['value']:.2f} 次/小时")
    print(f"  严重程度: {summary['ahi']['severity']}")
    print(f"  呼吸暂停: {summary['ahi']['apnea_count']} 次")
    print(f"  低通气: {summary['ahi']['hypopnea_count']} 次")
    print()
    print("【综合评分】")
    print(f"  {summary['overall_score']}/100 ({summary['overall_assessment']})")
    print("=" * 50)
    
    # 导出
    if output_dir:
        print(f"\n导出到: {output_dir}")
        paths = analyzer.export_all(output_dir)
        print("导出完成:")
        for name, path in paths.items():
            print(f"  {name}: {path}")
    
    return 0


def print_help():
    """打印帮助信息"""
    help_text = """
OxyLens - SW20睡眠监测仪数据分析工具

用法:
  python main.py [选项] [bin文件路径]

选项:
  -h, --help     显示此帮助信息
  -o <目录>      指定输出目录

示例:
  python main.py data.bin                    # 分析文件
  python main.py data.bin -o ./output       # 分析并输出到指定目录

如需GUI模式，请确保 PySide6 已安装:
  uv add pyside6
  python main.py
"""
    print(help_text)


def main():
    """主函数"""
    # 检查参数
    if len(sys.argv) > 1:
        # 检查帮助选项
        if sys.argv[1] in ['-h', '--help']:
            print_help()
            return 0
        
        # 命令行模式
        file_path = sys.argv[1]
        output_dir = None
        
        if '-o' in sys.argv:
            idx = sys.argv.index('-o')
            if idx + 1 < len(sys.argv):
                output_dir = sys.argv[idx + 1]
        
        return run_cli(file_path, output_dir)
    else:
        # GUI模式
        if PYSIDE6_AVAILABLE:
            return run_gui()
        else:
            print("PySide6未安装")
            print()
            print_help()
            return 1


if __name__ == '__main__':
    sys.exit(main())
