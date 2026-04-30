#!/usr/bin/env python3
"""
OxyLens - SW20睡眠监测仪数据分析工具
主模块

功能：整合所有分析模块，提供统一的分析接口
"""

import logging
from typing import Dict, Any, Optional, List
from pathlib import Path
import numpy as np

from .bin_parser import SW20BinParser, ChannelData
from .ahi_calculator import AHICalculator, AHIResult
from .report_generator import ReportGenerator
from .excel_exporter import ExcelExporter
from .suggestions import SuggestionEngine
from .chart_engine import ChartEngine

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


__version__ = '1.0.0'
__author__ = 'OxyLens Team'


class OxyLensAnalyzer:
    """OxyLens 分析器主类"""
    
    def __init__(self):
        """初始化分析器"""
        self.parser: Optional[SW20BinParser] = None
        self.ahi_calculator = AHICalculator()
        self.report_generator = ReportGenerator()
        self.excel_exporter = ExcelExporter()
        self.suggestion_engine = SuggestionEngine()
        self.chart_engine = ChartEngine()
        
        self._analysis_result: Optional[Dict[str, Any]] = None
    
    def load_file(self, file_path: str) -> bool:
        """加载 .bin 文件
        
        Args:
            file_path: .bin 文件路径
            
        Returns:
            是否加载成功
        """
        try:
            logger.info(f"正在加载文件: {file_path}")
            self.parser = SW20BinParser(file_path)
            self._analysis_result = None  # 清空之前的分析结果
            return True
        except Exception as e:
            logger.error(f"加载文件失败: {e}")
            return False
    
    def analyze(self) -> Dict[str, Any]:
        """执行完整分析
        
        Returns:
            分析结果字典
        """
        if self.parser is None:
            raise RuntimeError("请先加载文件")
        
        logger.info("开始分析...")
        
        # 提取通道数据
        spo2_data = self.parser.analyze_spo2()
        pulse_data = self.parser.analyze_pulse()
        
        # 计算 AHI
        breathing_data = self.parser.extract_channel('Breathing')
        ahi_result = self.ahi_calculator.calculate(
            breathing_data.data,
            sample_rate=breathing_data.sample_rate,
            recording_minutes=breathing_data.duration_minutes
        )
        
        # 生成建议
        suggestions = self.suggestion_engine.generate_comprehensive_suggestions(
            spo2_data, pulse_data, ahi_result.to_dict()
        )
        
        # 组装结果
        self._analysis_result = {
            'file_info': self.parser.get_file_info(),
            'spo2': spo2_data,
            'pulse': pulse_data,
            'ahi': ahi_result.to_dict(),
            'suggestions': suggestions,
            'breathing': breathing_data.to_dict()
        }
        
        logger.info("分析完成")
        return self._analysis_result
    
    def get_result(self) -> Optional[Dict[str, Any]]:
        """获取分析结果
        
        Returns:
            分析结果字典
        """
        return self._analysis_result
    
    def generate_report(self, output_path: Optional[str] = None) -> str:
        """生成文本报告
        
        Args:
            output_path: 输出文件路径，可选
            
        Returns:
            报告文本
        """
        if self._analysis_result is None:
            self.analyze()
        
        report = self.report_generator.generate_detailed_report(self._analysis_result)
        
        if output_path:
            self.report_generator.save_report(self._analysis_result, output_path)
        
        return report
    
    def export_excel(self, output_path: str) -> Optional[str]:
        """导出Excel报告
        
        Args:
            output_path: 输出文件路径
            
        Returns:
            成功返回文件路径，失败返回None
        """
        if self._analysis_result is None:
            self.analyze()
        
        return self.excel_exporter.export(self._analysis_result, output_path)
    
    def generate_charts(self, output_dir: str) -> Dict[str, str]:
        """生成图表文件
        
        Args:
            output_dir: 输出目录
            
        Returns:
            图表文件路径字典
        """
        if self._analysis_result is None:
            self.analyze()
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        paths = {}
        
        # SpO2 图表
        spo2_with_data = {
            **self._analysis_result.get('spo2', {}),
            'data': self.parser.extract_channel('SpO2').data if self.parser else np.array([])
        }
        spo2_path = self.chart_engine.generate_spo2_chart(
            spo2_with_data,
            str(output_dir / 'spo2_chart.png')
        )
        if spo2_path:
            paths['spo2'] = spo2_path
        
        # 脉搏图表
        pulse_with_data = {
            **self._analysis_result.get('pulse', {}),
            'data': self.parser.extract_channel('Pulse').data if self.parser else np.array([])
        }
        pulse_path = self.chart_engine.generate_pulse_chart(
            pulse_with_data,
            str(output_dir / 'pulse_chart.png')
        )
        if pulse_path:
            paths['pulse'] = pulse_path
        
        # AHI 时间线
        ahi_path = self.chart_engine.generate_ahi_timeline(
            self._analysis_result.get('ahi', {}),
            str(output_dir / 'ahi_timeline.png')
        )
        if ahi_path:
            paths['ahi'] = ahi_path
        
        # 综合图表
        comprehensive_path = self.chart_engine.generate_comprehensive_chart(
            spo2_with_data,
            pulse_with_data,
            self._analysis_result.get('ahi', {}),
            str(output_dir / 'comprehensive_chart.png')
        )
        if comprehensive_path:
            paths['comprehensive'] = comprehensive_path
        
        return paths
    
    def export_all(self, output_dir: str) -> Dict[str, str]:
        """导出所有报告和图表
        
        Args:
            output_dir: 输出目录
            
        Returns:
            导出文件路径字典
        """
        if self._analysis_result is None:
            self.analyze()
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        paths = {}
        
        # 文本报告
        report_path = output_dir / 'report.txt'
        self.report_generator.save_report(self._analysis_result, str(report_path))
        paths['report'] = str(report_path)
        
        # Excel 报告
        excel_path = output_dir / 'report.xlsx'
        excel_result = self.excel_exporter.export(self._analysis_result, str(excel_path))
        if excel_result:
            paths['excel'] = excel_result
        
        # 图表
        chart_paths = self.generate_charts(str(output_dir / 'charts'))
        paths.update(chart_paths)
        
        return paths
    
    def get_summary(self) -> Dict[str, Any]:
        """获取摘要信息
        
        Returns:
            摘要字典
        """
        if self._analysis_result is None:
            self.analyze()
        
        file_info = self._analysis_result.get('file_info', {})
        spo2 = self._analysis_result.get('spo2', {})
        pulse = self._analysis_result.get('pulse', {})
        ahi = self._analysis_result.get('ahi', {})
        suggestions = self._analysis_result.get('suggestions', {})
        
        return {
            'filename': file_info.get('filename', ''),
            'duration_minutes': file_info.get('duration_minutes', 0),
            'spo2': {
                'mean': spo2.get('mean', 0),
                'min': spo2.get('min', 0),
                'max': spo2.get('max', 0),
                'T90': spo2.get('T90', 0),
                'ODI': spo2.get('ODI', 0),
                'event_count': spo2.get('event_count', 0)
            },
            'pulse': {
                'mean': pulse.get('mean', 0),
                'min': pulse.get('min', 0),
                'max': pulse.get('max', 0),
                'bradycardia_count': pulse.get('bradycardia_count', 0),
                'tachycardia_count': pulse.get('tachycardia_count', 0)
            },
            'ahi': {
                'value': ahi.get('ahi', 0),
                'severity': ahi.get('severity_zh', '未知'),
                'apnea_count': ahi.get('apnea_count', 0),
                'hypopnea_count': ahi.get('hypopnea_count', 0)
            },
            'overall_score': suggestions.get('overall_score', 0),
            'overall_assessment': suggestions.get('overall_assessment', '')
        }


# 便捷函数
def analyze_file(file_path: str) -> Dict[str, Any]:
    """便捷分析函数
    
    Args:
        file_path: .bin 文件路径
        
    Returns:
        分析结果字典
    """
    analyzer = OxyLensAnalyzer()
    analyzer.load_file(file_path)
    return analyzer.analyze()
