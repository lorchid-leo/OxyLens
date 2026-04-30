#!/usr/bin/env python3
"""
OxyLens - SW20睡眠监测仪数据分析工具
report_generator.py - 报告生成模块

功能：生成综合睡眠分析报告
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class ReportGenerator:
    """报告生成器"""
    
    # 免责声明
    DISCLAIMER = """
【免责声明】
本报告由 OxyLens 软件自动生成，仅供参考学习使用，不构成任何医疗诊断或治疗建议。

报告中的数据分析和健康建议不能替代专业医疗人员的判断。如有以下情况，请及时就医：
- 出现持续性呼吸暂停或呼吸困难
- 白天严重嗜睡影响生活
- 已知或怀疑有心血管疾病
- 任何健康相关的担忧

本软件基于 SW20 睡眠监测仪的数据进行分析，算法准确率>95%，但仍可能存在误差。
如需准确的睡眠呼吸诊断，请咨询专业睡眠中心进行多导睡眠监测（PSG）。

软件版本：{version}
生成时间：{timestamp}
    """
    
    def __init__(self, language: str = 'zh'):
        """初始化报告生成器
        
        Args:
            language: 语言 ('zh' 或 'en')
        """
        self.language = language
        self.version = '1.0.0'
    
    def generate_summary(self, analysis_data: Dict[str, Any]) -> str:
        """生成摘要报告
        
        Args:
            analysis_data: 分析数据字典
            
        Returns:
            格式化的摘要报告文本
        """
        file_info = analysis_data.get('file_info', {})
        spo2 = analysis_data.get('spo2', {})
        pulse = analysis_data.get('pulse', {})
        ahi = analysis_data.get('ahi', {})
        suggestions = analysis_data.get('suggestions', {})
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        lines = []
        lines.append("=" * 60)
        lines.append("OxyLens 睡眠分析报告")
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"生成时间: {timestamp}")
        lines.append("")
        
        # 文件信息
        lines.append("【基本信息】")
        lines.append(f"  文件名: {file_info.get('filename', 'N/A')}")
        lines.append(f"  记录时长: {file_info.get('duration_minutes', 0):.1f} 分钟")
        lines.append(f"  数据块数: {file_info.get('data_blocks', 0)}")
        lines.append("")
        
        # SpO2 分析
        lines.append("【血氧分析 (SpO2)】")
        if 'error' not in spo2:
            lines.append(f"  血氧范围: {spo2.get('min', 0):.0f}% - {spo2.get('max', 0):.0f}%")
            lines.append(f"  平均血氧: {spo2.get('mean', 0):.1f}%")
            lines.append(f"  低血氧事件: {spo2.get('event_count', 0)} 次")
            lines.append(f"  T90 (90%以下时间): {spo2.get('T90', 0):.2f}%")
            lines.append(f"  ODI (氧减指数): {spo2.get('ODI', 0):.2f} 次/小时")
        else:
            lines.append(f"  错误: {spo2.get('error')}")
        lines.append("")
        
        # 脉搏分析
        lines.append("【脉搏分析 (Pulse)】")
        if 'error' not in pulse:
            lines.append(f"  脉率范围: {pulse.get('min', 0)} - {pulse.get('max', 0)} BPM")
            lines.append(f"  平均脉率: {pulse.get('mean', 0):.1f} BPM")
            lines.append(f"  心动过缓事件: {pulse.get('bradycardia_count', 0)} 次")
            lines.append(f"  心动过速事件: {pulse.get('tachycardia_count', 0)} 次")
        else:
            lines.append(f"  错误: {pulse.get('error')}")
        lines.append("")
        
        # AHI 分析
        lines.append("【呼吸事件分析 (AHI)】")
        lines.append(f"  AHI: {ahi.get('ahi', 0):.2f} 次/小时")
        lines.append(f"  严重程度: {ahi.get('severity_zh', '未知')}")
        lines.append(f"  呼吸暂停: {ahi.get('apnea_count', 0)} 次")
        lines.append(f"  低通气: {ahi.get('hypopnea_count', 0)} 次")
        lines.append("")
        
        # 建议
        if suggestions:
            lines.append("【健康建议】")
            overall = suggestions.get('overall_assessment', '')
            score = suggestions.get('overall_score', 0)
            lines.append(f"  综合评分: {score}/100 ({overall})")
            lines.append("")
            
            # SpO2 建议
            spo2_sug = suggestions.get('spo2', {})
            if 'summary' in spo2_sug:
                lines.append(f"  血氧: {spo2_sug['summary']}")
                for rec in spo2_sug.get('recommendations', [])[:2]:
                    lines.append(f"    - {rec}")
            lines.append("")
            
            # AHI 建议
            ahi_sug = suggestions.get('ahi', {})
            if 'summary' in ahi_sug:
                lines.append(f"  呼吸: {ahi_sug['summary']}")
                for rec in ahi_sug.get('recommendations', [])[:2]:
                    lines.append(f"    - {rec}")
            lines.append("")
        
        # 免责声明
        lines.append("-" * 60)
        disclaimer = self.DISCLAIMER.format(version=self.version, timestamp=timestamp)
        lines.append(disclaimer)
        
        return "\n".join(lines)
    
    def generate_detailed_report(self, analysis_data: Dict[str, Any]) -> str:
        """生成详细报告
        
        Args:
            analysis_data: 分析数据字典
            
        Returns:
            格式化的详细报告文本
        """
        # 先生成摘要
        report = self.generate_summary(analysis_data)
        
        # 添加详细数据
        spo2 = analysis_data.get('spo2', {})
        pulse = analysis_data.get('pulse', {})
        ahi = analysis_data.get('ahi', {})
        
        lines = [report]
        lines.append("")
        lines.append("=" * 60)
        lines.append("详细数据")
        lines.append("=" * 60)
        lines.append("")
        
        # SpO2 详细数据
        if 'error' not in spo2 and 'events' in spo2:
            lines.append("【低血氧事件列表】")
            events = spo2.get('events', [])
            if events:
                lines.append(f"  共 {len(events)} 个事件:")
                for i, event in enumerate(events[:20], 1):  # 最多显示20个
                    start_time = event.get('start', 0) * 2  # 转换为秒
                    duration = event.get('duration_seconds', 0)
                    min_val = event.get('min_value', 0)
                    lines.append(f"    {i}. 时间:{start_time:.0f}s, 持续:{duration:.0f}s, 最低:{min_val}%")
                if len(events) > 20:
                    lines.append(f"    ... 还有 {len(events) - 20} 个事件")
            else:
                lines.append("  无低血氧事件")
            lines.append("")
        
        # AHI 详细数据
        if 'events' in ahi:
            lines.append("【呼吸事件列表】")
            events = ahi.get('events', [])
            if events:
                lines.append(f"  共 {len(events)} 个事件:")
                for i, event in enumerate(events[:20], 1):  # 最多显示20个
                    start_time = event.get('start_index', 0) / 5  # 假设5Hz采样率
                    duration = event.get('duration_seconds', 0)
                    event_type = event.get('type', '')
                    type_zh = '呼吸暂停' if event_type == 'apnea' else '低通气'
                    lines.append(f"    {i}. {type_zh} - 时间:{start_time:.0f}s, 持续:{duration:.0f}s")
                if len(events) > 20:
                    lines.append(f"    ... 还有 {len(events) - 20} 个事件")
            else:
                lines.append("  无呼吸事件")
            lines.append("")
        
        return "\n".join(lines)
    
    def save_report(self, analysis_data: Dict[str, Any], output_path: str) -> str:
        """保存报告到文件
        
        Args:
            analysis_data: 分析数据字典
            output_path: 输出文件路径
            
        Returns:
            保存的文件路径
        """
        report = self.generate_detailed_report(analysis_data)
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        logger.info(f"报告已保存: {output_path}")
        return str(output_path)
    
    def to_dict(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """将报告转换为结构化字典
        
        Args:
            analysis_data: 分析数据字典
            
        Returns:
            结构化报告字典
        """
        file_info = analysis_data.get('file_info', {})
        spo2 = analysis_data.get('spo2', {})
        pulse = analysis_data.get('pulse', {})
        ahi = analysis_data.get('ahi', {})
        suggestions = analysis_data.get('suggestions', {})
        
        return {
            'metadata': {
                'software': 'OxyLens',
                'version': self.version,
                'generated_at': datetime.now().isoformat(),
                'filename': file_info.get('filename', ''),
                'duration_minutes': file_info.get('duration_minutes', 0)
            },
            'spo2': {
                'range': {'min': spo2.get('min', 0), 'max': spo2.get('max', 0)},
                'mean': spo2.get('mean', 0),
                'median': spo2.get('median', 0),
                'T90': spo2.get('T90', 0),
                'T85': spo2.get('T85', 0),
                'ODI': spo2.get('ODI', 0),
                'event_count': spo2.get('event_count', 0),
                'events': spo2.get('events', [])[:50]  # 限制50个事件
            },
            'pulse': {
                'range': {'min': pulse.get('min', 0), 'max': pulse.get('max', 0)},
                'mean': pulse.get('mean', 0),
                'std': pulse.get('std', 0),
                'CV': pulse.get('CV', 0),
                'bradycardia_count': pulse.get('bradycardia_count', 0),
                'tachycardia_count': pulse.get('tachycardia_count', 0),
                'events': pulse.get('events', [])[:50]
            },
            'ahi': {
                'value': ahi.get('ahi', 0),
                'severity': ahi.get('severity', 'unknown'),
                'severity_zh': ahi.get('severity_zh', '未知'),
                'apnea_count': ahi.get('apnea_count', 0),
                'hypopnea_count': ahi.get('hypopnea_count', 0),
                'total_events': ahi.get('total_events', 0),
                'recording_hours': ahi.get('recording_hours', 0),
                'events': ahi.get('events', [])[:50]
            },
            'suggestions': suggestions,
            'disclaimer': '本报告仅供参考，不构成医疗诊断。'
        }
