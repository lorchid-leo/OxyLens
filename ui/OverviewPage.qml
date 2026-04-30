import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: root
    color: "transparent"
    
    property color bgColor: "#1e1e1e"
    property color cardBg: "#2d2d2d"
    property color primaryColor: "#00BFFF"
    property color accentColor: "#FF69B4"
    property color warningColor: "#FF6B6B"
    property color successColor: "#4CAF50"
    
    ScrollView {
        anchors.fill: parent
        contentWidth: availableWidth
        
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 10
            spacing: 20
            
            // 标题
            Text {
                text: "数据概览"
                font.pixelSize: 24
                font.bold: true
                color: "#ffffff"
            }
            
            // 综合评分卡片
            Card {
                Layout.fillWidth: true
                Layout.preferredHeight: 120
                
                Rectangle {
                    anchors.fill: parent
                    color: cardBg
                    radius: 12
                    
                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 20
                        spacing: 30
                        
                        // 评分圆环
                        Rectangle {
                            Layout.preferredWidth: 80
                            Layout.preferredHeight: 80
                            radius: 40
                            color: "transparent"
                            
                            Canvas {
                                anchors.fill: parent
                                
                                onPaint: {
                                    var ctx = getContext('2d')
                                    var centerX = width / 2
                                    var centerY = height / 2
                                    var radius = 35
                                    var startAngle = -Math.PI / 2
                                    var endAngle = startAngle + (overallScore / 100) * 2 * Math.PI
                                    
                                    // 背景圆
                                    ctx.beginPath()
                                    ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI)
                                    ctx.strokeStyle = "#444444"
                                    ctx.lineWidth = 8
                                    ctx.stroke()
                                    
                                    // 进度圆
                                    ctx.beginPath()
                                    ctx.arc(centerX, centerY, radius, startAngle, endAngle)
                                    ctx.strokeStyle = scoreColor
                                    ctx.lineWidth = 8
                                    ctx.stroke()
                                }
                                
                                property real overallScore: 0
                                property string scoreColor: "#4CAF50"
                            }
                            
                            Text {
                                anchors.centerIn: parent
                                text: Math.round(overallScore)
                                font.pixelSize: 24
                                font.bold: true
                                color: "#ffffff"
                            }
                        }
                        
                        ColumnLayout {
                            spacing: 8
                            
                            Text {
                                text: "综合评分"
                                font.pixelSize: 18
                                font.bold: true
                                color: "#ffffff"
                            }
                            
                            Text {
                                id: assessmentText
                                text: assessment
                                font.pixelSize: 16
                                color: assessmentColor
                            }
                            
                            Text {
                                text: "基于SpO2、脉搏和呼吸事件的综合评估"
                                font.pixelSize: 12
                                color: "#888888"
                            }
                        }
                        
                        Item { Layout.fillWidth: true }
                    }
                }
            }
            
            // 关键指标卡片行
            RowLayout {
                Layout.fillWidth: true
                spacing: 15
                
                // 血氧卡片
                MetricCard {
                    title: "平均血氧"
                    value: spo2Mean
                    unit: "%"
                    icon: "💧"
                    color: spo2Color
                    subtitle: "最低 " + spo2Min + "%"
                }
                
                // 脉搏卡片
                MetricCard {
                    title: "平均脉率"
                    value: pulseMean
                    unit: "BPM"
                    icon: "❤️"
                    color: "#FF69B4"
                    subtitle: range
                }
                
                // AHI卡片
                MetricCard {
                    title: "AHI"
                    value: ahiValue
                    unit: "次/时"
                    icon: "😴"
                    color: ahiColor
                    subtitle: severity
                }
                
                // 时长卡片
                MetricCard {
                    title: "记录时长"
                    value: duration
                    unit: "分钟"
                    icon: "⏱️"
                    color: "#888888"
                    subtitle: "数据块: " + dataBlocks
                }
            }
            
            // 详细数据区域
            RowLayout {
                Layout.fillWidth: true
                spacing: 15
                
                // 血氧详情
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
                                text: "血氧指标"
                                font.pixelSize: 16
                                font.bold: true
                                color: "#00BFFF"
                            }
                            
                            GridLayout {
                                columns: 2
                                rowSpacing: 8
                                columnSpacing: 20
                                
                                DetailRow { label: "T90 (90%以下时间)"; value: spo2T90 }
                                DetailRow { label: "ODI (氧减指数)"; value: spo2ODI }
                                DetailRow { label: "低血氧事件"; value: spo2Events }
                            }
                        }
                    }
                }
                
                // 脉搏详情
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
                                text: "脉搏指标"
                                font.pixelSize: 16
                                font.bold: true
                                color: "#FF69B4"
                            }
                            
                            GridLayout {
                                columns: 2
                                rowSpacing: 8
                                columnSpacing: 20
                                
                                DetailRow { label: "心动过缓"; value: bradycardiaCount + " 次" }
                                DetailRow { label: "心动过速"; value: tachycardiaCount + " 次" }
                            }
                        }
                    }
                }
                
                // AHI详情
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
                                text: "呼吸事件"
                                font.pixelSize: 16
                                font.bold: true
                                color: "#FFA500"
                            }
                            
                            GridLayout {
                                columns: 2
                                rowSpacing: 8
                                columnSpacing: 20
                                
                                DetailRow { label: "呼吸暂停"; value: apneaCount + " 次" }
                                DetailRow { label: "低通气"; value: hypopneaCount + " 次" }
                            }
                        }
                    }
                }
            }
        }
    }
    
    // 数据属性
    property real overallScore: 0
    property string assessment: "未分析"
    property color assessmentColor: "#888888"
    
    property real spo2Mean: 0
    property int spo2Min: 0
    property real spo2T90: 0
    property real spo2ODI: 0
    property int spo2Events: 0
    property color spo2Color: "#00BFFF"
    
    property real pulseMean: 0
    property string range: "- -"
    property int bradycardiaCount: 0
    property int tachycardiaCount: 0
    
    property real ahiValue: 0
    property string severity: "未分析"
    property color ahiColor: "#888888"
    property int apneaCount: 0
    property int hypopneaCount: 0
    
    property real duration: 0
    property int dataBlocks: 0
    
    function update(summary) {
        if (!summary) return
        
        // 综合评分
        overallScore = summary.overall_score || 0
        assessment = summary.overall_assessment || "未分析"
        
        if (overallScore >= 90) assessmentColor = "#4CAF50"
        else if (overallScore >= 75) assessmentColor = "#8BC34A"
        else if (overallScore >= 60) assessmentColor = "#FFA500"
        else assessmentColor = "#FF6B6B"
        
        // 血氧
        if (summary.spo2) {
            spo2Mean = summary.spo2.mean || 0
            spo2Min = summary.spo2.min || 0
            spo2T90 = summary.spo2.T90 || 0
            spo2ODI = summary.spo2.ODI || 0
            spo2Events = summary.spo2.event_count || 0
            
            if (spo2Min >= 90) spo2Color = "#4CAF50"
            else if (spo2Min >= 85) spo2Color = "#FFA500"
            else spo2Color = "#FF6B6B"
        }
        
        // 脉搏
        if (summary.pulse) {
            pulseMean = summary.pulse.mean || 0
            range = (summary.pulse.min || 0) + " - " + (summary.pulse.max || 0)
            bradycardiaCount = summary.pulse.bradycardia_count || 0
            tachycardiaCount = summary.pulse.tachycardia_count || 0
        }
        
        // AHI
        if (summary.ahi) {
            ahiValue = summary.ahi.value || 0
            severity = summary.ahi.severity || "未知"
            apneaCount = summary.ahi.apnea_count || 0
            hypopneaCount = summary.ahi.hypopnea_count || 0
            
            if (ahiValue < 5) ahiColor = "#4CAF50"
            else if (ahiValue < 15) ahiColor = "#FFA500"
            else ahiColor = "#FF6B6B"
        }
        
        // 基本信息
        duration = summary.duration_minutes || 0
    }
}

// 指标卡片组件
Rectangle {
    id: metricCard
    color: "transparent"
    
    property string cardTitle: ""
    property real cardValue: 0
    property string cardUnit: ""
    property string cardIcon: ""
    property color cardColor: "#00BFFF"
    property string cardSubtitle: ""
    
    Rectangle {
        anchors.fill: parent
        color: cardBg
        radius: 12
        
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 15
            spacing: 8
            
            Text {
                text: cardIcon + " " + cardTitle
                font.pixelSize: 14
                color: "#888888"
            }
            
            RowLayout {
                spacing: 5
                
                Text {
                    text: cardValue.toFixed(1)
                    font.pixelSize: 32
                    font.bold: true
                    color: cardColor
                }
                
                Text {
                    text: cardUnit
                    font.pixelSize: 14
                    color: "#888888"
                    anchors.bottom: parent.bottom
                    anchors.bottomMargin: 5
                }
            }
            
            Text {
                text: cardSubtitle
                font.pixelSize: 12
                color: "#666666"
            }
        }
    }
}

// 详情行组件
RowLayout {
    property string label: ""
    property string value: ""
    
    Text {
        text: label
        font.pixelSize: 13
        color: "#888888"
    }
    
    Text {
        text: value
        font.pixelSize: 13
        font.bold: true
        color: "#ffffff"
    }
}

// 卡片组件
Rectangle {
    id: card
    color: "transparent"
}

// 背景色
property color cardBg: "#2d2d2d"
