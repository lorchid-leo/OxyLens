#!/usr/bin/env python3
"""
OxyLens - SW20睡眠监测仪数据分析工具
suggestions.py - 自动建议模块

功能：根据数据分析结果生成健康建议（非医疗诊断）
"""

import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


class SuggestionEngine:
    """建议生成引擎"""
    
    # 建议数据库
    SPO2_SUGGESTIONS = {
        'very_good': {
            'score': 95,
            'summary': '血氧水平优秀',
            'details': [
                '您的血氧饱和度维持在理想范围',
                '夜间低血氧事件很少发生',
                '睡眠期间氧气供应充足'
            ],
            'recommendations': [
                '继续保持良好的睡眠习惯',
                '适度运动有助于维持心肺功能'
            ]
        },
        'good': {
            'score': 85,
            'summary': '血氧水平良好',
            'details': [
                '血氧饱和度总体良好',
                '偶有轻微波动但很快恢复',
                '对日常生活影响较小'
            ],
            'recommendations': [
                '注意保持卧室空气流通',
                '避免睡眠前进食过多',
                '适度运动改善心肺功能'
            ]
        },
        'mild': {
            'score': 70,
            'summary': '存在轻度血氧波动',
            'details': [
                '检测到一定数量的低血氧事件',
                '部分时段血氧低于正常范围',
                '建议关注呼吸健康'
            ],
            'recommendations': [
                '建议咨询睡眠专科医生',
                '考虑进行睡眠呼吸监测',
                '避免仰卧睡姿（可能加重）',
                '控制体重可改善症状'
            ]
        },
        'moderate': {
            'score': 55,
            'summary': '血氧水平需要关注',
            'details': [
                '低血氧事件发生较为频繁',
                '血氧下降幅度较明显',
                '可能影响睡眠质量和日间状态'
            ],
            'recommendations': [
                '强烈建议就医检查',
                '可能需要睡眠呼吸监测',
                '评估是否存在睡眠呼吸暂停',
                '考虑减重和侧卧睡姿'
            ]
        },
        'severe': {
            'score': 40,
            'summary': '血氧水平需紧急关注',
            'details': [
                '频繁出现严重低血氧事件',
                '血氧下降幅度大且持续时间长',
                '可能存在阻塞性睡眠呼吸暂停'
            ],
            'recommendations': [
                '请尽快就医进行专业评估',
                '建议进行多导睡眠监测',
                '根据医生建议可能需要CPAP治疗',
                '评估心血管风险'
            ]
        }
    }
    
    PULSE_SUGGESTIONS = {
        'very_good': {
            'score': 90,
            'summary': '心率表现优秀',
            'details': [
                '心率变异性良好',
                '无明显心动过速或过缓',
                '心率调节能力正常'
            ],
            'recommendations': [
                '继续保持健康生活方式',
                '规律作息有助于心脏健康'
            ]
        },
        'good': {
            'score': 80,
            'summary': '心率表现良好',
            'details': [
                '心率基本在正常范围',
                '偶有心率波动属正常现象',
                '整体心脏功能正常'
            ],
            'recommendations': [
                '注意减压和充足睡眠',
                '避免睡前摄入咖啡因'
            ]
        },
        'mild': {
            'score': 65,
            'summary': '心率略有异常',
            'details': [
                '检测到一定的心率异常事件',
                '可能与呼吸事件相关',
                '建议进一步观察'
            ],
            'recommendations': [
                '可考虑Holter心电图检查',
                '记录症状日记',
                '减少咖啡因和酒精摄入'
            ]
        },
        'moderate': {
            'score': 50,
            'summary': '心率异常需关注',
            'details': [
                '心率异常事件较为频繁',
                '可能存在心律失常',
                '需要医学评估'
            ],
            'recommendations': [
                '建议进行心电图检查',
                '咨询心血管专科',
                '评估心律失常类型和原因'
            ]
        },
        'severe': {
            'score': 35,
            'summary': '心率异常需紧急关注',
            'details': [
                '严重心率异常事件',
                '可能存在心律失常风险',
                '需要专业医疗评估'
            ],
            'recommendations': [
                '请立即就医',
                '进行动态心电图监测',
                '评估心脏电生理活动'
            ]
        }
    }
    
    AHI_SUGGESTIONS = {
        'normal': {
            'score': 95,
            'summary': '呼吸暂停低通气指数正常',
            'details': [
                '睡眠期间呼吸事件很少',
                '呼吸模式基本正常',
                '无明显睡眠呼吸障碍'
            ],
            'recommendations': [
                '继续保持健康生活方式',
                '维持规律作息'
            ]
        },
        'mild': {
            'score': 70,
            'summary': '存在轻度睡眠呼吸问题',
            'details': [
                '检测到轻度呼吸事件',
                '可能与疲劳、饮酒或鼻塞有关',
                '建议改善睡眠习惯'
            ],
            'recommendations': [
                '避免睡前饮酒',
                '治疗鼻塞问题',
                '尝试侧卧睡姿',
                '控制体重',
                '如持续建议就医'
            ]
        },
        'moderate': {
            'score': 50,
            'summary': '存在中度睡眠呼吸暂停',
            'details': [
                '呼吸暂停和低通气事件明显',
                '可能影响睡眠质量和日间状态',
                '建议专业评估'
            ],
            'recommendations': [
                '建议就医进行睡眠监测',
                '考虑睡眠呼吸暂停治疗',
                '评估是否需要CPAP设备',
                '减重可能有帮助',
                '避免酒精和镇静剂'
            ]
        },
        'severe': {
            'score': 30,
            'summary': '严重睡眠呼吸暂停需积极治疗',
            'details': [
                '频繁的呼吸暂停事件',
                '严重影响睡眠质量和健康',
                '需要及时治疗'
            ],
            'recommendations': [
                '请尽快就医',
                '进行多导睡眠监测（PSG）',
                '根据情况可能需要CPAP/APAP治疗',
                '评估是否需要手术治疗',
                '减重是重要的辅助治疗',
                '定期随访调整治疗方案'
            ]
        }
    }
    
    def __init__(self):
        """初始化建议引擎"""
        self.language = 'zh'  # 默认中文
    
    def set_language(self, lang: str) -> None:
        """设置语言
        
        Args:
            lang: 语言代码 ('zh' 或 'en')
        """
        self.language = lang
    
    def _get_level(self, value: float, thresholds: List[float]) -> str:
        """根据阈值获取等级
        
        Args:
            value: 数值
            thresholds: 阈值列表 [severe, moderate, mild, good, very_good]
            
        Returns:
            等级名称
        """
        levels = ['very_good', 'good', 'mild', 'moderate', 'severe']
        for i, threshold in enumerate(thresholds):
            if value < threshold:
                return levels[i]
        return 'very_good'
    
    def analyze_spo2(self, spo2_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析SpO2数据生成建议
        
        Args:
            spo2_data: SpO2分析结果
            
        Returns:
            建议字典
        """
        if 'error' in spo2_data:
            return {'error': spo2_data['error']}
        
        # 计算综合评分
        mean_spo2 = spo2_data.get('mean', 0)
        T90 = spo2_data.get('T90', 0)
        ODI = spo2_data.get('ODI', 0)
        
        # 根据T90和最低值判断等级
        if T90 < 1 and spo2_data.get('min', 100) >= 90:
            level = 'very_good'
        elif T90 < 5 and spo2_data.get('min', 100) >= 85:
            level = 'good'
        elif T90 < 15:
            level = 'mild'
        elif T90 < 30:
            level = 'moderate'
        else:
            level = 'severe'
        
        template = self.SPO2_SUGGESTIONS[level]
        
        return {
            'category': 'SpO2',
            **template,
            'data': {
                'mean': mean_spo2,
                'min': spo2_data.get('min', 0),
                'T90': T90,
                'ODI': ODI,
                'event_count': spo2_data.get('event_count', 0)
            }
        }
    
    def analyze_pulse(self, pulse_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析脉搏数据生成建议
        
        Args:
            pulse_data: 脉搏分析结果
            
        Returns:
            建议字典
        """
        if 'error' in pulse_data:
            return {'error': pulse_data['error']}
        
        # 根据事件数量判断等级
        total_events = pulse_data.get('bradycardia_count', 0) + pulse_data.get('tachycardia_count', 0)
        
        if total_events == 0:
            level = 'very_good'
        elif total_events <= 3:
            level = 'good'
        elif total_events <= 10:
            level = 'mild'
        elif total_events <= 30:
            level = 'moderate'
        else:
            level = 'severe'
        
        template = self.PULSE_SUGGESTIONS[level]
        
        return {
            'category': 'Pulse',
            **template,
            'data': {
                'mean': pulse_data.get('mean', 0),
                'min': pulse_data.get('min', 0),
                'max': pulse_data.get('max', 0),
                'std': pulse_data.get('std', 0),
                'CV': pulse_data.get('CV', 0),
                'bradycardia_count': pulse_data.get('bradycardia_count', 0),
                'tachycardia_count': pulse_data.get('tachycardia_count', 0)
            }
        }
    
    def analyze_ahi(self, ahi_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析AHI数据生成建议
        
        Args:
            ahi_data: AHI分析结果
            
        Returns:
            建议字典
        """
        ahi = ahi_data.get('ahi', 0)
        
        if ahi < 5:
            level = 'normal'
        elif ahi < 15:
            level = 'mild'
        elif ahi < 30:
            level = 'moderate'
        else:
            level = 'severe'
        
        template = self.AHI_SUGGESTIONS[level]
        
        return {
            'category': 'AHI',
            **template,
            'data': {
                'ahi': ahi,
                'apnea_count': ahi_data.get('apnea_count', 0),
                'hypopnea_count': ahi_data.get('hypopnea_count', 0),
                'recording_hours': ahi_data.get('recording_hours', 0)
            }
        }
    
    def generate_comprehensive_suggestions(
        self,
        spo2_data: Dict[str, Any],
        pulse_data: Dict[str, Any],
        ahi_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """生成综合建议
        
        Args:
            spo2_data: SpO2分析结果
            pulse_data: 脉搏分析结果
            ahi_data: AHI分析结果
            
        Returns:
            综合建议字典
        """
        spo2_suggestion = self.analyze_spo2(spo2_data)
        pulse_suggestion = self.analyze_pulse(pulse_data)
        ahi_suggestion = self.analyze_ahi(ahi_data)
        
        # 计算综合评分（加权平均）
        scores = []
        weights = []
        
        for suggestion in [spo2_suggestion, pulse_suggestion, ahi_suggestion]:
            if 'score' in suggestion:
                scores.append(suggestion['score'])
                if suggestion['category'] == 'AHI':
                    weights.append(0.5)  # AHI权重最高
                elif suggestion['category'] == 'SpO2':
                    weights.append(0.3)
                else:
                    weights.append(0.2)
        
        total_weight = sum(weights)
        if total_weight > 0:
            overall_score = sum(s * w for s, w in zip(scores, weights)) / total_weight
        else:
            overall_score = 100
        
        # 总体评估
        if overall_score >= 90:
            overall = '优秀'
        elif overall_score >= 75:
            overall = '良好'
        elif overall_score >= 60:
            overall = '一般'
        elif overall_score >= 45:
            overall = '较差'
        else:
            overall = '需紧急关注'
        
        return {
            'overall_score': round(overall_score, 1),
            'overall_assessment': overall,
            'spo2': spo2_suggestion,
            'pulse': pulse_suggestion,
            'ahi': ahi_suggestion,
            'disclaimer': '本建议仅供参考，不构成医疗诊断。如有健康顾虑，请咨询专业医生。'
        }
