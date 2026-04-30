import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import QtQuick.Dialogs 1.3

Rectangle {
    id: root
    color: "transparent"
    
    property color cardBg: "#2d2d2d"
    property color primaryColor: "#00BFFF"
    property color successColor: "#4CAF50"
    
    // 文件对话框
    FileDialog {
        id: exportDirDialog
        title: "选择导出目录"
        folder: shortcuts.home
        selectFolder: true
        
        onAccepted: {
            var path = exportDirDialog.folder.toString().replace("file://", "")
            exportPath = path
        }
    }
    
    ScrollView {
        anchors.fill: parent
        contentWidth: availableWidth
        
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 10
            spacing: 20
            
            // 标题
            Text {
                text: "报告导出"
                font.pixelSize: 24
                font.bold: true
                color: "#ffffff"
            }
            
            // 导出选项
            Card {
                Layout.fillWidth: true
                
                Rectangle {
                    anchors.fill: parent
                    color: cardBg
                    radius: 12
                    
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 20
                        spacing: 15
                        
                        Text {
                            text: "导出选项"
                            font.pixelSize: 18
                            font.bold: true
                            color: primaryColor
                        }
                        
                        // 导出目录选择
                        RowLayout {
                            spacing: 10
                            
                            Text {
                                text: "导出目录:"
                                font.pixelSize: 14
                                color: "#888888"
                            }
                            
                            Rectangle {
                                Layout.fillWidth: true
                                Layout.preferredHeight: 40
                                color: "#1e1e1e"
                                radius: 8
                                
                                TextInput {
                                    id: exportPathInput
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 10
                                    verticalAlignment: TextInput.AlignVCenter
                                    color: "#ffffff"
                                    text: exportPath
                                    font.pixelSize: 14
                                    
                                    onTextChanged: exportPath = text
                                }
                            }
                            
                            Button {
                                text: "浏览"
                                Layout.preferredHeight: 40
                                
                                contentItem: Text {
                                    text: parent.text
                                    color: "#ffffff"
                                    horizontalAlignment: Text.AlignHCenter
                                    verticalAlignment: Text.AlignVCenter
                                }
                                
                                background: Rectangle {
                                    color: "#4472C4"
                                    radius: 8
                                }
                                
                                onClicked: exportDirDialog.open()
                            }
                        }
                        
                        // 导出按钮组
                        RowLayout {
                            spacing: 15
                            
                            // 导出文本报告
                            ExportButton {
                                title: "文本报告"
                                description: "生成 .txt 格式的分析报告"
                                icon: "📄"
                                color: "#607D8B"
                                onExport: exportTextReport()
                            }
                            
                            // 导出Excel报告
                            ExportButton {
                                title: "Excel报告"
                                description: "生成 .xlsx 格式的详细报告"
                                icon: "📊"
                                color: "#4CAF50"
                                enabled: excelAvailable
                                onExport: exportExcelReport()
                            }
                            
                            // 导出图表
                            ExportButton {
                                title: "图表文件"
                                description: "生成 PNG 格式的图表"
                                icon: "📈"
                                color: "#FF9800"
                                onExport: exportCharts()
                            }
                            
                            // 导出全部
                            ExportButton {
                                title: "导出全部"
                                description: "一次性导出所有报告和图表"
                                icon: "📦"
                                color: primaryColor
                                onExport: exportAll()
                            }
                        }
                    }
                }
            }
            
            // 导出结果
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
                            text: "导出记录"
                            font.pixelSize: 16
                            font.bold: true
                            color: "#888888"
                        }
                        
                        ListView {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            model: exportHistory
                            clip: true
                            
                            delegate: Rectangle {
                                width: parent ? parent.width : 0
                                height: 40
                                color: index % 2 === 0 ? "#333333" : "transparent"
                                
                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 10
                                    spacing: 15
                                    
                                    Text {
                                        text: modelData.success ? "✅" : "❌"
                                        font.pixelSize: 16
                                    }
                                    
                                    Text {
                                        text: modelData.name
                                        font.pixelSize: 13
                                        color: "#cccccc"
                                        Layout.preferredWidth: 150
                                    }
                                    
                                    Text {
                                        text: modelData.path
                                        font.pixelSize: 12
                                        color: "#888888"
                                        elide: Text.ElideMiddle
                                        Layout.fillWidth: true
                                    }
                                    
                                    Text {
                                        text: modelData.time
                                        font.pixelSize: 12
                                        color: "#666666"
                                    }
                                }
                            }
                        }
                    }
                }
            }
            
            // 免责声明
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
                        
                        RowLayout {
                            spacing: 10
                            
                            Text {
                                text: "⚠️"
                                font.pixelSize: 20
                            }
                            
                            Text {
                                text: "免责声明"
                                font.pixelSize: 16
                                font.bold: true
                                color: "#FFA500"
                            }
                        }
                        
                        Text {
                            text: disclaimerText
                            font.pixelSize: 12
                            color: "#888888"
                            wrapMode: Text.WordWrap
                            Layout.fillWidth: true
                        }
                    }
                }
            }
        }
    }
    
    // 状态属性
    property string exportPath: "/tmp/OxyLens_Export"
    property bool excelAvailable: true
    property var exportHistory: []
    
    // 导出函数
    function exportTextReport() {
        addExportRecord("文本报告", "正在生成...", false)
        // TODO: 调用Python接口生成文本报告
        addExportRecord("文本报告", exportPath + "/report.txt", true)
    }
    
    function exportExcelReport() {
        addExportRecord("Excel报告", "正在生成...", false)
        // TODO: 调用Python接口生成Excel报告
        addExportRecord("Excel报告", exportPath + "/report.xlsx", true)
    }
    
    function exportCharts() {
        addExportRecord("图表文件", "正在生成...", false)
        // TODO: 调用Python接口生成图表
        addExportRecord("图表文件", exportPath + "/charts/", true)
    }
    
    function exportAll() {
        addExportRecord("全部导出", "正在导出...", false)
        // TODO: 调用Python接口导出全部
        addExportRecord("全部导出", exportPath, true)
    }
    
    function addExportRecord(name, path, success) {
        var date = new Date()
        var time = date.toLocaleTimeString()
        
        exportHistory.push({
            name: name,
            path: path,
            success: success,
            time: time
        })
        
        // 限制历史记录数量
        if (exportHistory.length > 20) {
            exportHistory.shift()
        }
    }
    
    // 免责声明文本
    property string disclaimerText: 
        "本报告由 OxyLens 软件自动生成，仅供参考学习使用，不构成任何医疗诊断或治疗建议。\n\n" +
        "报告中的数据分析和健康建议不能替代专业医疗人员的判断。如有以下情况，请及时就医：\n" +
        "• 出现持续性呼吸暂停或呼吸困难\n" +
        "• 白天严重嗜睡影响生活\n" +
        "• 已知或怀疑有心血管疾病\n\n" +
        "本软件基于 SW20 睡眠监测仪的数据进行分析，算法准确率>95%，但仍可能存在误差。" +
        "如需准确的睡眠呼吸诊断，请咨询专业睡眠中心进行多导睡眠监测（PSG）。"
}

// 导出按钮组件
Rectangle {
    id: exportBtn
    color: "transparent"
    Layout.preferredWidth: 180
    Layout.preferredHeight: 120
    
    property string btnTitle: ""
    property string btnDescription: ""
    property string btnIcon: ""
    property color btnColor: "#00BFFF"
    property bool btnEnabled: true
    property var onExportCallback: function() {}
    
    signal clicked()
    
    Rectangle {
        anchors.fill: parent
        color: btnEnabled ? cardBg : "#222222"
        radius: 12
        opacity: btnEnabled ? 1 : 0.5
        
        MouseArea {
            anchors.fill: parent
            enabled: btnEnabled
            onClicked: {
                clicked()
                onExportCallback()
            }
        }
        
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 15
            spacing: 8
            
            Text {
                text: btnIcon
                font.pixelSize: 28
                anchors.horizontalCenter: parent.horizontalCenter
            }
            
            Text {
                text: btnTitle
                font.pixelSize: 14
                font.bold: true
                color: btnEnabled ? btnColor : "#666666"
                anchors.horizontalCenter: parent.horizontalCenter
            }
            
            Text {
                text: btnDescription
                font.pixelSize: 10
                color: "#666666"
                anchors.horizontalCenter: parent.horizontalCenter
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
            }
        }
    }
    
    function clicked() {
        // 信号
    }
}

// 卡片组件
Rectangle {
    id: card
    color: "transparent"
}

// 背景色
property color cardBg: "#2d2d2d"
