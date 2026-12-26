// Knight Rider — K.I.T.T. — Centered Obsidian Scanner Card Lockscreen (`my-kittscannercard`)
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Pure #000000 OLED backdrop, Carbon Dash (#0A0607) centered card with Smoked Ruby (#261012)
// hairline border, real Lock Screen Explorer Avatar, animated glowing Scanner Red Larson
// scanner strip beneath the avatar, crisp Console Silver clock, and Laser Crimson focus bar.
// Edit here or with:
//   omarchy-shell lock editDesign my-kittscannercard
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 10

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

  // Sweeping Larson Scanner State (8-LED ping-pong)
  property int scanStep: 0
  readonly property var scanSeq: [0, 1, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 1]
  readonly property int scanHead: scanSeq[scanStep % scanSeq.length]
  readonly property int scanTail1: scanSeq[(scanStep + scanSeq.length - 1) % scanSeq.length]
  readonly property int scanTail2: scanSeq[(scanStep + scanSeq.length - 2) % scanSeq.length]

  Timer {
    interval: 110
    running: !lock.snapshotMode
    repeat: true
    onTriggered: lock.scanStep = (lock.scanStep + 1) % lock.scanSeq.length
  }

  // 1. Deep OLED Void Backdrop over softly dimmed wallpaper
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.34
    dim: 0.62
    contrast: 0.08
    vignette: true
    vignetteTop: 0.55
    vignetteMiddle: 0.30
    vignetteBottom: 0.65
  }

  Rectangle {
    anchors.fill: parent
    color: Qt.rgba(0, 0, 0, 0.52)
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Invisible True Void Top Strip
  Rectangle {
    id: topBar
    anchors { top: parent.top; left: parent.left; right: parent.right }
    height: 44
    color: Qt.rgba(0, 0, 0, 0.94)

    Row {
      anchors.left: parent.left
      anchors.leftMargin: 28
      anchors.verticalCenter: parent.verticalCenter
      spacing: 10

      Rectangle {
        width: 8
        height: 8
        radius: 4
        color: lock.laserCrimson
        anchors.verticalCenter: parent.verticalCenter
      }

      Text {
        text: "KNIGHT INDUSTRIES 2000"
        textFormat: Text.PlainText
        color: lock.consoleSilver
        font.family: lock.displayFont
        font.pixelSize: 13
        font.weight: Font.Bold
        font.letterSpacing: 2.4
        anchors.verticalCenter: parent.verticalCenter
      }

      Text {
        text: "//  K.I.T.T. SECURITY"
        textFormat: Text.PlainText
        color: lock.scannerRed
        font.family: lock.monoFont
        font.pixelSize: 11
        font.weight: Font.DemiBold
        font.letterSpacing: 1.8
        anchors.verticalCenter: parent.verticalCenter
      }
    }

    Text {
      anchors.right: parent.right
      anchors.rightMargin: 28
      anchors.verticalCenter: parent.verticalCenter
      text: lock.weatherDisplay.length > 0
        ? (lock.date("ddd MMM d").toUpperCase() + "  •  " + lock.weatherDisplay)
        : lock.date("dddd, MMM d, yyyy").toUpperCase()
      textFormat: Text.PlainText
      color: lock.consoleSilver
      font.family: lock.monoFont
      font.pixelSize: 11
      font.letterSpacing: 1.8
    }

    Rectangle {
      anchors { bottom: parent.bottom; left: parent.left; right: parent.right }
      height: 1
      color: lock.smokedRuby
    }
  }

  // 3. Centered Carbon Dash Obsidian Card
  Rectangle {
    id: scannerCard
    anchors.centerIn: parent
    width: Math.min(parent.width * 0.88, 480)
    height: cardCol.implicitHeight + 76
    radius: 12
    color: Qt.rgba(10 / 255, 6 / 255, 7 / 255, 0.96)
    border.width: 1
    border.color: lock.activeInput ? lock.laserCrimson : lock.smokedRuby

    // Top razor Scanner Red accent strip
    Rectangle {
      anchors { top: parent.top; horizontalCenter: parent.horizontalCenter }
      width: parent.width * 0.56
      height: 2
      radius: 1
      gradient: Gradient {
        orientation: Gradient.Horizontal
        GradientStop { position: 0.0; color: "transparent" }
        GradientStop { position: 0.25; color: lock.scannerRed }
        GradientStop { position: 0.50; color: lock.laserCrimson }
        GradientStop { position: 0.75; color: lock.scannerRed }
        GradientStop { position: 1.0; color: "transparent" }
      }
    }

    Column {
      id: cardCol
      anchors.centerIn: parent
      width: parent.width - 72
      spacing: 14

      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        text: "K.I.T.T.  //  OPERATOR AUTHENTICATION"
        textFormat: Text.PlainText
        color: lock.scannerRed
        font.family: lock.monoFont
        font.pixelSize: 11
        font.weight: Font.Bold
        font.letterSpacing: 2.8
      }

      // Real Lock Screen Explorer Avatar with Laser Crimson halo ring
      Item {
        anchors.horizontalCenter: parent.horizontalCenter
        width: 126
        height: 126

        Canvas {
          anchors.fill: parent
          onPaint: {
            var ctx = getContext("2d")
            ctx.clearRect(0, 0, width, height)
            var cx = width / 2
            var cy = height / 2

            var glowGrad = ctx.createLinearGradient(0, 0, width, height)
            glowGrad.addColorStop(0.0, "rgba(255, 42, 42, 0.36)")
            glowGrad.addColorStop(0.5, "rgba(229, 9, 20, 0.28)")
            glowGrad.addColorStop(1.0, "rgba(138, 3, 8, 0.22)")
            ctx.strokeStyle = glowGrad
            ctx.lineWidth = 7
            ctx.beginPath()
            ctx.arc(cx, cy, 57, 0, Math.PI * 2)
            ctx.stroke()

            var ringGrad = ctx.createLinearGradient(10, 10, width - 10, height - 10)
            ringGrad.addColorStop(0.0, "#FF2A2A")
            ringGrad.addColorStop(0.55, "#E50914")
            ringGrad.addColorStop(1.0, "#8A0308")
            ctx.strokeStyle = ringGrad
            ctx.lineWidth = 2.6
            ctx.beginPath()
            ctx.arc(cx, cy, 53.5, 0, Math.PI * 2)
            ctx.stroke()
          }
        }

        Avatar {
          anchors.centerIn: parent
          width: 102
          height: 102
          lock: lock
          initial: lock.userName ? lock.userName.slice(0, 2).toUpperCase() : "KR"
          fillColor: lock.trueVoid
          textColor: lock.consoleSilver
          fontScale: 0.34
          borderWidth: 1
          borderColor: lock.smokedRuby
          shadow: false
        }
      }

      // Animated Glowing Red Larson Scanner Strip Beneath Avatar
      Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        width: 248
        height: 16
        radius: 4
        color: lock.trueVoid
        border.width: 1
        border.color: lock.smokedRuby

        Row {
          anchors.centerIn: parent
          spacing: 5

          Repeater {
            model: 8
            Rectangle {
              required property int index
              readonly property bool isHead: index === (lock.snapshotMode ? 3 : lock.scanHead)
              readonly property bool isTail1: index === (lock.snapshotMode ? 4 : lock.scanTail1)
              readonly property bool isTail2: index === (lock.snapshotMode ? 2 : lock.scanTail2)
              width: 24
              height: 8
              radius: 2
              color: isHead ? lock.laserCrimson
                : isTail1 ? lock.scannerRed
                : isTail2 ? lock.tailLight
                : "#160708"
              Behavior on color { ColorAnimation { duration: 90 } }
            }
          }
        }
      }

      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        text: lock.userName
        textFormat: Text.PlainText
        color: lock.consoleSilver
        font.family: lock.displayFont
        font.pixelSize: 21
        font.weight: Font.Bold
        font.letterSpacing: 0.6
      }

      // Console Silver Geometric Clock
      Row {
        visible: !lock.hideTime
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 4

        Text {
          text: lock.clock("HH")
          textFormat: Text.PlainText
          color: lock.consoleSilver
          font.family: lock.displayFont
          font.pixelSize: Math.round(Style.font.baseSize * 4.3)
          font.weight: Font.Bold
          font.letterSpacing: 2
        }

        Text {
          text: ":"
          textFormat: Text.PlainText
          color: lock.laserCrimson
          font.family: lock.displayFont
          font.pixelSize: Math.round(Style.font.baseSize * 3.9)
          font.weight: Font.Bold
          anchors.verticalCenter: parent.verticalCenter
          anchors.verticalCenterOffset: -4
        }

        Text {
          text: lock.clock("mm")
          textFormat: Text.PlainText
          color: lock.consoleSilver
          font.family: lock.displayFont
          font.pixelSize: Math.round(Style.font.baseSize * 4.3)
          font.weight: Font.Bold
          font.letterSpacing: 2
        }
      }

      // Laser Crimson Focus Password Field
      PasswordField {
        id: field
        lock: lock
        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.min(parent.width, 352)
        height: 46
        radius: 6
        outlineThickness: 2
        showLockGlyph: false
        shakeOnFail: true
        textAlignment: TextInput.AlignHCenter
        placeholder: lock.tr("Enter authorization code...")
        color: lock.trueVoid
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

      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        opacity: lock.snapshotMode ? 0 : 0.92
        text: lock.failedAttempts > 0
          ? lock.tr(lock.failedAttempts === 1 ? "1 FAILED ATTEMPT" : "%1 FAILED ATTEMPTS").arg(lock.failedAttempts)
          : (lock.userName.toUpperCase() + "  //  FOUNDATION OLED")
        textFormat: Text.PlainText
        color: lock.failedAttempts > 0 ? lock.laserCrimson : lock.gunmetalAsh
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.76)
        font.letterSpacing: 1.8
      }
    }
  }

  // 4. Subtle Bottom Colophon
  Text {
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.bottom: parent.bottom
    anchors.bottomMargin: 22
    text: "KNIGHT RIDER — K.I.T.T.  //  FOUNDATION OLED"
    textFormat: Text.PlainText
    color: Qt.rgba(217 / 255, 119 / 255, 6 / 255, 0.80)
    font.family: lock.monoFont
    font.pixelSize: 11
    font.letterSpacing: 2.0
  }
}
