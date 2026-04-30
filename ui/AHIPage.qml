import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: root
    color: "transparent"
    
    property color cardBg: "#2d2d2d"
    property color warningColor: "#FF6B6B"
    property color moderateColor: "#FFA500"
    property color goodColor: "#4CAF50"
    
    ScrollView {
        anchors.fill: parent
        contentWidth: availableWidth
        
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 10
            spacing: 20
            
            // 标题
            Text {
                text: "呼吸事件 (AHI) 分析"
                font.pixelSize: 24
                font.bold: true
                color: "#ffffff"
            }
            
            // AHI主卡片
            Card {
                Layout.fillWidth: true
                Layout.preferredHeight: 150
                
                Rectangle {
                    anchors.fill: parent
                    color: cardBg
                    radius: 12
                    
                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 20
                        spacing: 30
                        
                        // AHI数值
                        ColumnLayout {
                            spacing: 5
                            
                            Text {
                                text: "AHI"
                                font.pixelSize: 16
                                color: "#888888"
                            }
                            
                            RowLayout {
                                spacing: 5
                                
                                Text {
                                    text: ahi.toFixed(2)
                                    font.pixelSize: 48
                                    font.bold: true
                                    color: ahiColor
                                }
                                
                                Text {
                                    text: "次/小时"
                                    font.pixelSize: 14
                                    color: "#666666"
                                    anchors.bottom: parent.bottom
                                    anchors.bottomMargin: 10
                                }
                            }
                        }
                        
                        // 严重程度
                        ColumnLayout {
                            spacing: 10
                            
                            Rectangle {
                                Layout.preferredWidth: 120
                                Layout.preferredHeight: 40
                                color: ahiColor
                                radius: 20
                                
                                Text {
                                    anchors.centerIn: parent
                                    text: severity
                                    font.pixelSize: 16
                                    font.bold: true
                                    color: "#ffffff"
                                }
                            }
                            
                            Text {
                                text: severityDescription
                                font.pixelSize: 12
                                color: "#888888"
                            }
                        }
                        
                        Item { Layout.fillWidth: true }
                        
                        // 事件统计
                        ColumnLayout {
                            spacing: 8
                            
                            RowLayout {
                                spacing: 15
                                
                                ColumnLayout {
                                    spacing: 2
                                    
                                    Text {
                                        text: "呼吸暂停"
                                        font.pixelSize: 12
                                        color: "#888888"
                                    }
                                    
                                    Text {
                                        text: apneaCount
                                        font.pixelSize: 24
                                        font.bold: true
                                        color: "#FF4444"
                                    }
                                }
                                
                                ColumnLayout {
                                    spacing: 2
                                    
                                    Text {
                                        text: "低通气"
                                        font.pixelSize: 12
                                        color: "#888888"
                                    }
                                    
                                    Text {
                                        text: hypopneaCount
                                        font.pixelSize: 24
                                        font.bold: true
                                        color: "#FFA500"
                                    }
                                }
                            }
                            
                            Text {
                                text: "记录时长: " + recordingHours.toFixed(1) + " 小时"
                                font.pixelSize: 12
                                color: "#666666"
                            }
                        }
                    }
                }
            }
            
            // AHI分类说明
            Card {
                Layout.fillWidth: true
                Layout.preferredHeight: 100
                
                Rectangle {
                    anchors.fill: parent
                    color: cardBg
                    radius: 12
                    
                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 15
                        spacing: 10
                        
                        AHILevelIndicator {
                            range: "< 5"
                            label: "正常"
                            color: goodColor
                            active: ahi < 5
                        }
                        
                        AHILevelIndicator {
                            range: "5 - 15"
                            label: "轻度"
                            color: "#8BC34A"
                            active: ahi >= 5 && ahi < 15
                        }
                        
                        AHILevelIndicator {
                            range: "15 - 30"
                            label: "中度"
                            color: moderateColor
                            active: ahi >= 15 && ahi < 30
                        }
                        
                        AHILevelIndicator {
                            range: "> 30"
                            label: "重度"
                            color: warningColor
                            active: ahi >= 30
                        }
                    }
                }
            }
            
            // 事件时间线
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
                            text: "呼吸事件时间线"
                            font.pixelSize: 16
                            font.bold: true
                            color: "#FFA500"
                        }
                        
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            color: "#1e1e1e"
                            radius: 8
                            
                            Image {
                                id: ahiChart
                                anchors.fill: parent
                                anchors.margins: 10
                                visible: false
                                fillMode: Image.PreserveAspectFit
                            }
                            
                            Text {
                                anchors.centerIn: parent
                                text: "事件时间线图\n(导出报告后可见)"
                                font.pixelSize: 14
                                color: "#555555"
                                horizontalAlignment: Text.AlignHCenter
                                visible: !ahiChart.visible
                            }
                        }
                    }
                }
            }
            
            // 呼吸事件列表
            Card {
                Layout.fillWidth: true
                Layout.preferredHeight: 200
                
                Rectangle {
                    anchors.fill: parent
                    color: cardBg
                    radius: 12
                    
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 15
                        spacing: 10
                        
                        Text {
                            text: "呼吸事件详情 - 共 " + totalEvents + " 次"
                            font.pixelSize: 16
                            font.bold: true
                            color: "#FFA500"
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
                                        text: modelData.type === "apnea" ? "呼吸暂停" : "低通气"
                                        font.pixelSize: 13
                                        font.bold: true
                                        color: modelData.type === "apnea" ? "#FF4444" : "#FFA500"
                                        Layout.preferredWidth: 80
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
                                        text: "下降: " + modelData.drop + "%"
                                        font.pixelSize: 13
                                        color: "#aaaaaa"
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
                            color: "#FFA500"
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
                            color: "#00BFFF"
                            Layout.topMargin: 10
                        }
                        
                        Text {
                            text: recommendations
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
    property real ahi: 0
    property string severity: "未分析"
    property string severityDescription: ""
    property color ahiColor: "#888888"
    property int apneaCount: 0
    property int hypopneaCount: 0
    property int totalEvents: 0
    property real recordingHours: 0
    property var eventList: []
    property string interpretation: "请先加载数据文件"
    property string recommendations: ""
    
    function update(summary) {
        if (!summary || !summary.ahi) return
        
        var ahiData = summary.ahi
        ahi = ahiData.value || 0
        severity = ahiData.severity || "未知"
        apneaCount = ahiData.apnea_count || 0
        hypopneaCount = ahiData.hypopnea_count || 0
        totalEvents = ahiData.total_events || 0
        recordingHours = summary.duration_minutes ? summary.duration_minutes / 60 : 0
        
        // 设置严重程度描述和颜色
        if (ahi < 5) {
            ahiColor = goodColor
            severityDescription = "呼吸暂停低通气指数正常"
        } else if (ahi < 15) {
            ahiColor = "#8BC34A"
            severityDescription = "存在轻度睡眠呼吸问题"
        } else if (ahi < 30) {
            ahiColor = moderateColor
            severityDescription = "存在中度睡眠呼吸暂停"
        } else {
            ahiColor = warningColor
            severityDescription = "严重睡眠呼吸暂停需积极治疗"
        }
        
        // 转换事件列表
        eventList = []
        if (ahiData.events) {
            for (var i = 0; i < Math.min(ahiData.events.length, 30); i++) {
                var e = ahiData.events[i]
                eventList.push({
                    type: e.type || 'hypopnea',
                    startTime: ((e.start_index || 0) / 5).toFixed(0),
                    duration: (e.duration_seconds || 0).toFixed(0),
                    drop: (e.max_drop_percentage || 0).toFixed(1)
                })
            }
        }
        
        // 生成解读和建议
        if (ahi < 5) {
            interpretation = "您的AHI值在正常范围内，睡眠期间呼吸事件很少，无明显睡眠呼吸障碍。"
            recommendations = "继续保持健康生活方式，维持规律作息。定期运动有助于心肺健康。"
        } else if (ahi < 15) {
            interpretation = "检测到轻度呼吸事件，可能与疲劳、饮酒或鼻塞有关。建议改善睡眠习惯并持续观察。"
            recommendations = "避免睡前饮酒，治疗鼻塞问题，尝试侧卧睡姿，控制体重。如症状持续建议就医。"
        } else if (ahi < 30) {
            interpretation = "呼吸暂停和低通气事件明显，AHI值处于中度异常范围，可能影响睡眠质量和日间状态。"
            recommendations = "建议就医进行睡眠监测，考虑睡眠呼吸暂停治疗，评估是否需要CPAP设备。避免酒精和镇静剂。"
        } else {
            interpretation = "频繁的呼吸暂停事件，AHI值处于重度异常范围，严重影响睡眠质量和健康，需要及时治疗。"
            recommendations = "请尽快就医进行多导睡眠监测（PSG），根据情况可能需要CPAP/APAP治疗，评估是否需要手术治疗。减重是重要的辅助治疗手段。"
        }
    }
}

// AHI等级指示器
Rectangle {
    id: levelIndicator
    color: "transparent"
    Layout.preferredWidth: 100
    Layout.preferredHeight: 70
    
    property string levelRange: ""
    property string levelLabel: ""
    property color levelColor: "#888888"
    property bool isActive: false
    
    Rectangle {
        anchors.fill: parent
        color: isActive ? levelColor : "#333333"
        radius: 8
        opacity: isActive ? 1 : 0.5
        
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 8
            spacing: 2
            
            Text {
                text: levelRange
                font.pixelSize: 14
                font.bold: true
                color: "#ffffff"
                anchors.horizontalCenter: parent.horizontalCenter
            }
            
            Text {
                text: levelLabel
                font.pixelSize: 12
                color: "#cccccc"
                anchors.horizontalCenter: parent.horizontalCenter
            }
        }
    }
}

// 卡片组件
Rectangle {
    id: card
    color: "transparent"
}
