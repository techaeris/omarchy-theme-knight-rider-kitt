import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Io
import Quickshell.Wayland

// K.I.T.T. Operations Desk — Foundation OLED Active Wallpaper Dashboard
// Mounted on WlrLayer.Bottom along the left edge of each monitor so K.I.T.T.
// remains unobstructed on the right, stays behind tiled/floating windows, and
// accepts mouse clicks directly on the exposed desktop without stealing focus.
Item {
  id: root

  property var shell: null
  property var manifest: null

  property bool hidden: false
  property bool raised: false
  property string themeName: ""
  property string forcedMode: ""
  readonly property bool themeActive: themeName.toLowerCase().replace(/\s+/g, "-").indexOf("knight-rider-kitt") === 0
  readonly property bool shown: !hidden && themeActive

  property var snapshot: null
  property real snapshotAt: 0
  property real now: Date.now()

  readonly property string currentDir: Quickshell.env("HOME") + "/.local/state/omarchy/current"
  readonly property string collectorPath: decodeURIComponent(String(Qt.resolvedUrl("collector.py")).replace(/^file:\/\//, ""))

  function topInsetFor(screenName) {
    var bar = shell ? shell.bar : null
    if (!bar || bar.barHidden || bar.position !== "top") return 32
    var size = typeof bar.barSizeFor === "function" ? bar.barSizeFor(screenName) : bar.barSize
    return size > 0 ? size : 32
  }

  // --------------------------------------------------------------- collector

  property bool stopping: false

  onShownChanged: syncCollector()
  Component.onCompleted: {
    rereadTheme()
    syncCollector()
  }

  function syncCollector() {
    restartTimer.stop()
    if (shown) {
      if (!collector.running) collector.running = true
      return
    }
    raised = false
    if (collector.running) {
      stopping = true
      collector.running = false
    }
  }

  function readSnapshot(line) {
    var text = String(line || "").trim()
    if (!text) return
    try {
      var next = JSON.parse(text)
      if (!next || typeof next !== "object") return
      root.snapshot = next
      root.snapshotAt = Date.now()
      if (root.forcedMode === "SUPER PURSUIT" && next.machine && next.machine.power_profile !== "performance") {
        root.forcedMode = ""
      } else if (root.forcedMode !== "" && root.forcedMode !== "SUPER PURSUIT") {
        root.forcedMode = ""
      }
    } catch (e) {
      console.warn("kitt-dash: unreadable snapshot line: " + e)
    }
  }

  Process {
    id: collector
    command: ["python3", root.collectorPath, "--interval", "2"]
    stdout: SplitParser { onRead: function(line) { root.readSnapshot(line) } }
    onExited: function(code) {
      var expected = root.stopping
      root.stopping = false
      if (!root.shown) return
      if (expected) Qt.callLater(root.syncCollector)
      else {
        console.warn("kitt-dash: collector exited with " + code + ", restarting in 8s")
        restartTimer.restart()
      }
    }
  }

  Timer {
    id: restartTimer
    interval: 8000
    onTriggered: if (root.shown) collector.running = true
  }

  Timer {
    interval: 1000
    repeat: true
    running: root.shown
    triggeredOnStart: true
    onTriggered: root.now = Date.now()
  }

  // ------------------------------------------------------------------- theme

  function rereadTheme() {
    nameFile.reload()
  }

  function themeChanged() {
    rereadTheme()
    settleTimer.restart()
  }

  FileView {
    id: nameFile
    path: root.currentDir + "/theme.name"
    watchChanges: true
    printErrors: false
    onFileChanged: root.themeChanged()
    onLoaded: {
      root.themeName = String(text()).trim()
      if (root.themeActive) root.hidden = false
    }
  }

  Timer {
    id: settleTimer
    interval: 1000
    onTriggered: root.rereadTheme()
  }

  // ----------------------------------------------------------------- actions

  function setDriveMode(mode) {
    var profile = "balanced"
    if (mode === "AUTO") profile = "power-saver"
    else if (mode === "NORMAL") profile = "balanced"
    else if (mode === "PURSUIT") profile = "performance"
    else if (mode === "SUPER PURSUIT") profile = "performance"
    else return

    root.forcedMode = mode
    Quickshell.execDetached(["powerprofilesctl", "set", profile])
  }

  // Hardened PID -> ancestor Hyprland window focus dispatch (with optional direct address)
  readonly property string focusScript: [
    'pid=$1',
    'addr=${2:-}',
    'if [[ $addr =~ ^0x[0-9a-fA-F]+$ ]]; then',
    '  hyprctl dispatch "hl.dsp.focus({ window = \\"address:$addr\\" })" && exit 0',
    '  exec hyprctl dispatch focuswindow "address:$addr"',
    'fi',
    'uid=$(id -u) || exit 1',
    '[[ $uid =~ ^[0-9]+$ ]] || exit 1',
    'declare -A seen=()',
    'for ((depth=0; depth<64; depth++)); do',
    '  [[ $pid =~ ^[0-9]+$ ]] && (( pid > 1 )) || exit 1',
    '  [[ -z ${seen[$pid]} ]] || exit 1',
    '  seen[$pid]=1',
    '  owner=$(stat -c %u "/proc/$pid") || exit 1',
    '  [[ $owner == "$uid" ]] || exit 1',
    '  if (( depth == 0 )); then clients=$(hyprctl clients -j) || exit 1; fi',
    '  address=$(jq -r --argjson pid "$pid" "first(.[] | select(.pid == \\$pid) | .address) // empty" <<<"$clients") || exit 1',
    '  if [[ -n $address ]]; then',
    '    [[ $address =~ ^0x[0-9a-fA-F]+$ ]] || exit 1',
    '    hyprctl dispatch "hl.dsp.focus({ window = \\"address:$address\\" })" && exit 0',
    '    exec hyprctl dispatch focuswindow "address:$address"',
    '  fi',
    '  parent=$(ps -o ppid= -p "$pid") || exit 1',
    '  [[ $parent =~ ^[[:blank:]]*([0-9]+)[[:blank:]]*$ ]] || exit 1',
    '  pid=${BASH_REMATCH[1]}',
    'done',
    'exit 1'
  ].join("\n")

  function focusAgent(pid, address) {
    var safeAddr = (typeof address === "string" && /^0x[0-9a-fA-F]+$/.test(address)) ? address : ""
    if ((!pid || pid <= 1) && !safeAddr) return
    Quickshell.execDetached(["bash", "-c", focusScript, "kitt-dash-focus", String(pid || 0), safeAddr])
    root.raised = false
  }

  // --------------------------------------------------------------------- IPC

  IpcHandler {
    target: "kitt-dash"

    function show(): void {
      root.rereadTheme()
      root.hidden = false
      root.syncCollector()
    }
    function hide(): void {
      root.hidden = true
      root.raised = false
      root.syncCollector()
    }
    function toggle(): void {
      root.hidden = !root.hidden
      root.syncCollector()
    }
    function raise(): void {
      root.rereadTheme()
      root.hidden = false
      root.raised = root.shown && !root.raised
    }
    function setMode(mode: string): void {
      root.setDriveMode(mode)
    }
    function status(): string {
      return JSON.stringify({
        shown: root.shown,
        themeActive: root.themeActive,
        hidden: root.hidden,
        raised: root.raised,
        theme: root.themeName,
        mode: root.forcedMode || (root.snapshot && root.snapshot.machine ? root.snapshot.machine.power_profile : "unknown"),
        snapshotAgeMs: root.snapshotAt > 0 ? Date.now() - root.snapshotAt : null
      })
    }
  }

  // ----------------------------------------------------------------- windows

  Variants {
    model: Quickshell.screens

    PanelWindow {
      id: window
      required property var modelData
      readonly property bool onFocusedMonitor: !!Hyprland.focusedMonitor && Hyprland.focusedMonitor.name === modelData.name
      readonly property int topOffset: root.topInsetFor(modelData.name) + 16
      readonly property int panelW: Math.max(344, Math.min(404, Math.round(modelData.width * 0.24)))

      screen: modelData
      visible: root.shown
      anchors { top: true; bottom: true; left: true }
      margins { top: window.topOffset; bottom: 18; left: 18 }
      implicitWidth: window.panelW
      exclusionMode: ExclusionMode.Ignore
      color: "transparent"

      WlrLayershell.namespace: "kitt-dash"
      WlrLayershell.layer: root.raised ? WlrLayer.Overlay : WlrLayer.Bottom
      WlrLayershell.keyboardFocus: root.raised && window.onFocusedMonitor ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None

      DashView {
        anchors.fill: parent
        focus: root.raised
        Keys.onEscapePressed: root.raised = false

        snapshot: root.snapshot
        now: root.now
        shown: root.shown
        raised: root.raised
        forcedMode: root.forcedMode

        onSelectMode: function(mode) { root.setDriveMode(mode) }
        onFocusAgent: function(pid, address) { root.focusAgent(pid, address) }
        onDismissed: root.raised = false
      }
    }
  }
}
