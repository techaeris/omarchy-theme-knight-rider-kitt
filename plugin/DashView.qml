import QtQuick
import qs.Commons

// Foundation OLED K.I.T.T. Active Wallpaper Dashboard UI
// Carbon Dash (#0A0607) with razor-thin Smoked Ruby (#261012) borders,
// Scanner Red (#E50914) / Laser Crimson (#FF2A2A) voice box & mode pills,
// live system telemetry, and clickable Antigravity / agent rows.
Item {
  id: root

  property var snapshot: null
  property real now: Date.now()
  property bool shown: false
  property bool raised: false
  property string forcedMode: ""

  signal selectMode(string mode)
  signal focusAgent(int pid, string address)
  signal dismissed()

  // Foundation OLED Palette
  readonly property color trueVoid: "#000000"
  readonly property color carbonDash: "#0A0607"
  readonly property color smokedRuby: "#261012"
  readonly property color consoleSilver: "#E5E5E5"
  readonly property color gunmetalAsh: "#7A6F70"
  readonly property color scannerRed: "#E50914"
  readonly property color laserCrimson: "#FF2A2A"
  readonly property color tailLight: "#8A0308"
  readonly property color dashAmber: "#D97706"
  readonly property color telemetryGreen: "#22C55E"

  readonly property string monoFont: {
    var fams = Qt.fontFamilies()
    var pref = ["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono", "DejaVu Sans Mono"]
    for (var i = 0; i < pref.length; i++) if (fams.indexOf(pref[i]) !== -1) return pref[i]
    return "monospace"
  }

  readonly property var machine: snapshot && snapshot.machine ? snapshot.machine : null
  readonly property string machineLabel: {
    var raw = (machine && machine.model) ? String(machine.model)
      : (snapshot && snapshot.model) ? String(snapshot.model)
      : (snapshot && snapshot.host) ? String(snapshot.host)
      : "SYSTEM"
    raw = raw.trim()
    return raw ? raw.toUpperCase() : "SYSTEM"
  }
  readonly property var agents: snapshot && snapshot.agents ? snapshot.agents : []
  readonly property var usage: snapshot && snapshot.usage ? snapshot.usage : []
  readonly property var topProcs: machine && machine.top ? machine.top : []

  readonly property string activeMode: {
    if (forcedMode !== "") return forcedMode
    var p = machine && machine.power_profile ? String(machine.power_profile) : "balanced"
    if (p === "power-saver") return "AUTO"
    if (p === "performance") return "PURSUIT"
    return "NORMAL"
  }

  readonly property real cpuPct: machine && machine.cpu_pct !== null && machine.cpu_pct !== undefined ? Number(machine.cpu_pct) : 0
  readonly property real memPct: machine && machine.mem_total > 0 ? (machine.mem_used / machine.mem_total) * 100.0 : 0
  readonly property real tempC: machine && machine.temp_c !== null && machine.temp_c !== undefined ? Number(machine.temp_c) : -1
  readonly property var bat: machine && machine.battery ? machine.battery : null
  readonly property var fans: machine && machine.fans_rpm ? machine.fans_rpm : []
  readonly property bool fansSpinning: fans.some(function(r) { return Number(r) > 0 })
  readonly property bool audioLive: !!(machine && machine.audio_active)
  readonly property bool agentBusy: agents.some(function(a) { return a && Number(a.cpu_pct) >= 3.0 })

  function two(n) { return (n < 10 ? "0" : "") + n }
  function clockStr() {
    var d = new Date(now)
    return two(d.getHours()) + ":" + two(d.getMinutes()) + ":" + two(d.getSeconds())
  }
  function gbStr(bytes) {
    return (Number(bytes || 0) / (1024 * 1024 * 1024)).toFixed(1)
  }
  function mbStr(bytes) {
    var n = Number(bytes || 0)
    if (n >= 1024 * 1024 * 1024) return (n / (1024 * 1024 * 1024)).toFixed(1) + "G"
    return Math.round(n / (1024 * 1024)) + "M"
  }
  function spanStr(sec) {
    var s = Math.max(0, Math.floor(Number(sec || 0)))
    var m = Math.floor(s / 60)
    if (m < 1) return "<1m"
    if (m < 60) return m + "m"
    var h = Math.floor(m / 60)
    return h + "h " + two(m % 60) + "m"
  }
  function compactTok(n) {
    n = Number(n || 0)
    if (n >= 1e6) return (n / 1e6).toFixed(1) + "M"
    if (n >= 1e3) return Math.round(n / 1e3) + "K"
    return String(n)
  }

  // Classic 3-Column K.I.T.T. Voice Synthesis Oscillator:
  // Stronger idle presence (3-5 lit red LED bars out of 7) and energetic 5-7 bars when active.
  property int synthTick: 0
  readonly property var synthWaveActive: [5, 7, 6, 7, 5, 6, 7, 6, 5, 7, 6, 5]
  readonly property var synthWaveIdle:   [3, 4, 5, 4, 3, 5, 4, 3, 4, 5, 4, 3]
  readonly property int centerBars: (audioLive || agentBusy || activeMode === "SUPER PURSUIT")
    ? synthWaveActive[synthTick % synthWaveActive.length]
    : synthWaveIdle[synthTick % synthWaveIdle.length]
  readonly property int sideBars: Math.max(2, centerBars - ((synthTick % 3 === 0) ? 1 : 2))

  Timer {
    interval: (root.audioLive || root.agentBusy) ? 140 : 230
    repeat: true
    running: root.shown
    onTriggered: root.synthTick = (root.synthTick + 1) % 24
  }

  // Mini Header Larson Scanner
  property int scanIdx: 0
  readonly property var scanSeq: [0, 1, 2, 3, 4, 5, 4, 3, 2, 1]
  Timer {
    interval: 145
    repeat: true
    running: root.shown
    onTriggered: root.scanIdx = (root.scanIdx + 1) % root.scanSeq.length
  }

  // Precision Segmented LED Gauge
  component LedBar: Row {
    property real pct: 0
    property int segments: 18
    property color activeColor: root.scannerRed
    property color peakColor: root.laserCrimson
    spacing: 3
    height: 7

    readonly property int litCount: Math.round(Math.max(0, Math.min(100, pct)) / 100.0 * segments)

    Repeater {
      model: segments
      Rectangle {
        required property int index
        readonly property bool isLit: index < parent.litCount
        width: Math.max(4, Math.floor((parent.width - (segments - 1) * parent.spacing) / segments))
        height: parent.height
        radius: 1
        color: !isLit ? "#160708"
          : (index >= segments - 3 ? parent.peakColor : parent.activeColor)
      }
    }
  }

  // Main Carbon Dash Container
  Rectangle {
    id: consoleFrame
    anchors.fill: parent
    radius: 8
    color: Qt.rgba(10 / 255, 6 / 255, 7 / 255, root.raised ? 0.98 : 0.93)
    border.width: 1
    border.color: root.raised ? root.scannerRed : root.smokedRuby

    // Top razor Scanner Red hairline
    Rectangle {
      anchors { top: parent.top; left: parent.left; right: parent.right; leftMargin: 12; rightMargin: 12 }
      height: 2
      gradient: Gradient {
        orientation: Gradient.Horizontal
        GradientStop { position: 0.0; color: "transparent" }
        GradientStop { position: 0.25; color: root.scannerRed }
        GradientStop { position: 0.50; color: root.laserCrimson }
        GradientStop { position: 0.75; color: root.scannerRed }
        GradientStop { position: 1.0; color: "transparent" }
      }
    }

    Column {
      id: contentCol
      anchors { fill: parent; margins: 14 }
      spacing: 10

      // ================================================================ 1. HEADER STRIP
      Rectangle {
        width: parent.width
        height: 54
        radius: 5
        color: root.trueVoid
        border.width: 1
        border.color: root.smokedRuby

        Column {
          anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; leftMargin: 10; rightMargin: 10 }
          spacing: 5

          Item {
            width: parent.width
            height: 15

            Rectangle {
              id: statusDot
              width: 7
              height: 7
              radius: 4
              anchors.left: parent.left
              anchors.verticalCenter: parent.verticalCenter
              color: (root.tempC >= 90) ? root.laserCrimson
                : (root.tempC >= 78) ? root.dashAmber
                : root.telemetryGreen
            }

            Text {
              anchors { left: statusDot.right; leftMargin: 7; right: parent.right; verticalCenter: parent.verticalCenter }
              text: "KNIGHT INDUSTRIES TWO THOUSAND"
              textFormat: Text.PlainText
              color: root.consoleSilver
              font.family: root.monoFont
              font.pixelSize: 11
              font.weight: Font.Bold
              font.letterSpacing: 1.0
              elide: Text.ElideRight
            }
          }

          Item {
            width: parent.width
            height: 14

            Text {
              anchors { left: parent.left; verticalCenter: parent.verticalCenter }
              text: "// K.I.T.T. OPERATIONS"
              textFormat: Text.PlainText
              color: root.scannerRed
              font.family: root.monoFont
              font.pixelSize: 10
              font.weight: Font.Bold
              font.letterSpacing: 1.3
            }

            Row {
              anchors { right: parent.right; verticalCenter: parent.verticalCenter }
              spacing: 2
              Repeater {
                model: 6
                Rectangle {
                  required property int index
                  readonly property int head: root.scanSeq[root.scanIdx % root.scanSeq.length]
                  width: 9
                  height: 4
                  radius: 1
                  color: index === head ? root.laserCrimson
                    : Math.abs(index - head) === 1 ? root.tailLight
                    : "#160708"
                }
              }
            }
          }
        }
      }

      // ================================================================ 2. VOICE SYNTHESIS BOX
      Rectangle {
        width: parent.width
        height: 126
        radius: 5
        color: root.trueVoid
        border.width: 1
        border.color: root.smokedRuby

        Item {
          anchors { top: parent.top; left: parent.left; right: parent.right; topMargin: 8; leftMargin: 10; rightMargin: 10 }
          height: 14

          Text {
            anchors { left: parent.left; verticalCenter: parent.verticalCenter }
            text: "VOICE SYNTHESIS"
            textFormat: Text.PlainText
            color: root.gunmetalAsh
            font.family: root.monoFont
            font.pixelSize: 10
            font.weight: Font.Bold
            font.letterSpacing: 1.4
          }

          Text {
            anchors { right: parent.right; verticalCenter: parent.verticalCenter }
            text: root.audioLive ? "AUDIO LINK" : root.agentBusy ? "AI ACTIVE" : root.clockStr()
            textFormat: Text.PlainText
            color: root.audioLive ? root.laserCrimson : root.agentBusy ? root.dashAmber : root.gunmetalAsh
            font.family: root.monoFont
            font.pixelSize: 10
            font.weight: Font.Bold
            font.letterSpacing: 1.0
          }
        }

        // Subtle crimson ambient glow behind the 3-column LED array
        Rectangle {
          anchors.horizontalCenter: parent.horizontalCenter
          anchors.bottom: parent.bottom
          anchors.bottomMargin: 14
          width: 196
          height: 82
          radius: 8
          color: Qt.rgba(229 / 255, 9 / 255, 20 / 255, root.audioLive || root.agentBusy ? 0.14 : 0.08)
        }

        // Classic 3-Column Glowing Scanner Red Voice Modulator (3-5 bars idle, 5-7 active)
        Row {
          anchors.horizontalCenter: parent.horizontalCenter
          anchors.bottom: parent.bottom
          anchors.bottomMargin: 12
          spacing: 14

          Repeater {
            model: 3
            Rectangle {
              id: voiceCol
              required property int index
              readonly property bool isCenter: index === 1
              readonly property int lit: isCenter ? root.centerBars : root.sideBars
              readonly property int startRow: Math.floor((7 - lit) / 2)
              readonly property int endRow: startRow + lit - 1
              width: isCenter ? 56 : 46
              height: 84
              radius: 3
              color: "#050203"
              border.width: 1
              border.color: root.smokedRuby

              Column {
                anchors.centerIn: parent
                spacing: 3

                Repeater {
                  model: 7
                  Rectangle {
                    required property int index
                    readonly property bool isOn: index >= voiceCol.startRow && index <= voiceCol.endRow
                    readonly property int dist: Math.abs(index - 3)
                    width: voiceCol.width - 12
                    height: 8
                    radius: 1.5
                    color: !isOn ? "#150607"
                      : dist === 0 ? root.laserCrimson
                      : dist <= 2 ? root.scannerRed
                      : root.tailLight
                    Behavior on color { ColorAnimation { duration: Style.duration(100) } }
                  }
                }
              }
            }
          }
        }
      }

      // ================================================================ 3. CLICKABLE MODE PILLS
      Rectangle {
        width: parent.width
        height: 92
        radius: 5
        color: root.trueVoid
        border.width: 1
        border.color: root.smokedRuby

        Column {
          anchors { fill: parent; margins: 9 }
          spacing: 7

          Item {
            width: parent.width
            height: 14

            Text {
              id: driveProfileLabel
              anchors { right: parent.right; verticalCenter: parent.verticalCenter }
              text: root.machine && root.machine.power_profile ? String(root.machine.power_profile).toUpperCase() : "BALANCED"
              textFormat: Text.PlainText
              color: root.activeMode === "PURSUIT" || root.activeMode === "SUPER PURSUIT"
                ? root.laserCrimson
                : root.activeMode === "AUTO" ? root.telemetryGreen : root.dashAmber
              font.family: root.monoFont
              font.pixelSize: 10
              font.weight: Font.Bold
            }

            Text {
              anchors { left: parent.left; right: driveProfileLabel.left; rightMargin: 8; verticalCenter: parent.verticalCenter }
              text: "DRIVE MODE // " + root.machineLabel + " POWER"
              textFormat: Text.PlainText
              color: root.gunmetalAsh
              font.family: root.monoFont
              font.pixelSize: 10
              font.weight: Font.Bold
              font.letterSpacing: 1.2
              elide: Text.ElideRight
            }
          }

          Grid {
            width: parent.width
            columns: 2
            rowSpacing: 6
            columnSpacing: 6

            Repeater {
              model: ["AUTO", "NORMAL", "PURSUIT", "SUPER PURSUIT"]
              Rectangle {
                id: modePill
                required property string modelData
                readonly property bool isActive: root.activeMode === modelData
                width: Math.floor((parent.width - 6) / 2)
                height: 26
                radius: 4
                color: isActive ? root.scannerRed : (pillMouse.containsMouse ? "#190709" : root.carbonDash)
                border.width: 1
                border.color: isActive ? root.laserCrimson : (pillMouse.containsMouse ? root.scannerRed : root.smokedRuby)

                Behavior on color { ColorAnimation { duration: Style.duration(140) } }

                Text {
                  anchors.centerIn: parent
                  text: modePill.modelData
                  textFormat: Text.PlainText
                  color: modePill.isActive ? root.consoleSilver : (pillMouse.containsMouse ? root.consoleSilver : root.gunmetalAsh)
                  font.family: root.monoFont
                  font.pixelSize: 10
                  font.weight: Font.Bold
                  font.letterSpacing: 1.2
                }

                MouseArea {
                  id: pillMouse
                  anchors.fill: parent
                  hoverEnabled: true
                  cursorShape: Qt.PointingHandCursor
                  onClicked: root.selectMode(modePill.modelData)
                }
              }
            }
          }
        }
      }

      // ================================================================ 4. SYSTEMS TELEMETRY
      Rectangle {
        width: parent.width
        height: 164
        radius: 5
        color: root.trueVoid
        border.width: 1
        border.color: root.smokedRuby

        Column {
          anchors { fill: parent; margins: 10 }
          spacing: 8

          Item {
            width: parent.width
            height: 14

            Text {
              id: uptimeLabel
              anchors { right: parent.right; verticalCenter: parent.verticalCenter }
              text: root.snapshot ? "UP " + root.spanStr(root.snapshot.uptime_s) : "SYNC..."
              textFormat: Text.PlainText
              color: root.gunmetalAsh
              font.family: root.monoFont
              font.pixelSize: 10
            }

            Text {
              anchors { left: parent.left; right: uptimeLabel.left; rightMargin: 8; verticalCenter: parent.verticalCenter }
              text: root.machineLabel + " SYSTEMS TELEMETRY"
              textFormat: Text.PlainText
              color: root.gunmetalAsh
              font.family: root.monoFont
              font.pixelSize: 10
              font.weight: Font.Bold
              font.letterSpacing: 1.2
              elide: Text.ElideRight
            }
          }

          // CPU
          Column {
            width: parent.width
            spacing: 3
            Item {
              width: parent.width
              height: 14
              Text {
                anchors { left: parent.left; verticalCenter: parent.verticalCenter }
                text: "CPU"
                textFormat: Text.PlainText
                color: root.consoleSilver
                font.family: root.monoFont
                font.pixelSize: 11
                font.weight: Font.Bold
              }
              Text {
                anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                text: Math.round(root.cpuPct) + "%  (" + (root.machine ? root.machine.cores : 0) + "T)"
                textFormat: Text.PlainText
                color: root.cpuPct >= 85 ? root.laserCrimson : root.consoleSilver
                font.family: root.monoFont
                font.pixelSize: 11
                font.weight: Font.Bold
              }
            }
            LedBar {
              width: parent.width
              pct: root.cpuPct
              activeColor: root.cpuPct >= 80 ? root.dashAmber : root.scannerRed
              peakColor: root.laserCrimson
            }
          }

          // RAM
          Column {
            width: parent.width
            spacing: 3
            Item {
              width: parent.width
              height: 14
              Text {
                anchors { left: parent.left; verticalCenter: parent.verticalCenter }
                text: "MEMORY"
                textFormat: Text.PlainText
                color: root.consoleSilver
                font.family: root.monoFont
                font.pixelSize: 11
                font.weight: Font.Bold
              }
              Text {
                anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                text: root.machine && root.machine.mem_total > 0
                  ? root.gbStr(root.machine.mem_used) + " / " + root.gbStr(root.machine.mem_total) + " GB"
                  : "--"
                textFormat: Text.PlainText
                color: root.memPct >= 88 ? root.dashAmber : root.consoleSilver
                font.family: root.monoFont
                font.pixelSize: 11
                font.weight: Font.Bold
              }
            }
            LedBar {
              width: parent.width
              pct: root.memPct
              activeColor: root.dashAmber
              peakColor: root.laserCrimson
            }
          }

          // BATTERY
          Column {
            width: parent.width
            spacing: 3
            Item {
              width: parent.width
              height: 14
              Text {
                anchors { left: parent.left; verticalCenter: parent.verticalCenter }
                text: "BATTERY"
                textFormat: Text.PlainText
                color: root.consoleSilver
                font.family: root.monoFont
                font.pixelSize: 11
                font.weight: Font.Bold
              }
              Text {
                anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                text: root.bat
                  ? (root.bat.pct + "%  " + String(root.bat.status || "").toUpperCase()
                     + (root.bat.watts !== null && root.bat.watts !== undefined && root.bat.watts > 0 ? "  " + root.bat.watts + "W" : ""))
                  : "AC POWER"
                textFormat: Text.PlainText
                color: !root.bat ? root.telemetryGreen
                  : (root.bat.pct <= 20 && root.bat.status === "Discharging") ? root.laserCrimson
                  : (root.bat.status === "Charging" || root.bat.status === "Full") ? root.telemetryGreen
                  : root.consoleSilver
                font.family: root.monoFont
                font.pixelSize: 11
                font.weight: Font.Bold
              }
            }
            LedBar {
              width: parent.width
              pct: root.bat ? root.bat.pct : 100
              activeColor: (root.bat && root.bat.pct <= 20) ? root.laserCrimson : root.telemetryGreen
              peakColor: root.telemetryGreen
            }
          }

          // THERMALS & FANS ROW
          Row {
            width: parent.width
            spacing: 8

            Rectangle {
              width: Math.floor((parent.width - 8) * 0.42)
              height: 26
              radius: 4
              color: root.carbonDash
              border.width: 1
              border.color: root.smokedRuby

              Row {
                anchors.centerIn: parent
                spacing: 6
                Text {
                  text: "TEMP"
                  textFormat: Text.PlainText
                  color: root.gunmetalAsh
                  font.family: root.monoFont
                  font.pixelSize: 10
                  font.weight: Font.Bold
                }
                Text {
                  text: root.tempC >= 0 ? Math.round(root.tempC) + "°C" : "--"
                  textFormat: Text.PlainText
                  color: root.tempC >= 85 ? root.laserCrimson : root.tempC >= 70 ? root.dashAmber : root.consoleSilver
                  font.family: root.monoFont
                  font.pixelSize: 11
                  font.weight: Font.Bold
                }
              }
            }

            Rectangle {
              width: parent.width - Math.floor((parent.width - 8) * 0.42) - 8
              height: 26
              radius: 4
              color: root.carbonDash
              border.width: 1
              border.color: root.smokedRuby

              Row {
                anchors.centerIn: parent
                spacing: 6
                Text {
                  text: "FANS"
                  textFormat: Text.PlainText
                  color: root.gunmetalAsh
                  font.family: root.monoFont
                  font.pixelSize: 10
                  font.weight: Font.Bold
                }
                Text {
                  text: root.fansSpinning
                    ? root.fans.map(function(r) { return Math.round(r) }).join(" / ") + " RPM"
                    : "SILENT"
                  textFormat: Text.PlainText
                  color: root.consoleSilver
                  font.family: root.monoFont
                  font.pixelSize: 11
                  font.weight: Font.Bold
                }
              }
            }
          }
        }
      }

      // ================================================================ 5. ACTIVE SESSIONS (CLICK-THROUGH)
      Rectangle {
        width: parent.width
        height: Math.max(120, contentCol.height - 54 - 126 - 92 - 164 - 40)
        radius: 5
        color: root.trueVoid
        border.width: 1
        border.color: root.smokedRuby
        clip: true

        Column {
          anchors { fill: parent; margins: 10 }
          spacing: 6

          Item {
            width: parent.width
            height: 14

            Text {
              anchors { left: parent.left; verticalCenter: parent.verticalCenter }
              text: "ACTIVE SESSIONS // CLICK TO FOCUS"
              textFormat: Text.PlainText
              color: root.gunmetalAsh
              font.family: root.monoFont
              font.pixelSize: 10
              font.weight: Font.Bold
              font.letterSpacing: 1.1
            }

            Text {
              anchors { right: parent.right; verticalCenter: parent.verticalCenter }
              text: root.agents.length + " LIVE"
              textFormat: Text.PlainText
              color: root.agents.length > 0 ? root.telemetryGreen : root.gunmetalAsh
              font.family: root.monoFont
              font.pixelSize: 10
              font.weight: Font.Bold
            }
          }

          // Clickable Agent Rows (distinct session title / window title + workspace badge)
          Repeater {
            model: Math.min(root.agents.length, 5)
            Rectangle {
              id: agentRow
              required property int index
              readonly property var item: root.agents[index]
              width: parent.width
              height: 40
              radius: 4
              color: rowMouse.containsMouse ? "#1A0709" : root.carbonDash
              border.width: 1
              border.color: rowMouse.containsMouse ? root.scannerRed : root.smokedRuby

              Item {
                anchors { fill: parent; leftMargin: 8; rightMargin: 8 }

                Rectangle {
                  id: barMark
                  width: 4
                  height: 22
                  radius: 2
                  anchors { left: parent.left; verticalCenter: parent.verticalCenter }
                  color: agentRow.item && agentRow.item.provider === "antigravity"
                    ? root.laserCrimson
                    : root.dashAmber
                }

                Column {
                  anchors {
                    left: barMark.right; leftMargin: 8
                    right: metricsCol.left; rightMargin: 8
                    verticalCenter: parent.verticalCenter
                  }
                  spacing: 2

                  Text {
                    text: agentRow.item ? (agentRow.item.session_title || (agentRow.item.label + " // " + agentRow.item.project)) : ""
                    textFormat: Text.PlainText
                    color: root.consoleSilver
                    font.family: root.monoFont
                    font.pixelSize: 11
                    font.weight: Font.Bold
                    elide: Text.ElideRight
                    width: parent.width
                  }
                  Text {
                    text: agentRow.item
                      ? ((agentRow.item.workspace ? "WS " + agentRow.item.workspace + "  •  " : "")
                         + (agentRow.item.subtitle || (agentRow.item.label + " • " + agentRow.item.host))
                         + "  •  " + root.spanStr(agentRow.item.uptime_s))
                      : ""
                    textFormat: Text.PlainText
                    color: root.gunmetalAsh
                    font.family: root.monoFont
                    font.pixelSize: 9
                    elide: Text.ElideRight
                    width: parent.width
                  }
                }

                Column {
                  id: metricsCol
                  anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                  width: 62
                  spacing: 2

                  Text {
                    width: parent.width
                    horizontalAlignment: Text.AlignRight
                    text: agentRow.item ? (Math.round(agentRow.item.cpu_pct) + "% CPU") : ""
                    textFormat: Text.PlainText
                    color: root.consoleSilver
                    font.family: root.monoFont
                    font.pixelSize: 10
                    font.weight: Font.Bold
                  }
                  Text {
                    width: parent.width
                    horizontalAlignment: Text.AlignRight
                    text: agentRow.item ? root.mbStr(agentRow.item.rss) : ""
                    textFormat: Text.PlainText
                    color: root.gunmetalAsh
                    font.family: root.monoFont
                    font.pixelSize: 9
                  }
                }
              }

              MouseArea {
                id: rowMouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: if (agentRow.item) root.focusAgent(agentRow.item.pid, agentRow.item.address || "")
              }
            }
          }

          Text {
            visible: root.agents.length === 0
            text: "NO ACTIVE AGENT SESSIONS — STANDBY"
            textFormat: Text.PlainText
            color: root.gunmetalAsh
            font.family: root.monoFont
            font.pixelSize: 10
            topPadding: 4
          }

          Rectangle {
            width: parent.width
            height: 1
            color: root.smokedRuby
            visible: root.usage.length > 0 || root.topProcs.length > 0
          }

          Repeater {
            model: root.usage.length > 0 ? Math.min(root.usage.length, 3) : Math.min(root.topProcs.length, 3)
            Item {
              required property int index
              readonly property bool showUsage: root.usage.length > 0
              readonly property var uItem: showUsage ? root.usage[index] : null
              readonly property var pItem: !showUsage ? root.topProcs[index] : null
              width: parent.width
              height: 15

              Text {
                anchors { left: parent.left; verticalCenter: parent.verticalCenter }
                text: parent.showUsage
                  ? (parent.uItem ? parent.uItem.name : "")
                  : (parent.pItem ? String(parent.pItem.name).toUpperCase() : "")
                textFormat: Text.PlainText
                color: parent.showUsage && parent.uItem && parent.uItem.id === "antigravity"
                  ? root.laserCrimson : root.gunmetalAsh
                font.family: root.monoFont
                font.pixelSize: 10
                font.weight: Font.Bold
                width: Math.floor(parent.width * 0.46)
                elide: Text.ElideRight
              }

              Text {
                anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                horizontalAlignment: Text.AlignRight
                text: parent.showUsage
                  ? (parent.uItem
                      ? [
                          parent.uItem.today_tokens > 0 ? root.compactTok(parent.uItem.today_tokens) + " TOK" : "",
                          parent.uItem.limits && parent.uItem.limits.length > 0
                            ? Math.round(parent.uItem.limits[0].pct) + "%" : ""
                        ].filter(function(s) { return s.length > 0 }).join("  •  ")
                      : "")
                  : (parent.pItem ? (Math.round(parent.pItem.cpu_pct) + "%  •  " + root.mbStr(parent.pItem.rss)) : "")
                textFormat: Text.PlainText
                color: root.consoleSilver
                font.family: root.monoFont
                font.pixelSize: 10
              }
            }
          }
        }
      }
    }
  }
}
