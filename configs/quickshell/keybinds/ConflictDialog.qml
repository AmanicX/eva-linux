import QtQuick
import QtQuick.Layouts
import QtQuick.Controls.Basic

FocusScope {
    id: dialog
    property var conflict: null
    property color accent: "#d06666"
    signal resolved(string mode)
    signal canceled()

    onVisibleChanged: {
        if (visible)
            Qt.callLater(function() { cancelButton.forceActiveFocus(); });
    }
    Keys.onEscapePressed: function(event) {
        canceled();
        event.accepted = true;
    }

    Rectangle {
        anchors.fill: parent
        color: "#0b0e13"
        radius: 8
        border.width: 2
        border.color: dialog.accent
        MouseArea { anchors.fill: parent }

        ColumnLayout {
            anchors.centerIn: parent
            width: Math.min(parent.width - 40, 520)
            spacing: 18

            Text {
                Layout.fillWidth: true
                text: "Shortcut conflict detected"
                color: "#fbbf24"
                font.pixelSize: 18
                font.bold: true
                horizontalAlignment: Text.AlignHCenter
            }
            Text {
                Layout.fillWidth: true
                text: dialog.conflict
                    ? ("“" + dialog.conflict.newDisplay + "” is already assigned to:\n" + dialog.conflict.conflictingTitle)
                    : ""
                textFormat: Text.PlainText
                color: "#f4f4f5"
                font.pixelSize: 14
                wrapMode: Text.Wrap
                horizontalAlignment: Text.AlignHCenter
            }
            RowLayout {
                Layout.alignment: Qt.AlignHCenter
                spacing: 12
                Button {
                    id: replaceButton
                    objectName: "replaceConflictButton"
                    text: "Replace"
                    implicitWidth: 120
                    implicitHeight: 40
                    KeyNavigation.tab: swapButton
                    KeyNavigation.backtab: cancelButton
                    Keys.onReturnPressed: clicked()
                    Keys.onEnterPressed: clicked()
                    onClicked: dialog.resolved("replace")
                    background: Rectangle {
                        radius: 8
                        color: replaceButton.hovered ? Qt.lighter(dialog.accent, 1.15) : dialog.accent
                        border.width: replaceButton.visualFocus ? 2 : 0
                        border.color: "#ffffff"
                    }
                    contentItem: Text {
                        text: replaceButton.text
                        color: "#160b0b"
                        font.bold: true
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                }
                Button {
                    id: swapButton
                    objectName: "swapConflictButton"
                    text: "Swap"
                    implicitWidth: 120
                    implicitHeight: 40
                    KeyNavigation.tab: cancelButton
                    KeyNavigation.backtab: replaceButton
                    Keys.onReturnPressed: clicked()
                    Keys.onEnterPressed: clicked()
                    onClicked: dialog.resolved("swap")
                    background: Rectangle {
                        radius: 8
                        color: swapButton.hovered ? "#3a3a46" : "#282834"
                        border.width: swapButton.visualFocus ? 2 : 1
                        border.color: swapButton.visualFocus ? "#ffffff" : "#71717a"
                    }
                    contentItem: Text {
                        text: swapButton.text
                        color: "#f4f4f5"
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                }
                Button {
                    id: cancelButton
                    objectName: "cancelConflictButton"
                    text: "Cancel"
                    implicitWidth: 120
                    implicitHeight: 40
                    KeyNavigation.tab: replaceButton
                    KeyNavigation.backtab: swapButton
                    Keys.onReturnPressed: clicked()
                    Keys.onEnterPressed: clicked()
                    onClicked: dialog.canceled()
                    background: Rectangle {
                        radius: 8
                        color: cancelButton.hovered ? "#33333a" : "transparent"
                        border.width: cancelButton.visualFocus ? 2 : 1
                        border.color: cancelButton.visualFocus ? "#ffffff" : "#71717a"
                    }
                    contentItem: Text {
                        text: cancelButton.text
                        color: "#e4e4e7"
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                }
            }
        }
    }
}
