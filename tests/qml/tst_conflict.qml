import QtQuick
import QtTest
import "../../configs/quickshell/keybinds" as Eva

TestCase {
    id: test
    name: "ConflictDialog"
    when: windowShown
    width: 800
    height: 600
    visible: true

    Eva.ConflictDialog {
        id: dialog
        anchors.fill: parent
        visible: false
        conflict: ({newDisplay: "Super + E", conflictingKey: "Super + E", conflictingTitle: "Files"})
    }
    SignalSpy { id: resolved; target: dialog; signalName: "resolved" }
    SignalSpy { id: canceled; target: dialog; signalName: "canceled" }

    function init() {
        resolved.clear();
        canceled.clear();
        dialog.visible = true;
        tryVerify(function() { return findChild(dialog, "cancelConflictButton").activeFocus; });
    }
    function cleanup() { dialog.visible = false; }

    function test_escape_cancels_without_resolving() {
        keyClick(Qt.Key_Escape);
        compare(canceled.count, 1);
        compare(resolved.count, 0);
    }
    function test_tab_cycles_and_space_activates_replace() {
        keyClick(Qt.Key_Tab);
        verify(findChild(dialog, "replaceConflictButton").activeFocus);
        keyClick(Qt.Key_Space);
        compare(resolved.count, 1);
        compare(resolved.signalArguments[0][0], "replace");
    }
    function test_shift_tab_selects_swap_and_enter_activates() {
        keyClick(Qt.Key_Backtab, Qt.ShiftModifier);
        verify(findChild(dialog, "swapConflictButton").activeFocus);
        keyClick(Qt.Key_Return);
        compare(resolved.count, 1);
        compare(resolved.signalArguments[0][0], "swap");
    }
}
