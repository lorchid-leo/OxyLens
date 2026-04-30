import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import QtQuick.Window 2.15
import QtQuick.Dialogs 1.3
import QtQuick.Controls.Material 2.15
import OxyLens 1.0

ApplicationWindow {
    id: mainWindow
    visible: true
    width: 1200
    height: 800
    minimumWidth: 900
    minimumHeight: 600
    title: "OxyLens - SW20睡眠数据分析"
    
    // 深色主题颜色
    property color bgColor: "#1e1e1e"
    property color cardBg: "#2d2d2d"
    property color primaryColor: "#00BFFF"
    property color accentColor: "#FF69B4"
    property color warningColor: "#FF6B6B"
    property color successColor: "#4CAF50"
    property color textColor: "#ffffff"
    property color subTextColor: "#aaaaaa"
    
    // 整体背景
    background: Rectangle {
        color: bgColor
    }
    
    // OxyLens桥接对象
    OxyLensBridge {
        id: oxyLensBridge
        
        onAnalysisStarted: {
            loadingIndicator.visible = true
            statusText.text = "正在分析..."
        }
        
        onAnalysisCompleted: {
            loadingIndicator.visible = false
            statusText.text = "分析完成"
            updateUI(summary)
        }
        
        onAnalysisError: {
            loadingIndicator.visible = false
            statusText.text = "错误: " + error
            errorDialog.text = error
            errorDialog.visible = true
        }
    }
    
    // 主布局
    RowLayout {
        anchors.fill: parent
        spacing: 0
        
        // 左侧导航栏
        Rectangle {
            Layout.preferredWidth: 220
            Layout.fillHeight: true
            color: cardBg
            
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 15
                spacing: 10
                
                // Logo区域
                Rectangle {
                    Layout.preferredHeight: 80
                    color: "transparent"
                    
                    ColumnLayout {
                        anchors.centerIn: parent
                        spacing: 5
                        
                        Text {
                            text: "OxyLens"
                            font.pixelSize: 28
                            font.bold: true
                            color: primaryColor
                            anchors.horizontalCenter: parent.horizontalCenter
                        }
                        
                        Text {
                            text: "氧镜"
                            font.pixelSize: 14
                            color: subTextColor
                            anchors.horizontalCenter: parent.horizontalCenter
                        }
                    }
                }
                
                // 导航按钮
                ListModel {
                    id: navModel
                    ListElement { name: "概览"; icon: "dashboard"; page: "overview" }
                    ListElement { name: "血氧分析"; icon: "water_drop"; page: "spo2" }
                    ListElement { name: "脉搏分析"; icon: "favorite"; page: "pulse" }
                    ListElement { name: "呼吸事件"; icon: "air"; page: "ahi" }
                    ListElement { name: "报告导出"; icon: "description"; page: "report" }
                }
                
                // 导航列表
                Repeater {
                    model: navModel
                    
                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 50
                        color: navList.currentIndex === index ? primaryColor + "30" : "transparent"
                        radius: 8
                        
                        MouseArea {
                            anchors.fill: parent
                            onClicked: navList.currentIndex = index
                        }
                        
                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 15
                            spacing: 12
                            
                            Text {
                                text: name
                                font.pixelSize: 16
                                color: navList.currentIndex === index ? primaryColor : textColor
                            }
                        }
                    }
                }
                
                Item { Layout.fillHeight: true }
                
                // 打开文件按钮
                Button {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    text: "打开文件"
                    font.pixelSize: 14
                    
                    contentItem: Text {
                        text: parent.text
                        color: textColor
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                    
                    background: Rectangle {
                        color: primaryColor
                        radius: 8
                    }
                    
                    onClicked: fileDialog.open()
                }
            }
        }
        
        // 右侧内容区
        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            color: bgColor
            
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 20
                spacing: 20
                
                // 顶部状态栏
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 50
                    color: cardBg
                    radius: 8
                    
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 20
                        anchors.rightMargin: 20
                        
                        Text {
                            id: statusText
                            text: fileLoaded ? "文件已加载: " + currentFileName : "请打开SW20 .bin文件"
                            font.pixelSize: 14
                            color: subTextColor
                        }
                        
                        Item { Layout.fillWidth: true }
                        
                        Text {
                            text: currentFileName
                            font.pixelSize: 14
                            color: primaryColor
                            visible: fileLoaded
                        }
                    }
                }
                
                // 内容区域（堆叠视图）
                StackLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    currentIndex: navList.currentIndex
                    
                    // 0: 概览页面
                    OverviewPage {
                        id: overviewPage
                    }
                    
                    // 1: 血氧分析页面
                    SpO2Page {
                        id: spo2Page
                    }
                    
                    // 2: 脉搏分析页面
                    PulsePage {
                        id: pulsePage
                    }
                    
                    // 3: AHI页面
                    AHIPage {
                        id: ahiPage
                    }
                    
                    // 4: 报告导出页面
                    ReportPage {
                        id: reportPage
                    }
                }
            }
        }
    }
    
    // 文件对话框
    FileDialog {
        id: fileDialog
        title: "选择SW20 .bin文件"
        folder: shortcuts.home
        nameFilters: ["BIN files (*.bin)", "All files (*)"]
        
        onAccepted: {
            var path = fileUrl.toString().replace("file://", "")
            currentFileName = path.split("/").pop()
            oxyLensBridge.loadFile(path)
        }
    }
    
    // 错误对话框
    MessageDialog {
        id: errorDialog
        title: "错误"
        standardButtons: StandardButton.Ok
    }
    
    // 加载指示器
    Rectangle {
        id: loadingIndicator
        visible: false
        anchors.centerIn: parent
        width: 100
        height: 100
        color: "#aa1e1e1e"
        radius: 10
        
        ColumnLayout {
            anchors.centerIn: parent
            spacing: 10
            
            BusyIndicator {
                Layout.alignment: Qt.AlignHCenter
                running: true
                Material.accent: primaryColor
            }
            
            Text {
                text: "分析中..."
                color: textColor
                anchors.horizontalCenter: parent.horizontalCenter
            }
        }
    }
    
    // 全局状态
    property bool fileLoaded: false
    property string currentFileName: ""
    property var analysisData: null
    
    // 更新UI函数
    function updateUI(summary) {
        fileLoaded = true
        analysisData = summary
        
        overviewPage.update(summary)
        spo2Page.update(summary)
        pulsePage.update(summary)
        ahiPage.update(summary)
        reportPage.update(summary)
    }
    
    // 导航列表代理
    ListView {
        id: navList
        visible: false
    }
    
    Component.onCompleted: {
        navList.currentIndex = 0
    }
}
