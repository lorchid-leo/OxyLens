import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: root
    color: "transparent"
    
    property color cardBg: "#2d2d2d"
    property color primaryColor: "#00BFFF"
    property color warningColor: "#FF6B6B"
    
    ScrollView {
        anchors.fill: parent
        contentWidth: availableWidth
        
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 10
            spacing: 20
            
            // 标题
            Text {
                text: "血氧饱和度 (SpO2) 分析"
                font.pixelSize: 24
                font.bold: true
                color: "#ffffff"
            }
            
            // 统计卡片
            RowLayout {
                Layout.fillWidth: true
                spacing: 15
                
                StatCard {
                    title: "平均血氧"
                    value: mean.toFixed(1)
                    unit: "%"
                    color: meanColor
                }
                
                StatCard {
                    title: "最低血氧"
                    value: minVal.toFixed(0)
                    unit: "%"
                    color: minColor
                }
                
                StatCard {
                    title: "最高血氧"
                    value: maxVal.toFixed(0)
                    unit: "%"
                    color: "#4CAF50"
                }
                
                StatCard {
                    title: "T90"
                    value: t90.toFixed(2)
                    unit: "%"
                    color: t90Color
                }
                
                StatCard {
                    title: "ODI"
                    value: odi.toFixed(2)
                    unit: "次/时"
                    color: "#FFA500"
                }
            }
            
            // 血氧波形图表区域
            Card {
                Layout.fillWidth: true
                Layout.preferredHeight: 300
                
                Rectangle {
                    anchors.fill: parent
                    color: cardBg
                    radius: 12
                    
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 15
                        spacing: 10
                        
                        Text {
                            text: "血氧变化趋势"
                            font.pixelSize: 16
                            font.bold: true
                            color: primaryColor
                        }
                        
                        // 图表占位（实际图表由Python生成）
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            color: "#1e1e1e"
                            radius: 8
                            
                            Image {
                                id: spo2Chart
                                anchors.fill: parent
                                anchors.margins: 10
                                visible: false
                                fillMode: Image.PreserveAspectFit
                            }
                            
                            // 备用：显示占位符
                            Text {
                                anchors.centerIn: parent
                                text: "血氧趋势图\n(导出报告后可见)"
                                font.pixelSize: 14
                                color: "#555555"
                                horizontalAlignment: Text.AlignHCenter
                                visible: !spo2Chart.visible
                            }
                        }
                        
                        // 阈值说明
                        RowLayout {
                            spacing: 20
                            
                            RowLayout {
                                spacing: 5
                                
                                Rectangle {
                                    width: 20
                                    height: 4
                                    color: warningColor
                                    radius: 2
                                }
                                
                                Text {
                                    text: "低血氧阈值 (90%)"
                                    font.pixelSize: 12
                                    color: "#888888"
                                }
                            }
                            
                            RowLayout {
                                spacing: 5
                                
                                Rectangle {
                                    width: 20
                                    height: 4
                                    color: "#FF4444"
                                    radius: 2
                                }
                                
                                Text {
                                    text: "严重低血氧 (85%)"
                                    font.pixelSize: 12
                                    color: "#888888"
                                }
                            }
                        }
                    }
                }
            }
            
            // 低血氧事件列表
            Card {
                Layout.fillWidth: true
                Layout.preferredHeight: 250
                
                Rectangle {
                    anchors.fill: parent
                    color: cardBg
                    radius: 12
                    
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 15
                        spacing: 10
                        
                        Text {
                            text: "低血氧事件 (<90%) - 共 " + eventCount + " 次"
                            font.pixelSize: 16
                            font.bold: true
                            color: warningColor
                        }
                        
                        ListView {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            model: eventList
                            clip: true
                            
                            delegate: Rectangle {
                                width: parent ? parent.width : 0
                                height: 35
                                color: index % 2 === 0 ? "#333333" : "transparent"
                                
                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 10
                                    spacing: 20
                                    
                                    Text {
                                        text: "#" + (index + 1)
                                        font.pixelSize: 13
                                        color: "#888888"
                                        Layout.preferredWidth: 40
                                    }
                                    
                                    Text {
                                        text: "时间: " + modelData.startTime + "s"
                                        font.pixelSize: 13
                                        color: "#cccccc"
                                        Layout.preferredWidth: 100
                                    }
                                    
                                    Text {
                                        text: "持续: " + modelData.duration + "s"
                                        font.pixelSize: 13
                                        color: "#cccccc"
                                        Layout.preferredWidth: 100
                                    }
                                    
                                    Text {
                                        text: "最低: " + modelData.minValue + "%"
                                        font.pixelSize: 13
                                        font.bold: true
                                        color: warningColor
                                    }
                                }
                            }
                        }
                    }
                }
            }
            
            // 解读和建议
            Card {
                Layout.fillWidth: true
                
                Rectangle {
                    anchors.fill: parent
                    color: cardBg
                    radius: 12
                    
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 15
                        spacing: 10
                        
                        Text {
                            text: "数据解读"
                            font.pixelSize: 16
                            font.bold: true
                            color: primaryColor
                        }
                        
                        Text {
                            text: interpretation
                            font.pixelSize: 13
                            color: "#cccccc"
                            wrapMode: Text.WordWrap
                            Layout.fillWidth: true
                        }
                        
                        Text {
                            text: "建议"
                            font.pixelSize: 16
                            font.bold: true
                            color: "#FFA500"
                            Layout.topMargin: 10
                        }
                        
                        Text {
                            text: suggestions
                            font.pixelSize: 13
                            color: "#cccccc"
                            wrapMode: Text.WordWrap
                            Layout.fillWidth: true
                        }
                    }
                }
            }
        }
    }
    
    // 数据属性
    property real mean: 0
    property int minVal: 0
    property int maxVal: 0
    property real t90: 0
    property real odi: 0
    property int eventCount: 0
    property var eventList: []
    property string interpretation: "请先加载数据文件"
    property string suggestions: "请先加载数据文件"
    
    // 计算颜色
    property color meanColor: mean >= 95 ? "#4CAF50" : mean >= 90 ? "#FFA500" : "#FF6B6B"
    property color minColor: minVal >= 90 ? "#4CAF50" : minVal >= 85 ? "#FFA500" : "#FF6B6B"
    property color t90Color: t90 < 1 ? "#4CAF50" : t90 < 5 ? "#FFA500" : "#FF6B6B"
    
    function update(summary) {
        if (!summary || !summary.spo2) return
        
        var spo2 = summary.spo2
        mean = spo2.mean || 0
        minVal = spo2.min || 0
        maxVal = spo2.max || 0
        t90 = spo2.T90 || 0
        odi = spo2.ODI || 0
        eventCount = spo2.event_count || 0
        
        // 转换事件列表
        eventList = []
        if (spo2.events) {
            for (var i = 0; i < Math.min(spo2.events.length, 20); i++) {
                var e = spo2.events[i]
                eventList.push({
                    startTime: ((e.start || 0) * 2).toFixed(0),
                    duration: (e.duration_seconds || 0).toFixed(0),
                    minValue: e.min_value || 0
                })
            }
        }
        
        // 生成解读
        if (mean >= 95 && t90 < 1) {
            interpretation = "您的血氧饱和度维持在非常理想的范围，夜间低血氧事件很少发生，睡眠期间氧气供应充足。"
        } else if (mean >= 90 && t90 < 5) {
            interpretation = "血氧饱和度总体良好，偶有轻微波动但能很快恢复。T90值处于轻度异常范围，建议关注。"
        } else if (t90 < 15) {
            interpretation = "存在一定数量的低血氧事件，T90值显示血氧低于90%的时间占比偏高，可能存在轻度的睡眠呼吸问题。"
        } else {
            interpretation = "低血氧事件发生较为频繁，血氧下降幅度较明显。这可能影响睡眠质量和日间状态，建议进一步检查。"
        }
        
        // 生成建议
        if (minVal >= 90 && t90 < 1) {
            suggestions = "继续保持良好的睡眠习惯。适度运动有助于维持心肺功能。注意保持卧室空气流通。"
        } else if (t90 < 5) {
            suggestions = "建议关注呼吸健康，避免睡眠前进食过多。适度运动改善心肺功能。如症状持续建议咨询医生。"
        } else {
            suggestions = "强烈建议就医进行睡眠呼吸监测。评估是否存在阻塞性睡眠呼吸暂停。控制体重可能有助于改善症状。"
        }
    }
}

// 统计卡片组件
Rectangle {
    id: statCard
    color: "transparent"
    Layout.preferredWidth: 150
    Layout.preferredHeight: 100
    
    property string sTitle: ""
    property real sValue: 0
    property string sUnit: ""
    property color sColor: "#00BFFF"
    
    Rectangle {
        anchors.fill: parent
        color: "#2d2d2d"
        radius: 10
        
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 12
            spacing: 5
            
            Text {
                text: sTitle
                font.pixelSize: 12
                color: "#888888"
            }
            
            RowLayout {
                spacing: 3
                
                Text {
                    text: sValue.toFixed(1)
                    font.pixelSize: 26
                    font.bold: true
                    color: sColor
                }
                
                Text {
                    text: sUnit
                    font.pixelSize: 12
                    color: "#666666"
                    anchors.bottom: parent.bottom
                    anchors.bottomMargin: 4
                }
            }
        }
    }
}

// 卡片组件
Rectangle {
    id: card
    color: "transparent"
}
