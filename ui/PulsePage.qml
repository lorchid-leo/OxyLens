import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: root
    color: "transparent"
    
    property color cardBg: "#2d2d2d"
    property color accentColor: "#FF69B4"
    
    ScrollView {
        anchors.fill: parent
        contentWidth: availableWidth
        
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 10
            spacing: 20
            
            // 标题
            Text {
                text: "脉搏 (Pulse) 分析"
                font.pixelSize: 24
                font.bold: true
                color: "#ffffff"
            }
            
            // 统计卡片
            RowLayout {
                Layout.fillWidth: true
                spacing: 15
                
                StatCard {
                    title: "平均脉率"
                    value: mean
                    unit: "BPM"
                    color: accentColor
                }
                
                StatCard {
                    title: "最低脉率"
                    value: minVal
                    unit: "BPM"
                    color: "#4169E1"
                }
                
                StatCard {
                    title: "最高脉率"
                    value: maxVal
                    unit: "BPM"
                    color: "#FF4500"
                }
                
                StatCard {
                    title: "变异系数"
                    value: cv
                    unit: ""
                    color: "#888888"
                }
            }
            
            // 脉搏图表区域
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
                            text: "脉率变化趋势"
                            font.pixelSize: 16
                            font.bold: true
                            color: accentColor
                        }
                        
                        Rectangle {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            color: "#1e1e1e"
                            radius: 8
                            
                            Image {
                                id: pulseChart
                                anchors.fill: parent
                                anchors.margins: 10
                                visible: false
                                fillMode: Image.PreserveAspectFit
                            }
                            
                            Text {
                                anchors.centerIn: parent
                                text: "脉率趋势图\n(导出报告后可见)"
                                font.pixelSize: 14
                                color: "#555555"
                                horizontalAlignment: Text.AlignHCenter
                                visible: !pulseChart.visible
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
                                    color: "#4169E1"
                                    radius: 2
                                }
                                
                                Text {
                                    text: "心动过缓阈值 (<50 BPM)"
                                    font.pixelSize: 12
                                    color: "#888888"
                                }
                            }
                            
                            RowLayout {
                                spacing: 5
                                
                                Rectangle {
                                    width: 20
                                    height: 4
                                    color: "#FF4500"
                                    radius: 2
                                }
                                
                                Text {
                                    text: "心动过速阈值 (>100 BPM)"
                                    font.pixelSize: 12
                                    color: "#888888"
                                }
                            }
                        }
                    }
                }
            }
            
            // 事件统计
            RowLayout {
                Layout.fillWidth: true
                spacing: 15
                
                // 心动过缓
                Card {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 120
                    
                    Rectangle {
                        anchors.fill: parent
                        color: cardBg
                        radius: 12
                        
                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: 15
                            spacing: 10
                            
                            RowLayout {
                                spacing: 10
                                
                                Text {
                                    text: "💫"
                                    font.pixelSize: 24
                                }
                                
                                Text {
                                    text: "心动过缓"
                                    font.pixelSize: 16
                                    font.bold: true
                                    color: "#4169E1"
                                }
                            }
                            
                            Text {
                                text: bradycardiaCount + " 次"
                                font.pixelSize: 32
                                font.bold: true
                                color: "#4169E1"
                            }
                            
                            Text {
                                text: "脉率 < 50 BPM"
                                font.pixelSize: 12
                                color: "#666666"
                            }
                        }
                    }
                }
                
                // 心动过速
                Card {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 120
                    
                    Rectangle {
                        anchors.fill: parent
                        color: cardBg
                        radius: 12
                        
                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: 15
                            spacing: 10
                            
                            RowLayout {
                                spacing: 10
                                
                                Text {
                                    text: "🔥"
                                    font.pixelSize: 24
                                }
                                
                                Text {
                                    text: "心动过速"
                                    font.pixelSize: 16
                                    font.bold: true
                                    color: "#FF4500"
                                }
                            }
                            
                            Text {
                                text: tachycardiaCount + " 次"
                                font.pixelSize: 32
                                font.bold: true
                                color: "#FF4500"
                            }
                            
                            Text {
                                text: "脉率 > 100 BPM"
                                font.pixelSize: 12
                                color: "#666666"
                            }
                        }
                    }
                }
            }
            
            // 解读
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
                            color: accentColor
                        }
                        
                        Text {
                            text: interpretation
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
    property real cv: 0
    property int bradycardiaCount: 0
    property int tachycardiaCount: 0
    property string interpretation: "请先加载数据文件"
    
    function update(summary) {
        if (!summary || !summary.pulse) return
        
        var pulse = summary.pulse
        mean = pulse.mean || 0
        minVal = pulse.min || 0
        maxVal = pulse.max || 0
        cv = pulse.CV || 0
        bradycardiaCount = pulse.bradycardia_count || 0
        tachycardiaCount = pulse.tachycardia_count || 0
        
        // 生成解读
        var totalEvents = bradycardiaCount + tachycardiaCount
        if (totalEvents === 0) {
            interpretation = "心率变异性良好，无明显心动过速或过缓，心率调节能力正常。请继续保持健康生活方式，规律作息有助于心脏健康。"
        } else if (totalEvents <= 3) {
            interpretation = "检测到少量心率异常事件，可能与睡眠阶段转换或梦境相关。如频繁出现或伴随不适，建议进行Holter心电图检查。"
        } else if (totalEvents <= 10) {
            interpretation = "检测到一定数量的心率异常事件，可能与呼吸事件相关。建议记录症状日记，减少咖啡因和酒精摄入。"
        } else {
            interpretation = "心率异常事件较为频繁，可能存在心律失常风险。建议进行心电图检查，咨询心血管专科医生评估原因。"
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
                    text: sValue.toFixed(sUnit === "" ? 4 : 1)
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
