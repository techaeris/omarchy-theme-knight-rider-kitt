// Knight Rider — K.I.T.T. — Full-Bleed OLED Void Dash Lockscreen (`my-kittvoiddash`)
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Full-bleed pure #000000 OLED void with minimalist geometric Console Silver clock,
// 3-column red K.I.T.T. voice-box accent, real Lock Screen Explorer Avatar badge,
// and hairline Scanner Red / Laser Crimson password bar.
// Edit here or with:
//   omarchy-shell lock editDesign my-kittvoiddash
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 8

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

  readonly property string displayFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["Montserrat", "Commissioner", "Adwaita Sans", "Noto Sans", "Liberation Sans"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "sans-serif"
  }

  readonly property string monoFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono", "DejaVu Sans Mono"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "monospace"
  }

  property bool useImperial: true

  function parseWeatherUnit(jsonText) {
    try {
      var cfg = JSON.parse(jsonText)
      if (cfg && Array.isArray(cfg.plugins)) {
        for (var i = 0; i < cfg.plugins.length; i++) {
          var p = cfg.plugins[i]
          if (p && p.id === "io.github.sirjul1337.lock-explorer" && typeof p.weatherUnit === "string") {
            var pu = p.weatherUnit.toLowerCase()
            if (pu === "metric" || pu === "c") return false
            if (pu === "imperial" || pu === "f") return true
          }
        }
      }
    } catch (e) {}
    return true
  }

  CappedFile {
    path: Quickshell.env("HOME") + "/.config/omarchy/shell.json"
    maxBytes: 65536
    onLoaded: lock.useImperial = lock.parseWeatherUnit(text())
  }

  LiveWeather {
    id: weather
    lock: lock
  }

  readonly property string weatherTemp: weather.current
    ? (lock.useImperial ? weather.current.temp_F + "°F" : weather.current.temp_C + "°C")
    : ""
  readonly property string weatherDisplay: weatherTemp.length > 0
    ? (weather.condition.length > 0 ? weatherTemp + "  •  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // Subtle oscillating 3-column red voice-box level
  property int pulsePhase: 0
  readonly property int centerLit: lock.snapshotMode ? 4 : (2 + Math.abs((pulsePhase % 6) - 3))
  readonly property int sideLit: Math.max(1, centerLit - 1)

  Timer {
    interval: 180
    running: !lock.snapshotMode
    repeat: true
    onTriggered: lock.pulsePhase = (lock.pulsePhase + 1) % 12
  }

  // 1. Pure #000000 Full-Bleed OLED Void
  Rectangle {
    anchors.fill: parent
    color: lock.trueVoid
  }

  // Ultra-subtle crimson horizon hairline glow in the void
  Rectangle {
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.verticalCenter: parent.verticalCenter
    width: parent.width * 0.65
    height: 1
    opacity: 0.35
    gradient: Gradient {
      orientation: Gradient.Horizontal
      GradientStop { position: 0.0; color: "transparent" }
      GradientStop { position: 0.5; color: lock.tailLight }
      GradientStop { position: 1.0; color: "transparent" }
    }
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Minimal Floating Top Telemetry Pill
  Rectangle {
    visible: !lock.hideTime
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.top: parent.top
    anchors.topMargin: Math.round(Math.max(32, parent.height * 0.05))
    height: 34
    width: topRow.implicitWidth + 32
    radius: 4
    color: lock.carbonDash
    border.width: 1
    border.color: lock.smokedRuby

    Row {
      id: topRow
      anchors.centerIn: parent
      spacing: 12

      Rectangle {
        width: 7
        height: 7
        radius: 4
        color: lock.activeInput ? lock.laserCrimson : lock.scannerRed
        anchors.verticalCenter: parent.verticalCenter
      }

      Text {
        text: lock.weatherDisplay.length > 0
          ? (lock.date("dddd, MMMM d").toUpperCase() + "  •  " + lock.weatherDisplay)
          : lock.date("dddd, MMMM d, yyyy").toUpperCase()
        textFormat: Text.PlainText
        color: lock.consoleSilver
        font.family: lock.monoFont
        font.pixelSize: 12
        font.letterSpacing: 2.0
        anchors.verticalCenter: parent.verticalCenter
      }
    }
  }

  // 3. Centered Minimalist Geometric Clock + 3-Column Red Voice-Box Accent
  Column {
    id: clockBlock
    visible: !lock.hideTime
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: -Math.round(parent.height * 0.08)
    spacing: 16

    Text {
      anchors.horizontalCenter: parent.horizontalCenter
      text: lock.clock("HH:mm")
      textFormat: Text.PlainText
      color: lock.consoleSilver
      font.family: lock.displayFont
      font.pixelSize: Math.round(Style.font.baseSize * 8.4)
      font.weight: Font.Bold
      font.letterSpacing: 6
      lineHeight: 0.90
    }

    // 3-Column K.I.T.T. Voice Synthesizer Accent
    Rectangle {
      anchors.horizontalCenter: parent.horizontalCenter
      width: 112
      height: 54
      radius: 4
      color: lock.carbonDash
      border.width: 1
      border.color: lock.smokedRuby

      Row {
        anchors.centerIn: parent
        spacing: 8

        Repeater {
          model: 3
          Column {
            required property int index
            readonly property int lit: index === 1 ? lock.centerLit : lock.sideLit
            spacing: 3
            anchors.verticalCenter: parent.verticalCenter

            Repeater {
              model: 5
              Rectangle {
                required property int index
                // Symmetric illumination expanding from middle LED (index 2)
                readonly property int dist: Math.abs(index - 2)
                readonly property bool on: dist < parent.lit
                width: 24
                height: 5
                radius: 1
                color: !on ? "#150708"
                  : dist === 0 ? lock.laserCrimson
                  : dist === 1 ? lock.scannerRed
                  : lock.tailLight
              }
            }
          }
        }
      }
    }

    Text {
      anchors.horizontalCenter: parent.horizontalCenter
      text: "KNIGHT INDUSTRIES TWO THOUSAND  //  K.I.T.T."
      textFormat: Text.PlainText
      color: lock.scannerRed
      font.family: lock.monoFont
      font.pixelSize: 12
      font.weight: Font.DemiBold
      font.letterSpacing: 3.4
    }
  }

  // 4. Lower-Center Real Avatar Badge & Hairline Password Bar
  Column {
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.bottom: parent.bottom
    anchors.bottomMargin: Math.round(Math.max(64, parent.height * 0.11))
    spacing: 14

    Row {
      anchors.horizontalCenter: parent.horizontalCenter
      spacing: 14

      Avatar {
        width: 50
        height: 50
        lock: lock
        initial: lock.userName ? lock.userName.slice(0, 2).toUpperCase() : "KR"
        fillColor: lock.carbonDash
        textColor: lock.consoleSilver
        fontScale: 0.34
        borderWidth: 2
        borderColor: lock.activeInput ? lock.laserCrimson : lock.scannerRed
        shadow: false
      }

      Text {
        text: lock.userName
        textFormat: Text.PlainText
        color: lock.consoleSilver
        font.family: lock.displayFont
        font.pixelSize: 20
        font.weight: Font.Bold
        anchors.verticalCenter: parent.verticalCenter
      }
    }

    // Minimal Hairline Password Bar with Laser Crimson bottom rule
    Item {
      anchors.horizontalCenter: parent.horizontalCenter
      width: 356
      height: 44

      PasswordField {
        id: field
        lock: lock
        anchors.fill: parent
        radius: 3
        outlineThickness: 1
        showLockGlyph: false
        shakeOnFail: true
        textAlignment: TextInput.AlignHCenter
        placeholder: lock.tr("Enter authorization code...")
        color: lock.carbonDash
        textColor: lock.consoleSilver
        mutedColor: lock.gunmetalAsh
        accentColor: lock.scannerRed
        errorColor: lock.laserCrimson
        outlineColor: lock.activeInput ? lock.laserCrimson : lock.smokedRuby
        outlineErrorColor: lock.laserCrimson
      }

      Binding {
        target: field.input
        property: "color"
        value: lock.consoleSilver
      }

      Rectangle {
        anchors { bottom: parent.bottom; horizontalCenter: parent.horizontalCenter }
        width: lock.activeInput ? parent.width : parent.width * 0.55
        height: 2
        color: lock.activeInput ? lock.laserCrimson : lock.scannerRed
        Behavior on width { NumberAnimation { duration: 180; easing.type: Easing.OutCubic } }
      }
    }

    Text {
      anchors.horizontalCenter: parent.horizontalCenter
      opacity: lock.snapshotMode ? 0 : 0.88
      text: lock.failedAttempts > 0
        ? lock.tr(lock.failedAttempts === 1 ? "1 FAILED ATTEMPT" : "%1 FAILED ATTEMPTS").arg(lock.failedAttempts)
        : "PRESS ENTER TO ENGAGE"
      textFormat: Text.PlainText
      color: lock.failedAttempts > 0 ? lock.laserCrimson : lock.gunmetalAsh
      font.family: lock.monoFont
      font.pixelSize: 11
      font.letterSpacing: 2.0
    }
  }
}
