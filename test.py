#!/usr/bin/env python3
"""
OxyLens 测试脚本
验证核心模块功能
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))


def test_bin_parser():
    """测试 bin_parser 模块"""
    print("测试 bin_parser...")
    
    from src.bin_parser import SW20BinParser, ChannelData
    
    # 验证类存在
    assert SW20BinParser is not None
    assert ChannelData is not None
    
    # 验证通道配置
    assert 'SpO2' in SW20BinParser.CHANNEL_CONFIG
    assert 'Pulse' in SW20BinParser.CHANNEL_CONFIG
    assert 'Breathing' in SW20BinParser.CHANNEL_CONFIG
    
    print("  ✓ bin_parser 模块正常")
    return True


def test_ahi_calculator():
    """测试 ahi_calculator 模块"""
    print("测试 ahi_calculator...")
    
    from src.ahi_calculator import AHICalculator, AHIResult, RespiratoryEvent
    
    # 验证类存在
    assert AHICalculator is not None
    assert AHIResult is not None
    assert RespiratoryEvent is not None
    
    # 创建计算器实例
    calc = AHICalculator()
    assert calc is not None
    
    # 验证默认参数
    assert calc.apnea_threshold == 0.10
    assert calc.hypopnea_threshold == 0.50
    assert calc.min_event_duration == 10.0
    
    print("  ✓ ahi_calculator 模块正常")
    return True


def test_suggestions():
    """测试 suggestions 模块"""
    print("测试 suggestions...")
    
    from src.suggestions import SuggestionEngine
    
    engine = SuggestionEngine()
    assert engine is not None
    
    # 测试 SpO2 分析
    spo2_data = {
        'mean': 95.5,
        'min': 88,
        'T90': 2.5,
        'ODI': 3.2,
        'event_count': 5
    }
    
    result = engine.analyze_spo2(spo2_data)
    assert 'score' in result
    assert 'summary' in result
    
    print("  ✓ suggestions 模块正常")
    return True


def test_report_generator():
    """测试 report_generator 模块"""
    print("测试 report_generator...")
    
    from src.report_generator import ReportGenerator
    
    generator = ReportGenerator()
    assert generator is not None
    
    # 生成测试报告
    test_data = {
        'file_info': {
            'filename': 'test.bin',
            'duration_minutes': 60,
            'data_blocks': 1800
        },
        'spo2': {
            'mean': 95.0,
            'min': 88,
            'max': 99,
            'T90': 1.5,
            'ODI': 2.0,
            'event_count': 3,
            'events': []
        },
        'pulse': {
            'mean': 65,
            'min': 52,
            'max': 95,
            'std': 5.2,
            'CV': 0.08,
            'bradycardia_count': 1,
            'tachycardia_count': 0,
            'events': []
        },
        'ahi': {
            'ahi': 4.5,
            'severity': 'normal',
            'severity_zh': '正常',
            'apnea_count': 2,
            'hypopnea_count': 3,
            'total_events': 5,
            'recording_hours': 1.0,
            'events': []
        },
        'suggestions': {
            'overall_score': 85,
            'overall_assessment': '良好',
            'spo2': {
                'summary': '血氧水平良好',
                'recommendations': ['继续保持']
            },
            'ahi': {
                'summary': 'AHI正常',
                'recommendations': ['保持健康习惯']
            }
        }
    }
    
    report = generator.generate_summary(test_data)
    assert 'OxyLens' in report
    assert '血氧分析' in report
    assert 'AHI' in report
    
    print("  ✓ report_generator 模块正常")
    return True


def test_excel_exporter():
    """测试 excel_exporter 模块"""
    print("测试 excel_exporter...")
    
    from src.excel_exporter import ExcelExporter
    
    exporter = ExcelExporter()
    assert exporter is not None
    
    print("  ✓ excel_exporter 模块正常")
    return True


def test_chart_engine():
    """测试 chart_engine 模块"""
    print("测试 chart_engine...")
    
    from src.chart_engine import ChartEngine
    
    engine = ChartEngine()
    assert engine is not None
    
    print("  ✓ chart_engine 模块正常")
    return True


def test_main_module():
    """测试主模块"""
    print("测试主模块...")
    
    from src import OxyLensAnalyzer, analyze_file
    
    # 验证函数存在
    assert OxyLensAnalyzer is not None
    assert analyze_file is not None
    
    # 创建实例
    analyzer = OxyLensAnalyzer()
    assert analyzer is not None
    
    print("  ✓ 主模块正常")
    return True


def main():
    """运行所有测试"""
    print("=" * 60)
    print("OxyLens 单元测试")
    print("=" * 60)
    print()
    
    tests = [
        test_bin_parser,
        test_ahi_calculator,
        test_suggestions,
        test_report_generator,
        test_excel_exporter,
        test_chart_engine,
        test_main_module,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  ✗ 测试失败: {e}")
            failed += 1
    
    print()
    print("=" * 60)
    print(f"测试完成: {passed} 通过, {failed} 失败")
    print("=" * 60)
    
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
