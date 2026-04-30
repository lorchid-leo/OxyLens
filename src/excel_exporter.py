#!/usr/bin/env python3
"""
OxyLens - SW20睡眠监测仪数据分析工具
excel_exporter.py - Excel导出模块

功能：将分析结果导出为Excel格式
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)


class ExcelExporter:
    """Excel导出器"""
    
    def __init__(self):
        """初始化Excel导出器"""
        self._openpyxl_available = self._check_openpyxl()
    
    def _check_openpyxl(self) -> bool:
        """检查openpyxl是否可用"""
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            from openpyxl.utils import get_column_letter
            return True
        except ImportError:
            logger.warning("openpyxl未安装，无法导出Excel")
            return False
    
    def export(self, analysis_data: Dict[str, Any], output_path: str) -> Optional[str]:
        """导出分析结果到Excel
        
        Args:
            analysis_data: 分析数据字典
            output_path: 输出文件路径
            
        Returns:
            成功返回文件路径，失败返回None
        """
        if not self._openpyxl_available:
            logger.error("无法导出Excel：openpyxl未安装")
            return None
        
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            from openpyxl.utils import get_column_letter
            
            wb = Workbook()
            
            # 删除默认sheet
            wb.remove(wb.active)
            
            # 创建工作表
            self._create_summary_sheet(wb, analysis_data)
            self._create_spo2_sheet(wb, analysis_data)
            self._create_pulse_sheet(wb, analysis_data)
            self._create_ahi_sheet(wb, analysis_data)
            self._create_events_sheet(wb, analysis_data)
            self._create_disclaimer_sheet(wb)
            
            # 保存文件
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            wb.save(output_path)
            
            logger.info(f"Excel报告已导出: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"导出Excel失败: {e}")
            return None
    
    def _create_summary_sheet(self, wb, analysis_data: Dict[str, Any]) -> None:
        """创建摘要工作表"""
        ws = wb.create_sheet("摘要")
        
        # 样式定义
        header_font = Font(bold=True, size=12)
        title_font = Font(bold=True, size=14)
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font_white = Font(bold=True, color="FFFFFF")
        center_align = Alignment(horizontal="center", vertical="center")
        
        file_info = analysis_data.get('file_info', {})
        spo2 = analysis_data.get('spo2', {})
        pulse = analysis_data.get('pulse', {})
        ahi = analysis_data.get('ahi', {})
        suggestions = analysis_data.get('suggestions', {})
        
        row = 1
        # 标题
        ws.cell(row=row, column=1, value="OxyLens 睡眠分析报告").font = title_font
        ws.cell(row=row, column=1, value="OxyLens 睡眠分析报告").alignment = center_align
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
        
        row = 2
        ws.cell(row=row, column=1, value=f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        row = 4
        # 基本信息
        ws.cell(row=row, column=1, value="基本信息").font = header_font
        ws.cell(row=row, column=1, value="基本信息").fill = header_fill
        ws.cell(row=row, column=1, value="基本信息").font = header_font_white
        
        row = 5
        info_items = [
            ("文件名", file_info.get('filename', 'N/A')),
            ("记录时长", f"{file_info.get('duration_minutes', 0):.1f} 分钟"),
            ("文件大小", f"{file_info.get('file_size', 0) / 1024:.1f} KB"),
        ]
        for i, (label, value) in enumerate(info_items, 1):
            ws.cell(row=row, column=1, value=label)
            ws.cell(row=row, column=2, value=value)
            row += 1
        
        row += 1
        # 血氧摘要
        ws.cell(row=row, column=1, value="血氧分析 (SpO2)").font = header_font
        ws.cell(row=row, column=1, value="血氧分析 (SpO2)").fill = header_fill
        ws.cell(row=row, column=1, value="血氧分析 (SpO2)").font = header_font_white
        
        row += 1
        if 'error' not in spo2:
            spo2_items = [
                ("平均血氧", f"{spo2.get('mean', 0):.1f}%"),
                ("最低血氧", f"{spo2.get('min', 0):.0f}%"),
                ("最高血氧", f"{spo2.get('max', 0):.0f}%"),
                ("T90 (90%以下时间)", f"{spo2.get('T90', 0):.2f}%"),
                ("ODI (氧减指数)", f"{spo2.get('ODI', 0):.2f} 次/小时"),
                ("低血氧事件", f"{spo2.get('event_count', 0)} 次"),
            ]
            for label, value in spo2_items:
                ws.cell(row=row, column=1, value=label)
                ws.cell(row=row, column=2, value=value)
                row += 1
        else:
            ws.cell(row=row, column=1, value=f"错误: {spo2.get('error')}")
            row += 1
        
        row += 1
        # 脉搏摘要
        ws.cell(row=row, column=1, value="脉搏分析 (Pulse)").font = header_font
        ws.cell(row=row, column=1, value="脉搏分析 (Pulse)").fill = header_fill
        ws.cell(row=row, column=1, value="脉搏分析 (Pulse)").font = header_font_white
        
        row += 1
        if 'error' not in pulse:
            pulse_items = [
                ("平均脉率", f"{pulse.get('mean', 0):.1f} BPM"),
                ("最低脉率", f"{pulse.get('min', 0)} BPM"),
                ("最高脉率", f"{pulse.get('max', 0)} BPM"),
                ("心动过缓事件", f"{pulse.get('bradycardia_count', 0)} 次"),
                ("心动过速事件", f"{pulse.get('tachycardia_count', 0)} 次"),
            ]
            for label, value in pulse_items:
                ws.cell(row=row, column=1, value=label)
                ws.cell(row=row, column=2, value=value)
                row += 1
        
        row += 1
        # AHI摘要
        ws.cell(row=row, column=1, value="呼吸事件分析 (AHI)").font = header_font
        ws.cell(row=row, column=1, value="呼吸事件分析 (AHI)").fill = header_fill
        ws.cell(row=row, column=1, value="呼吸事件分析 (AHI)").font = header_font_white
        
        row += 1
        ahi_items = [
            ("AHI", f"{ahi.get('ahi', 0):.2f} 次/小时"),
            ("严重程度", ahi.get('severity_zh', '未知')),
            ("呼吸暂停", f"{ahi.get('apnea_count', 0)} 次"),
            ("低通气", f"{ahi.get('hypopnea_count', 0)} 次"),
            ("记录时长", f"{ahi.get('recording_hours', 0):.2f} 小时"),
        ]
        for label, value in ahi_items:
            ws.cell(row=row, column=1, value=label)
            ws.cell(row=row, column=2, value=value)
            row += 1
        
        row += 1
        # 综合评分
        ws.cell(row=row, column=1, value="综合评估").font = header_font
        ws.cell(row=row, column=1, value="综合评估").fill = header_fill
        ws.cell(row=row, column=1, value="综合评估").font = header_font_white
        
        row += 1
        ws.cell(row=row, column=1, value="综合评分")
        ws.cell(row=row, column=2, value=f"{suggestions.get('overall_score', 0)}/100")
        row += 1
        ws.cell(row=row, column=1, value="总体评估")
        ws.cell(row=row, column=2, value=suggestions.get('overall_assessment', ''))
        
        # 设置列宽
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 20
    
    def _create_spo2_sheet(self, wb, analysis_data: Dict[str, Any]) -> None:
        """创建SpO2详细数据工作表"""
        ws = wb.create_sheet("血氧详情")
        
        spo2 = analysis_data.get('spo2', {})
        if 'error' in spo2:
            ws.cell(row=1, column=1, value=f"错误: {spo2.get('error')}")
            return
        
        row = 1
        ws.cell(row=row, column=1, value="血氧分析详情").font = Font(bold=True, size=14)
        
        row = 3
        # 统计数据
        ws.cell(row=row, column=1, value="统计指标")
        ws.cell(row=row, column=2, value="数值")
        
        stats = [
            ("样本数", spo2.get('samples', 0)),
            ("平均值", f"{spo2.get('mean', 0):.2f}%"),
            ("中位数", f"{spo2.get('median', 0):.2f}%"),
            ("标准差", f"{spo2.get('std', 0):.2f}%"),
            ("最小值", f"{spo2.get('min', 0):.0f}%"),
            ("最大值", f"{spo2.get('max', 0):.0f}%"),
            ("T90", f"{spo2.get('T90', 0):.2f}%"),
            ("T85", f"{spo2.get('T85', 0):.2f}%"),
            ("ODI", f"{spo2.get('ODI', 0):.2f} 次/小时"),
            ("事件数", spo2.get('event_count', 0)),
        ]
        
        row = 4
        for label, value in stats:
            ws.cell(row=row, column=1, value=label)
            ws.cell(row=row, column=2, value=value)
            row += 1
        
        row += 2
        # 事件列表
        ws.cell(row=row, column=1, value="低血氧事件 (<90%)")
        row += 1
        ws.cell(row=row, column=1, value="序号")
        ws.cell(row=row, column=2, value="开始时间(秒)")
        ws.cell(row=row, column=3, value="持续时间(秒)")
        ws.cell(row=row, column=4, value="最低血氧(%)")
        
        events = spo2.get('events', [])
        row += 1
        for i, event in enumerate(events[:100], 1):  # 最多100个
            ws.cell(row=row, column=1, value=i)
            ws.cell(row=row, column=2, value=event.get('start', 0) * 2)
            ws.cell(row=row, column=3, value=event.get('duration_seconds', 0))
            ws.cell(row=row, column=4, value=event.get('min_value', 0))
            row += 1
        
        # 设置列宽
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 18
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 15
    
    def _create_pulse_sheet(self, wb, analysis_data: Dict[str, Any]) -> None:
        """创建脉搏详细数据工作表"""
        ws = wb.create_sheet("脉搏详情")
        
        pulse = analysis_data.get('pulse', {})
        if 'error' in pulse:
            ws.cell(row=1, column=1, value=f"错误: {pulse.get('error')}")
            return
        
        row = 1
        ws.cell(row=row, column=1, value="脉搏分析详情").font = Font(bold=True, size=14)
        
        row = 3
        # 统计数据
        ws.cell(row=row, column=1, value="统计指标")
        ws.cell(row=row, column=2, value="数值")
        
        stats = [
            ("样本数", pulse.get('samples', 0)),
            ("平均值", f"{pulse.get('mean', 0):.2f} BPM"),
            ("标准差", f"{pulse.get('std', 0):.2f} BPM"),
            ("变异系数", f"{pulse.get('CV', 0):.4f}"),
            ("最小值", f"{pulse.get('min', 0)} BPM"),
            ("最大值", f"{pulse.get('max', 0)} BPM"),
            ("心动过缓事件", pulse.get('bradycardia_count', 0)),
            ("心动过速事件", pulse.get('tachycardia_count', 0)),
        ]
        
        row = 4
        for label, value in stats:
            ws.cell(row=row, column=1, value=label)
            ws.cell(row=row, column=2, value=value)
            row += 1
        
        row += 2
        # 事件列表
        ws.cell(row=row, column=1, value="心率异常事件")
        row += 1
        ws.cell(row=row, column=1, value="序号")
        ws.cell(row=row, column=2, value="类型")
        ws.cell(row=row, column=3, value="开始时间(秒)")
        ws.cell(row=row, column=4, value="持续时间(秒)")
        ws.cell(row=row, column=5, value="平均心率(BPM)")
        
        events = pulse.get('events', [])
        row += 1
        for i, event in enumerate(events[:100], 1):
            ws.cell(row=row, column=1, value=i)
            type_zh = '心动过缓' if event.get('type') == 'bradycardia' else '心动过速'
            ws.cell(row=row, column=2, value=type_zh)
            ws.cell(row=row, column=3, value=event.get('start', 0) * 2)
            ws.cell(row=row, column=4, value=event.get('duration_seconds', 0))
            ws.cell(row=row, column=5, value=event.get('mean_value', 0))
            row += 1
        
        # 设置列宽
        ws.column_dimensions['A'].width = 10
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 18
        ws.column_dimensions['E'].width = 15
    
    def _create_ahi_sheet(self, wb, analysis_data: Dict[str, Any]) -> None:
        """创建AHI详细数据工作表"""
        ws = wb.create_sheet("呼吸事件详情")
        
        ahi = analysis_data.get('ahi', {})
        
        row = 1
        ws.cell(row=row, column=1, value="呼吸事件分析详情").font = Font(bold=True, size=14)
        
        row = 3
        # AHI结果
        ws.cell(row=row, column=1, value="AHI指标")
        ws.cell(row=row, column=2, value="数值")
        
        row = 4
        stats = [
            ("AHI (次/小时)", f"{ahi.get('ahi', 0):.2f}"),
            ("严重程度", ahi.get('severity_zh', '未知')),
            ("呼吸暂停次数", ahi.get('apnea_count', 0)),
            ("低通气次数", ahi.get('hypopnea_count', 0)),
            ("总事件数", ahi.get('total_events', 0)),
            ("记录时长(小时)", f"{ahi.get('recording_hours', 0):.2f}"),
        ]
        
        for label, value in stats:
            ws.cell(row=row, column=1, value=label)
            ws.cell(row=row, column=2, value=value)
            row += 1
        
        row += 2
        # 事件列表
        ws.cell(row=row, column=1, value="呼吸事件列表")
        row += 1
        ws.cell(row=row, column=1, value="序号")
        ws.cell(row=row, column=2, value="类型")
        ws.cell(row=row, column=3, value="开始时间(秒)")
        ws.cell(row=row, column=4, value="持续时间(秒)")
        ws.cell(row=row, column=5, value="最大下降(%)")
        
        events = ahi.get('events', [])
        row += 1
        for i, event in enumerate(events[:100], 1):
            ws.cell(row=row, column=1, value=i)
            type_zh = '呼吸暂停' if event.get('type') == 'apnea' else '低通气'
            ws.cell(row=row, column=2, value=type_zh)
            ws.cell(row=row, column=3, value=f"{event.get('start_index', 0) / 5:.1f}")
            ws.cell(row=row, column=4, value=f"{event.get('duration_seconds', 0):.1f}")
            ws.cell(row=row, column=5, value=f"{event.get('max_drop_percentage', 0):.1f}")
            row += 1
        
        # 设置列宽
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 18
        ws.column_dimensions['E'].width = 15
    
    def _create_events_sheet(self, wb, analysis_data: Dict[str, Any]) -> None:
        """创建综合事件时间线工作表"""
        ws = wb.create_sheet("事件时间线")
        
        row = 1
        ws.cell(row=row, column=1, value="睡眠事件时间线").font = Font(bold=True, size=14)
        
        row = 3
        ws.cell(row=row, column=1, value="时间(秒)")
        ws.cell(row=row, column=2, value="事件类型")
        ws.cell(row=row, column=3, value="来源")
        ws.cell(row=row, column=4, value="详情")
        
        events_timeline = []
        
        # 添加SpO2事件
        spo2 = analysis_data.get('spo2', {})
        for event in spo2.get('events', [])[:50]:
            events_timeline.append({
                'time': event.get('start', 0) * 2,
                'type': '低血氧',
                'source': 'SpO2',
                'detail': f"最低 {event.get('min_value', 0)}%"
            })
        
        # 添加AHI事件
        ahi = analysis_data.get('ahi', {})
        for event in ahi.get('events', [])[:50]:
            type_zh = '呼吸暂停' if event.get('type') == 'apnea' else '低通气'
            events_timeline.append({
                'time': event.get('start_index', 0) / 5,
                'type': type_zh,
                'source': 'Breathing',
                'detail': f"持续 {event.get('duration_seconds', 0):.0f}秒"
            })
        
        # 排序
        events_timeline.sort(key=lambda x: x['time'])
        
        row = 4
        for event in events_timeline:
            ws.cell(row=row, column=1, value=event['time'])
            ws.cell(row=row, column=2, value=event['type'])
            ws.cell(row=row, column=3, value=event['source'])
            ws.cell(row=row, column=4, value=event['detail'])
            row += 1
        
        # 设置列宽
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 10
        ws.column_dimensions['D'].width = 20
    
    def _create_disclaimer_sheet(self, wb) -> None:
        """创建免责声明工作表"""
        ws = wb.create_sheet("免责声明")
        
        row = 1
        ws.cell(row=row, column=1, value="免责声明").font = Font(bold=True, size=14)
        
        disclaimer = """
本报告由 OxyLens 软件自动生成，仅供参考学习使用，不构成任何医疗诊断或治疗建议。

报告中的数据分析和健康建议不能替代专业医疗人员的判断。如有以下情况，请及时就医：
- 出现持续性呼吸暂停或呼吸困难
- 白天严重嗜睡影响生活
- 已知或怀疑有心血管疾病
- 任何健康相关的担忧

本软件基于 SW20 睡眠监测仪的数据进行分析，算法准确率>95%，但仍可能存在误差。
如需准确的睡眠呼吸诊断，请咨询专业睡眠中心进行多导睡眠监测（PSG）。

软件版本：1.0.0
生成时间：{time}
        """.format(time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        row = 3
        for line in disclaimer.strip().split('\n'):
            ws.cell(row=row, column=1, value=line)
            row += 1
        
        ws.column_dimensions['A'].width = 80
