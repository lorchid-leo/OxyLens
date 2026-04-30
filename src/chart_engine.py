#!/usr/bin/env python3
"""
OxyLens - SW20睡眠监测仪数据分析工具
chart_engine.py - 图表引擎模块

功能：生成数据可视化图表（SpO2、脉搏、AHI事件时间线等）
"""

import logging
from typing import Dict, Any, Optional, Tuple, List
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)


class ChartEngine:
    """图表生成引擎"""
    
    def __init__(self):
        """初始化图表引擎"""
        self._matplotlib_available = self._check_matplotlib()
        self._style_config = {
            'figure.facecolor': '#1e1e1e',
            'axes.facecolor': '#2d2d2d',
            'axes.edgecolor': '#555555',
            'axes.labelcolor': '#cccccc',
            'axes.titlecolor': '#ffffff',
            'xtick.color': '#aaaaaa',
            'ytick.color': '#aaaaaa',
            'text.color': '#ffffff',
            'grid.color': '#444444',
            'grid.linestyle': '--',
            'grid.alpha': 0.5
        }
    
    def _check_matplotlib(self) -> bool:
        """检查matplotlib是否可用"""
        try:
            import matplotlib
            matplotlib.use('Agg')  # 无头模式
            import matplotlib.pyplot as plt
            import matplotlib.patches as mpatches
            return True
        except ImportError:
            logger.warning("matplotlib未安装，无法生成图表")
            return False
    
    def _apply_dark_style(self, plt) -> None:
        """应用深色主题"""
        for key, value in self._style_config.items():
            plt.rcParams[key] = value
    
    def generate_spo2_chart(
        self,
        spo2_data: Dict[str, Any],
        output_path: Optional[str] = None,
        width: int = 12,
        height: int = 6
    ) -> Optional[str]:
        """生成SpO2图表
        
        Args:
            spo2_data: SpO2分析数据
            output_path: 输出路径
            width: 图表宽度（英寸）
            height: 图表高度（英寸）
            
        Returns:
            图表文件路径
        """
        if not self._matplotlib_available:
            return None
        
        import matplotlib.pyplot as plt
        
        self._apply_dark_style(plt)
        
        data = spo2_data.get('data', np.array([]))
        if len(data) == 0:
            logger.warning("SpO2数据为空")
            return None
        
        # 创建图表
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(width, height), 
                                        gridspec_kw={'height_ratios': [3, 1]})
        
        # 时间轴（每样本2秒）
        time_axis = np.arange(len(data)) * 2 / 60  # 转换为分钟
        
        # 上图：SpO2波形
        ax1.plot(time_axis, data, color='#00BFFF', linewidth=0.8, label='SpO2')
        ax1.axhline(y=90, color='#FF6B6B', linestyle='--', linewidth=1, label='低血氧阈值 (90%)')
        ax1.axhline(y=85, color='#FF4444', linestyle='--', linewidth=1, label='严重低血氧 (85%)')
        
        # 标记低血氧事件
        events = spo2_data.get('events', [])
        for event in events[:20]:  # 最多标记20个
            start = event.get('start', 0) * 2 / 60
            end = event.get('end', 0) * 2 / 60
            ax1.axvspan(start, end, alpha=0.3, color='#FF6B6B')
        
        ax1.set_ylabel('SpO2 (%)')
        ax1.set_title('血氧饱和度 (SpO2) 分析', fontsize=14, fontweight='bold')
        ax1.legend(loc='lower right', fontsize=8)
        ax1.set_xlim(0, time_axis[-1] if len(time_axis) > 0 else 1)
        ax1.set_ylim(70, 100)
        ax1.grid(True, alpha=0.3)
        
        # 下图：统计信息
        ax2.axis('off')
        
        stats_text = f"""
平均血氧: {spo2_data.get('mean', 0):.1f}%  |  最低血氧: {spo2_data.get('min', 0):.0f}%  |  最高血氧: {spo2_data.get('max', 0):.0f}%
T90 (90%以下时间): {spo2_data.get('T90', 0):.2f}%  |  ODI: {spo2_data.get('ODI', 0):.2f} 次/小时  |  低血氧事件: {len(events)} 次
        """
        ax2.text(0.5, 0.5, stats_text, transform=ax2.transAxes,
                fontsize=10, verticalalignment='center', horizontalalignment='center',
                bbox=dict(boxstyle='round', facecolor='#3d3d3d', alpha=0.8))
        
        plt.tight_layout()
        
        # 保存图表
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            plt.savefig(output_path, dpi=150, bbox_inches='tight',
                       facecolor='#1e1e1e', edgecolor='none')
            plt.close()
            logger.info(f"SpO2图表已保存: {output_path}")
            return str(output_path)
        
        return None
    
    def generate_pulse_chart(
        self,
        pulse_data: Dict[str, Any],
        output_path: Optional[str] = None,
        width: int = 12,
        height: int = 6
    ) -> Optional[str]:
        """生成脉搏图表
        
        Args:
            pulse_data: 脉搏分析数据
            output_path: 输出路径
            width: 图表宽度（英寸）
            height: 图表高度（英寸）
            
        Returns:
            图表文件路径
        """
        if not self._matplotlib_available:
            return None
        
        import matplotlib.pyplot as plt
        
        self._apply_dark_style(plt)
        
        data = pulse_data.get('data', np.array([]))
        if len(data) == 0:
            return None
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(width, height),
                                        gridspec_kw={'height_ratios': [3, 1]})
        
        time_axis = np.arange(len(data)) * 2 / 60
        
        # 上图：脉搏波形
        ax1.plot(time_axis, data, color='#FF69B4', linewidth=0.8, label='脉率')
        ax1.axhline(y=50, color='#4169E1', linestyle='--', linewidth=1, label='心动过缓阈值 (50 BPM)')
        ax1.axhline(y=100, color='#FF4500', linestyle='--', linewidth=1, label='心动过速阈值 (100 BPM)')
        
        # 标记异常事件
        events = pulse_data.get('events', [])
        for event in events[:20]:
            start = event.get('start', 0) * 2 / 60
            end = event.get('end', 0) * 2 / 60
            color = '#4169E1' if event.get('type') == 'bradycardia' else '#FF4500'
            ax1.axvspan(start, end, alpha=0.3, color=color)
        
        ax1.set_ylabel('脉率 (BPM)')
        ax1.set_title('脉搏 (Pulse) 分析', fontsize=14, fontweight='bold')
        ax1.legend(loc='upper right', fontsize=8)
        ax1.set_xlim(0, time_axis[-1] if len(time_axis) > 0 else 1)
        ax1.grid(True, alpha=0.3)
        
        # 下图：统计信息
        ax2.axis('off')
        
        stats_text = f"""
平均脉率: {pulse_data.get('mean', 0):.1f} BPM  |  最低: {pulse_data.get('min', 0)} BPM  |  最高: {pulse_data.get('max', 0)} BPM
心动过缓事件: {pulse_data.get('bradycardia_count', 0)} 次  |  心动过速事件: {pulse_data.get('tachycardia_count', 0)} 次
        """
        ax2.text(0.5, 0.5, stats_text, transform=ax2.transAxes,
                fontsize=10, verticalalignment='center', horizontalalignment='center',
                bbox=dict(boxstyle='round', facecolor='#3d3d3d', alpha=0.8))
        
        plt.tight_layout()
        
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            plt.savefig(output_path, dpi=150, bbox_inches='tight',
                       facecolor='#1e1e1e', edgecolor='none')
            plt.close()
            return str(output_path)
        
        return None
    
    def generate_ahi_timeline(
        self,
        ahi_data: Dict[str, Any],
        output_path: Optional[str] = None,
        width: int = 12,
        height: int = 5
    ) -> Optional[str]:
        """生成AHI事件时间线图表
        
        Args:
            ahi_data: AHI分析数据
            output_path: 输出路径
            width: 图表宽度（英寸）
            height: 图表高度（英寸）
            
        Returns:
            图表文件路径
        """
        if not self._matplotlib_available:
            return None
        
        import matplotlib.pyplot as plt
        
        self._apply_dark_style(plt)
        
        events = ahi_data.get('events', [])
        if len(events) == 0:
            logger.info("无呼吸事件，跳过时间线图表")
            return None
        
        fig, ax = plt.subplots(figsize=(width, height))
        
        # 创建时间线
        apnea_events = [e for e in events if e.get('type') == 'apnea']
        hypopnea_events = [e for e in events if e.get('type') == 'hypopnea']
        
        # 计算事件位置
        y_apnea = 1
        y_hypopnea = 0.5
        
        for event in apnea_events:
            start = event.get('start_index', 0) / 5 / 60  # 转换为分钟
            duration = event.get('duration_seconds', 0) / 60
            ax.barh(y_apnea, duration, left=start, height=0.3, 
                   color='#FF4444', alpha=0.7, edgecolor='#FF6666')
        
        for event in hypopnea_events:
            start = event.get('start_index', 0) / 5 / 60
            duration = event.get('duration_seconds', 0) / 60
            ax.barh(y_hypopnea, duration, left=start, height=0.3,
                   color='#FFA500', alpha=0.7, edgecolor='#FFB733')
        
        # 设置坐标轴
        ax.set_yticks([0.5, 1])
        ax.set_yticklabels(['低通气', '呼吸暂停'])
        ax.set_xlabel('时间 (分钟)')
        ax.set_title(f'呼吸事件时间线 (AHI: {ahi_data.get("ahi", 0):.2f} 次/小时)', 
                    fontsize=14, fontweight='bold')
        ax.set_xlim(0, max(e.get('start_index', 0) / 5 / 60 for e in events) * 1.05 if events else 10)
        ax.grid(True, axis='x', alpha=0.3)
        
        # 图例
        apnea_patch = plt.Rectangle((0, 0), 1, 1, facecolor='#FF4444', alpha=0.7)
        hypopnea_patch = plt.Rectangle((0, 0), 1, 1, facecolor='#FFA500', alpha=0.7)
        ax.legend([apnea_patch, hypopnea_patch], ['呼吸暂停', '低通气'], loc='upper right')
        
        plt.tight_layout()
        
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            plt.savefig(output_path, dpi=150, bbox_inches='tight',
                       facecolor='#1e1e1e', edgecolor='none')
            plt.close()
            return str(output_path)
        
        return None
    
    def generate_comprehensive_chart(
        self,
        spo2_data: Dict[str, Any],
        pulse_data: Dict[str, Any],
        ahi_data: Dict[str, Any],
        output_path: Optional[str] = None
    ) -> Optional[str]:
        """生成综合分析图表
        
        Args:
            spo2_data: SpO2分析数据
            pulse_data: 脉搏分析数据
            ahi_data: AHI分析数据
            output_path: 输出路径
            
        Returns:
            图表文件路径
        """
        if not self._matplotlib_available:
            return None
        
        import matplotlib.pyplot as plt
        
        self._apply_dark_style(plt)
        
        fig = plt.figure(figsize=(14, 10))
        
        # 创建子图布局
        gs = fig.add_gridspec(3, 2, height_ratios=[2, 2, 1], hspace=0.3, wspace=0.3)
        
        # SpO2图表
        ax1 = fig.add_subplot(gs[0, :])
        spo2_raw = spo2_data.get('data', np.array([]))
        if len(spo2_raw) > 0:
            time_axis = np.arange(len(spo2_raw)) * 2 / 60
            ax1.plot(time_axis, spo2_raw, color='#00BFFF', linewidth=0.5, label='SpO2')
            ax1.axhline(y=90, color='#FF6B6B', linestyle='--', linewidth=1, alpha=0.7)
            ax1.fill_between(time_axis, spo2_raw, 90, where=(spo2_raw < 90), 
                            alpha=0.3, color='#FF6B6B', label='低血氧区域')
            ax1.set_ylabel('SpO2 (%)')
            ax1.set_xlim(0, time_axis[-1])
            ax1.set_ylim(70, 100)
            ax1.legend(loc='lower right', fontsize=8)
            ax1.set_title('血氧饱和度 (SpO2)', fontsize=12, fontweight='bold')
            ax1.grid(True, alpha=0.3)
        
        # 脉搏图表
        ax2 = fig.add_subplot(gs[1, :])
        pulse_raw = pulse_data.get('data', np.array([]))
        if len(pulse_raw) > 0:
            time_axis = np.arange(len(pulse_raw)) * 2 / 60
            ax2.plot(time_axis, pulse_raw, color='#FF69B4', linewidth=0.5, label='脉率')
            ax2.axhline(y=50, color='#4169E1', linestyle='--', linewidth=1, alpha=0.7)
            ax2.axhline(y=100, color='#FF4500', linestyle='--', linewidth=1, alpha=0.7)
            ax2.set_ylabel('脉率 (BPM)')
            ax2.set_xlabel('时间 (分钟)')
            ax2.set_xlim(0, time_axis[-1])
            ax2.legend(loc='upper right', fontsize=8)
            ax2.set_title('脉搏 (Pulse)', fontsize=12, fontweight='bold')
            ax2.grid(True, alpha=0.3)
        
        # 统计信息面板
        ax3 = fig.add_subplot(gs[2, :])
        ax3.axis('off')
        
        # 格式化统计信息
        summary_text = f"""
╔══════════════════════════════════════════════════════════════════════════════════════════════════╗
║                                        睡眠分析摘要                                                ║
╠══════════════════════════════════════════════════════════════════════════════════════════════════╣
║  血氧 (SpO2)          │  脉搏 (Pulse)           │  呼吸事件 (AHI)                                ║
║  平均: {spo2_data.get('mean', 0):.1f}%          │  平均: {pulse_data.get('mean', 0):.1f} BPM     │  AHI: {ahi_data.get('ahi', 0):.2f} 次/小时                   ║
║  最低: {spo2_data.get('min', 0):.0f}%            │  范围: {pulse_data.get('min', 0)}-{pulse_data.get('max', 0)} BPM       │  严重程度: {ahi_data.get('severity_zh', '未知')}                            ║
║  T90: {spo2_data.get('T90', 0):.2f}%            │  心动过缓: {pulse_data.get('bradycardia_count', 0)} 次        │  呼吸暂停: {ahi_data.get('apnea_count', 0)} 次                          ║
║  ODI: {spo2_data.get('ODI', 0):.2f} 次/时        │  心动过速: {pulse_data.get('tachycardia_count', 0)} 次        │  低通气: {ahi_data.get('hypopnea_count', 0)} 次                          ║
╚══════════════════════════════════════════════════════════════════════════════════════════════════╝
        """
        
        ax3.text(0.5, 0.5, summary_text, transform=ax3.transAxes,
                fontsize=9, verticalalignment='center', horizontalalignment='center',
                family='monospace',
                bbox=dict(boxstyle='round', facecolor='#2d2d2d', alpha=0.9, edgecolor='#555555'))
        
        fig.suptitle('OxyLens 睡眠数据分析报告', fontsize=16, fontweight='bold', y=0.98)
        
        plt.tight_layout()
        
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            plt.savefig(output_path, dpi=150, bbox_inches='tight',
                       facecolor='#1e1e1e', edgecolor='none')
            plt.close()
            logger.info(f"综合图表已保存: {output_path}")
            return str(output_path)
        
        return None
    
    def get_chart_image(
        self,
        chart_type: str,
        data: Dict[str, Any]
    ) -> Optional[bytes]:
        """获取图表图像数据（用于QML显示）
        
        Args:
            chart_type: 图表类型 ('spo2', 'pulse', 'ahi')
            data: 图表数据
            
        Returns:
            PNG格式的图像数据
        """
        if not self._matplotlib_available:
            return None
        
        import matplotlib.pyplot as plt
        import io
        
        self._apply_dark_style(plt)
        
        buffer = io.BytesIO()
        
        if chart_type == 'spo2':
            self._plot_spo2_simple(data, buffer)
        elif chart_type == 'pulse':
            self._plot_pulse_simple(data, buffer)
        elif chart_type == 'ahi':
            self._plot_ahi_simple(data, buffer)
        
        buffer.seek(0)
        return buffer.read()
    
    def _plot_spo2_simple(self, data: Dict[str, Any], buffer) -> None:
        """绘制简单的SpO2图表"""
        import matplotlib.pyplot as plt
        
        fig, ax = plt.subplots(figsize=(10, 4))
        
        raw_data = data.get('data', np.array([]))
        if len(raw_data) > 0:
            time_axis = np.arange(len(raw_data)) * 2 / 60
            ax.plot(time_axis, raw_data, color='#00BFFF', linewidth=0.8)
            ax.axhline(y=90, color='#FF6B6B', linestyle='--', linewidth=1, alpha=0.7)
            ax.fill_between(time_axis, raw_data, 90, where=(raw_data < 90),
                           alpha=0.3, color='#FF6B6B')
            ax.set_ylabel('SpO2 (%)')
            ax.set_xlabel('时间 (分钟)')
            ax.set_xlim(0, time_axis[-1])
            ax.set_ylim(70, 100)
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight',
                   facecolor='#1e1e1e', edgecolor='none')
        plt.close()
    
    def _plot_pulse_simple(self, data: Dict[str, Any], buffer) -> None:
        """绘制简单的脉搏图表"""
        import matplotlib.pyplot as plt
        
        fig, ax = plt.subplots(figsize=(10, 4))
        
        raw_data = data.get('data', np.array([]))
        if len(raw_data) > 0:
            time_axis = np.arange(len(raw_data)) * 2 / 60
            ax.plot(time_axis, raw_data, color='#FF69B4', linewidth=0.8)
            ax.axhline(y=50, color='#4169E1', linestyle='--', linewidth=1, alpha=0.7)
            ax.axhline(y=100, color='#FF4500', linestyle='--', linewidth=1, alpha=0.7)
            ax.set_ylabel('脉率 (BPM)')
            ax.set_xlabel('时间 (分钟)')
            ax.set_xlim(0, time_axis[-1])
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight',
                   facecolor='#1e1e1e', edgecolor='none')
        plt.close()
    
    def _plot_ahi_simple(self, data: Dict[str, Any], buffer) -> None:
        """绘制简单的AHI图表"""
        import matplotlib.pyplot as plt
        
        fig, ax = plt.subplots(figsize=(10, 4))
        
        events = data.get('events', [])
        ahi = data.get('ahi', 0)
        severity = data.get('severity_zh', '未知')
        
        # 绘制AHI条形图
        categories = ['呼吸暂停', '低通气']
        counts = [data.get('apnea_count', 0), data.get('hypopnea_count', 0)]
        colors = ['#FF4444', '#FFA500']
        
        bars = ax.bar(categories, counts, color=colors, alpha=0.8, edgecolor='white')
        
        # 添加数值标签
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(count)}',
                   ha='center', va='bottom', fontsize=14, fontweight='bold')
        
        ax.set_ylabel('事件次数')
        ax.set_title(f'AHI: {ahi:.2f} 次/小时 ({severity})', fontsize=14, fontweight='bold')
        ax.grid(True, axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight',
                   facecolor='#1e1e1e', edgecolor='none')
        plt.close()
