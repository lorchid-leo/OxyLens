#!/usr/bin/env python3
"""
OxyLens - SW20睡眠监测仪数据分析工具
bin_parser.py - SW20 .bin 文件解析器

功能：从 .bin 文件中提取各通道数据
基于官方Spo2.raw和.bin文件逆向工程
"""

import struct
import numpy as np
import logging
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

# 配置日志
logger = logging.getLogger(__name__)


@dataclass
class ChannelConfig:
    """通道配置数据类"""
    sample_rate: float  # Hz
    samples_per_block: int
    data_offset: int
    bytes_per_sample: int
    digi_min: int
    digi_max: int
    unit: str


@dataclass
class ChannelData:
    """通道数据数据类"""
    channel: str
    sample_rate: float
    unit: str
    samples: int
    duration_seconds: float
    duration_minutes: float
    data: np.ndarray
    min_val: float
    max_val: float
    mean: float
    median: float
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'channel': self.channel,
            'sample_rate': self.sample_rate,
            'unit': self.unit,
            'samples': self.samples,
            'duration_seconds': self.duration_seconds,
            'duration_minutes': self.duration_minutes,
            'min': self.min_val,
            'max': self.max_val,
            'mean': self.mean,
            'median': self.median
        }


@dataclass
class SpO2Event:
    """SpO2事件数据类"""
    start_index: int
    end_index: int
    duration_samples: int
    duration_seconds: float
    min_value: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'start': self.start_index,
            'end': self.end_index,
            'duration_samples': self.duration_samples,
            'duration_seconds': self.duration_seconds,
            'min_value': self.min_value
        }


@dataclass 
class PulseEvent:
    """脉搏事件数据类"""
    start_index: int
    end_index: int
    duration_samples: int
    duration_seconds: float
    event_type: str  # 'bradycardia' (心动过缓) 或 'tachycardia' (心动过速)
    mean_value: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'start': self.start_index,
            'end': self.end_index,
            'duration_samples': self.duration_samples,
            'duration_seconds': self.duration_seconds,
            'type': self.event_type,
            'mean_value': self.mean_value
        }


class SW20BinParser:
    """SW20睡眠监测仪 .bin 文件解析器"""
    
    # 块结构常量
    BLOCK_SIZE = 512
    DATA_START_BLOCK = 12  # 数据从第12块开始
    
    # 通道配置（基于官方数据验证）
    CHANNEL_CONFIG = {
        'SpO2': ChannelConfig(
            sample_rate=0.5,  # Hz (每2秒1样本)
            samples_per_block=1,
            data_offset=106,
            bytes_per_sample=2,
            digi_min=84,
            digi_max=100,
            unit='%'
        ),
        'Pulse': ChannelConfig(
            sample_rate=0.5,  # Hz (每2秒1样本)
            samples_per_block=1,
            data_offset=104,
            bytes_per_sample=2,
            digi_min=40,
            digi_max=250,
            unit='BPM'
        ),
        'Breathing': ChannelConfig(
            sample_rate=5,  # Hz (每块10样本)
            samples_per_block=10,
            data_offset=160,
            bytes_per_sample=2,
            digi_min=0,
            digi_max=127,
            unit='raw'
        ),
        'Channel460': ChannelConfig(
            sample_rate=5,  # Hz (每块10样本)
            samples_per_block=10,
            data_offset=460,
            bytes_per_sample=2,
            digi_min=0,
            digi_max=127,
            unit='raw'
        )
    }
    
    def __init__(self, bin_file_path: str):
        """初始化解析器
        
        Args:
            bin_file_path: .bin 文件路径
        """
        self.bin_file_path = Path(bin_file_path)
        self.bin_data: Optional[bytes] = None
        self.num_blocks: int = 0
        self.block_duration: float = 2.0  # 秒/块
        self._file_info: Optional[Dict[str, Any]] = None
        
        self._load_file()
    
    def _load_file(self) -> None:
        """加载 .bin 文件"""
        try:
            with open(self.bin_file_path, 'rb') as f:
                self.bin_data = f.read()
            
            self.num_blocks = len(self.bin_data) // self.BLOCK_SIZE
            logger.info(f"已加载 .bin 文件: {self.bin_file_path.name}")
            logger.info(f"文件大小: {len(self.bin_data)} bytes")
            logger.info(f"块数: {self.num_blocks}")
            logger.info(f"数据块: {self.num_blocks - self.DATA_START_BLOCK} 块")
            logger.info(f"记录时长: {self.duration_minutes:.2f} 分钟")
        except FileNotFoundError:
            logger.error(f"文件不存在: {self.bin_file_path}")
            raise
        except Exception as e:
            logger.error(f"加载文件失败: {e}")
            raise
    
    @property
    def duration_minutes(self) -> float:
        """获取记录时长（分钟）"""
        return (self.num_blocks - self.DATA_START_BLOCK) * self.block_duration / 60
    
    def _read_uint16_le(self, offset: int) -> Optional[int]:
        """读取小端序uint16
        
        Args:
            offset: 字节偏移
            
        Returns:
            读取的uint16值，失败返回None
        """
        if offset + 2 > len(self.bin_data):
            return None
        return int.from_bytes(self.bin_data[offset:offset+2], 'little')
    
    def _extract_raw_channel(
        self, 
        offset: int, 
        samples_per_block: int, 
        skip_invalid: bool = True,
        min_valid: Optional[int] = None, 
        max_valid: Optional[int] = None,
        start_block: Optional[int] = None, 
        end_block: Optional[int] = None
    ) -> np.ndarray:
        """提取原始通道数据（过滤无效值）
        
        Args:
            offset: 数据起始偏移（块内）
            samples_per_block: 每块样本数
            skip_invalid: 是否跳过无效值
            min_valid: 有效最小值
            max_valid: 有效最大值
            start_block: 起始块号
            end_block: 结束块号
            
        Returns:
            numpy array: 提取的数据
        """
        all_data = []
        
        if start_block is None:
            start_block = self.DATA_START_BLOCK
        if end_block is None:
            end_block = self.num_blocks
        
        for block_idx in range(start_block, end_block):
            block_offset = block_idx * self.BLOCK_SIZE
            
            for i in range(samples_per_block):
                sample_offset = block_offset + offset + i * 2  # 每样本2字节
                if sample_offset + 2 > block_offset + self.BLOCK_SIZE:
                    break
                
                val = self._read_uint16_le(sample_offset)
                if val is None:
                    continue
                
                # 验证值范围
                if skip_invalid and min_valid is not None and max_valid is not None:
                    if val < min_valid or val > max_valid:
                        continue
                
                all_data.append(val)
        
        return np.array(all_data)
    
    def _extract_continuous_channel(
        self, 
        offset: int, 
        samples_per_block: int,
        start_block: Optional[int] = None, 
        end_block: Optional[int] = None
    ) -> np.ndarray:
        """提取连续通道数据（包括无效值）
        
        Args:
            offset: 数据起始偏移（块内）
            samples_per_block: 每块样本数
            
        Returns:
            numpy array: 提取的数据（包含无效值）
        """
        all_data = []
        
        if start_block is None:
            start_block = self.DATA_START_BLOCK
        if end_block is None:
            end_block = self.num_blocks
        
        for block_idx in range(start_block, end_block):
            block_offset = block_idx * self.BLOCK_SIZE
            
            for i in range(samples_per_block):
                sample_offset = block_offset + offset + i * 2
                if sample_offset + 2 > block_offset + self.BLOCK_SIZE:
                    all_data.append(0)
                    continue
                
                val = self._read_uint16_le(sample_offset)
                if val is None:
                    all_data.append(0)
                else:
                    all_data.append(val)
        
        return np.array(all_data)
    
    def extract_channel(self, channel_name: str) -> ChannelData:
        """提取指定通道的数据
        
        Args:
            channel_name: 通道名称 (SpO2, Pulse, Breathing, Channel460)
            
        Returns:
            ChannelData: 通道数据对象
        """
        if channel_name not in self.CHANNEL_CONFIG:
            raise ValueError(f"未知通道: {channel_name}")
        
        config = self.CHANNEL_CONFIG[channel_name]
        
        # 提取原始数据
        if channel_name in ['SpO2', 'Pulse']:
            raw_data = self._extract_raw_channel(
                config.data_offset,
                config.samples_per_block,
                skip_invalid=True,
                min_valid=config.digi_min,
                max_valid=config.digi_max
            )
        else:
            raw_data = self._extract_continuous_channel(
                config.data_offset,
                config.samples_per_block
            )
        
        # 计算统计
        if len(raw_data) > 0:
            if channel_name in ['SpO2', 'Pulse']:
                stats = {
                    'min_val': float(raw_data.min()),
                    'max_val': float(raw_data.max()),
                    'mean': float(raw_data.mean()),
                    'median': float(np.median(raw_data))
                }
            else:
                valid_mask = (raw_data >= config.digi_min) & (raw_data <= config.digi_max)
                valid_data = raw_data[valid_mask] if np.any(valid_mask) else raw_data
                if len(valid_data) > 0:
                    stats = {
                        'min_val': float(valid_data.min()),
                        'max_val': float(valid_data.max()),
                        'mean': float(valid_data.mean()),
                        'median': float(np.median(valid_data))
                    }
                else:
                    stats = {'min_val': 0, 'max_val': 0, 'mean': 0, 'median': 0}
        else:
            stats = {'min_val': 0, 'max_val': 0, 'mean': 0, 'median': 0}
        
        # 计算时长
        duration = len(raw_data) / config.sample_rate if config.sample_rate > 0 else 0
        
        return ChannelData(
            channel=channel_name,
            sample_rate=config.sample_rate,
            unit=config.unit,
            samples=len(raw_data),
            duration_seconds=duration,
            duration_minutes=duration / 60,
            data=raw_data,
            **stats
        )
    
    def extract_all_channels(self) -> Dict[str, ChannelData]:
        """提取所有通道的数据
        
        Returns:
            dict: 所有通道的数据
        """
        channels = {}
        for channel_name in self.CHANNEL_CONFIG.keys():
            logger.info(f"提取 {channel_name}...")
            channels[channel_name] = self.extract_channel(channel_name)
            logger.info(f"  样本数: {channels[channel_name].samples}")
            logger.info(f"  时长: {channels[channel_name].duration_minutes:.2f} 分钟")
            logger.info(f"  范围: [{channels[channel_name].min_val:.1f}, {channels[channel_name].max_val:.1f}] {channels[channel_name].unit}")
            logger.info(f"  平均: {channels[channel_name].mean:.2f} {channels[channel_name].unit}")
        
        return channels
    
    def get_file_info(self) -> Dict[str, Any]:
        """获取文件信息"""
        if self._file_info is None:
            self._file_info = {
                'filename': self.bin_file_path.name,
                'file_path': str(self.bin_file_path),
                'file_size': len(self.bin_data) if self.bin_data else 0,
                'num_blocks': self.num_blocks,
                'block_size': self.BLOCK_SIZE,
                'data_blocks': self.num_blocks - self.DATA_START_BLOCK,
                'duration_minutes': self.duration_minutes,
                'channels': list(self.CHANNEL_CONFIG.keys())
            }
        return self._file_info
    
    def analyze_spo2(self) -> Dict[str, Any]:
        """分析SpO2数据
        
        Returns:
            dict: SpO2分析结果
        """
        spo2 = self.extract_channel('SpO2')
        data = spo2.data
        
        if len(data) == 0:
            return {'error': 'No SpO2 data'}
        
        # 基本统计
        stats = {
            'samples': len(data),
            'min': int(data.min()),
            'max': int(data.max()),
            'mean': float(data.mean()),
            'median': float(np.median(data)),
            'std': float(data.std())
        }
        
        # 低血氧事件分析 (<90%)
        low_threshold = 90
        severe_threshold = 85
        
        low_mask = data < low_threshold
        severe_mask = data < severe_threshold
        
        # 计算低于阈值的时间占比
        low_ratio = np.sum(low_mask) / len(data) * 100 if len(data) > 0 else 0
        severe_ratio = np.sum(severe_mask) / len(data) * 100 if len(data) > 0 else 0
        
        # 找低血氧事件
        events: List[SpO2Event] = []
        in_event = False
        event_start = None
        
        for i, val in enumerate(data):
            if val < low_threshold:
                if not in_event:
                    in_event = True
                    event_start = i
            else:
                if in_event:
                    duration_samples = i - event_start
                    events.append(SpO2Event(
                        start_index=event_start,
                        end_index=i,
                        duration_samples=duration_samples,
                        duration_seconds=duration_samples * 2.0,  # 每样本2秒
                        min_value=int(data[event_start:i].min())
                    ))
                    in_event = False
        
        # 处理末尾事件
        if in_event:
            duration_samples = len(data) - event_start
            events.append(SpO2Event(
                start_index=event_start,
                end_index=len(data),
                duration_samples=duration_samples,
                duration_seconds=duration_samples * 2.0,
                min_value=int(data[event_start:].min())
            ))
        
        # 计算ODI（氧减指数）
        sample_interval = 2.0  # 每样本2秒
        recording_hours = len(data) * sample_interval / 3600
        ODI = len(events) / recording_hours if recording_hours > 0 else 0
        
        # 计算T90（90%以下时间）和T85（85%以下时间）
        T90 = low_ratio
        T85 = severe_ratio
        
        return {
            **stats,
            'low_threshold': low_threshold,
            'severe_threshold': severe_threshold,
            'events': [e.to_dict() for e in events],
            'event_count': len(events),
            'low_ratio': low_ratio,
            'severe_ratio': severe_ratio,
            'T90': T90,
            'T85': T85,
            'ODI': ODI  # 氧减指数
        }
    
    def analyze_pulse(self) -> Dict[str, Any]:
        """分析脉搏数据
        
        Returns:
            dict: 脉搏分析结果
        """
        pulse = self.extract_channel('Pulse')
        data = pulse.data
        
        if len(data) == 0:
            return {'error': 'No pulse data'}
        
        # 基本统计
        min_val = int(data.min())
        max_val = int(data.max())
        mean_val = float(data.mean())
        std_val = float(data.std())
        
        # 计算变异系数
        CV = std_val / mean_val if mean_val > 0 else 0
        
        # 心动过缓事件 (<50 BPM)
        bradycardia_threshold = 50
        # 心动过速事件 (>100 BPM)
        tachycardia_threshold = 100
        
        # 找事件
        events: List[PulseEvent] = []
        in_event = False
        event_start = None
        current_type = None
        event_values = []
        
        for i, val in enumerate(data):
            # 判断当前值属于哪种事件
            is_brady = val < bradycardia_threshold
            is_tachy = val > tachycardia_threshold
            
            if is_brady:
                if not in_event:
                    in_event = True
                    event_start = i
                    current_type = 'bradycardia'
                    event_values = [val]
                else:
                    if current_type == 'tachycardia':
                        # 类型切换，结束当前事件
                        duration_samples = i - event_start
                        if duration_samples >= 2:  # 至少4秒
                            events.append(PulseEvent(
                                start_index=event_start,
                                end_index=i,
                                duration_samples=duration_samples,
                                duration_seconds=duration_samples * 2.0,
                                event_type=current_type,
                                mean_value=int(np.mean(event_values))
                            ))
                        event_start = i
                        current_type = 'bradycardia'
                        event_values = [val]
                    else:
                        event_values.append(val)
            elif is_tachy:
                if not in_event:
                    in_event = True
                    event_start = i
                    current_type = 'tachycardia'
                    event_values = [val]
                else:
                    if current_type == 'bradycardia':
                        duration_samples = i - event_start
                        if duration_samples >= 2:
                            events.append(PulseEvent(
                                start_index=event_start,
                                end_index=i,
                                duration_samples=duration_samples,
                                duration_seconds=duration_samples * 2.0,
                                event_type=current_type,
                                mean_value=int(np.mean(event_values))
                            ))
                        event_start = i
                        current_type = 'tachycardia'
                        event_values = [val]
                    else:
                        event_values.append(val)
            else:
                if in_event:
                    duration_samples = i - event_start
                    if duration_samples >= 2:  # 至少4秒
                        events.append(PulseEvent(
                            start_index=event_start,
                            end_index=i,
                            duration_samples=duration_samples,
                            duration_seconds=duration_samples * 2.0,
                            event_type=current_type,
                            mean_value=int(np.mean(event_values))
                        ))
                    in_event = False
        
        # 处理末尾事件
        if in_event:
            duration_samples = len(data) - event_start
            if duration_samples >= 2:
                events.append(PulseEvent(
                    start_index=event_start,
                    end_index=len(data),
                    duration_samples=duration_samples,
                    duration_seconds=duration_samples * 2.0,
                    event_type=current_type,
                    mean_value=int(np.mean(event_values))
                ))
        
        # 分类统计
        bradycardia_count = sum(1 for e in events if e.event_type == 'bradycardia')
        tachycardia_count = sum(1 for e in events if e.event_type == 'tachycardia')
        
        return {
            'samples': len(data),
            'min': min_val,
            'max': max_val,
            'mean': mean_val,
            'std': std_val,
            'CV': CV,
            'bradycardia_threshold': bradycardia_threshold,
            'tachycardia_threshold': tachycardia_threshold,
            'bradycardia_count': bradycardia_count,
            'tachycardia_count': tachycardia_count,
            'events': [e.to_dict() for e in events]
        }
    
    def save_to_raw_files(self, output_dir: str, channels: Optional[List[str]] = None) -> Dict[str, ChannelData]:
        """保存提取的数据到 .raw 文件
        
        Args:
            output_dir: 输出目录
            channels: 要保存的通道列表，None表示所有通道
            
        Returns:
            dict: 所有通道数据
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        if channels is None:
            channels = list(self.CHANNEL_CONFIG.keys())
        
        all_data = self.extract_all_channels()
        
        for channel_name in channels:
            if channel_name not in all_data:
                continue
            
            channel_data = all_data[channel_name]
            filename = f"{channel_name}_extracted.raw"
            filepath = output_dir / filename
            
            # 保存为uint16格式
            with open(filepath, 'wb') as f:
                data = channel_data.data.astype(np.uint16)
                data.tofile(f)
            
            logger.info(f"已保存: {filepath}")
        
        return all_data
