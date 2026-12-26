// Knight Rider — K.I.T.T. — Two-Column Split Console Lockscreen (`my-kittsplitconsole`)
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Clean two-column cockpit split-pane on pure #000000 OLED void:
//   - Left pane: Right-aligned `KNIGHT INDUSTRIES 2000` / `K.I.T.T. OPERATIONS` & clock
//   - Center: Glowing `#E50914` -> `#8A0308` vertical divider with Laser Crimson node
//   - Right pane: Carbon Dash (#0A0607) user console with real Lock Screen Explorer Avatar
// Edit here or with:
//   omarchy-shell lock editDesign my-kittsplitconsole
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

  // 1. Deep OLED Void Wash over dimmed wallpaper
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.40
    dim: 0.64
    contrast: 0.08
    vignette: true
    vignetteTop: 0.50
    vignetteMiddle: 0.34
    vignetteBottom: 0.62
  }

  Rectangle {
    anchors.fill: parent
    color: Qt.rgba(0, 0, 0, 0.58)
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Top Pure Void Chrome Band
  Rectangle {
    id: topBand
    anchors { top: parent.top; left: parent.left; right: parent.right }
    height: 52
    color: Qt.rgba(0, 0, 0, 0.96)

    Row {
      anchors.left: parent.left
      anchors.leftMargin: 36
      anchors.verticalCenter: parent.verticalCenter
      spacing: 12

      Rectangle {
        width: 3
        height: 18
        gradient: Gradient {
          GradientStop { position: 0.0; color: lock.laserCrimson }
          GradientStop { position: 0.55; color: lock.scannerRed }
          GradientStop { position: 1.0; color: lock.tailLight }
        }
        anchors.verticalCenter: parent.verticalCenter
      }

      Text {
        text: "SPLIT CONSOLE  //  KNIGHT RIDER — K.I.T.T."
        textFormat: Text.PlainText
        color: lock.consoleSilver
        font.family: lock.monoFont
        font.pixelSize: 12
        font.weight: Font.Medium
        font.letterSpacing: 2.0
        anchors.verticalCenter: parent.verticalCenter
      }
    }

    Text {
      anchors.right: parent.right
      anchors.rightMargin: 36
      anchors.verticalCenter: parent.verticalCenter
      text: lock.weatherDisplay.length > 0
        ? (lock.date("ddd, MMM d").toUpperCase() + "  •  " + lock.weatherDisplay)
        : lock.date("dddd, MMM d, yyyy").toUpperCase()
      textFormat: Text.PlainText
      color: lock.consoleSilver
      font.family: lock.monoFont
      font.pixelSize: 12
      font.letterSpacing: 1.8
    }

    Rectangle {
      anchors { bottom: parent.bottom; left: parent.left; right: parent.right }
      height: 1
      color: lock.smokedRuby
    }
  }

  // 3. Center Two-Column Cockpit Split-Pane Stage
  Item {
    id: stage
    anchors {
      top: topBand.bottom
      bottom: bottomBand.top
      left: parent.left
      right: parent.right
    }

    // Glowing #E50914 -> #8A0308 Vertical Divider
    Item {
      id: centerDivider
      anchors.horizontalCenter: parent.horizontalCenter
      anchors.horizontalCenterOffset: -Math.round(stage.width * 0.02)
      anchors.verticalCenter: parent.verticalCenter
      width: 14
      height: Math.min(stage.height * 0.72, 460)

      Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        width: 10
        height: parent.height
        radius: 5
        opacity: 0.24
        gradient: Gradient {
          GradientStop { position: 0.0; color: "transparent" }
          GradientStop { position: 0.16; color: lock.laserCrimson }
          GradientStop { position: 0.50; color: lock.scannerRed }
          GradientStop { position: 0.84; color: lock.tailLight }
          GradientStop { position: 1.0; color: "transparent" }
        }
      }

      Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        width: 2
        height: parent.height
        gradient: Gradient {
          GradientStop { position: 0.0; color: "transparent" }
          GradientStop { position: 0.12; color: lock.scannerRed }
          GradientStop { position: 0.50; color: lock.laserCrimson }
          GradientStop { position: 0.88; color: lock.tailLight }
          GradientStop { position: 1.0; color: "transparent" }
        }
      }

      Rectangle {
        anchors.centerIn: parent
        width: 8
        height: 8
        rotation: 45
        color: lock.laserCrimson
        border.width: 1
        border.color: lock.consoleSilver
      }
    }

    // LEFT PANE: Right-Aligned Cockpit Title & Clock
    Column {
      id: leftPane
      anchors.right: centerDivider.left
      anchors.rightMargin: Math.round(Math.max(36, Math.min(72, stage.width * 0.042)))
      anchors.verticalCenter: parent.verticalCenter
      spacing: 10

      Text {
        anchors.right: parent.right
        text: "KNIGHT RIDER — K.I.T.T."
        textFormat: Text.PlainText
        color: lock.consoleSilver
        font.family: lock.displayFont
        font.pixelSize: Math.round(Style.font.baseSize * 2.45)
        font.weight: Font.Black
        font.letterSpacing: 3.0
      }

      Text {
        anchors.right: parent.right
        text: "KNIGHT INDUSTRIES TWO THOUSAND"
        textFormat: Text.PlainText
        color: lock.scannerRed
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.86)
        font.weight: Font.Bold
        font.letterSpacing: 3.4
      }

      Text {
        visible: !lock.hideTime
        anchors.right: parent.right
        topPadding: 12
        text: lock.clock("HH:mm")
        textFormat: Text.PlainText
        color: lock.consoleSilver
        font.family: lock.displayFont
        font.pixelSize: Math.round(Style.font.baseSize * 5.4)
        font.weight: Font.Bold
        font.letterSpacing: 3
      }

      Text {
        visible: !lock.hideTime
        anchors.right: parent.right
        text: (lock.date("dddd") + "  •  " + lock.date("MMMM d, yyyy")).toUpperCase()
        textFormat: Text.PlainText
        color: lock.consoleSilver
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.84)
        font.letterSpacing: 2.0
      }

      Text {
        anchors.right: parent.right
        topPadding: 6
        text: "FOUNDATION OLED  //  1982 TRANS AM COCKPIT"
        textFormat: Text.PlainText
        color: lock.dashAmber
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.74)
        font.letterSpacing: 1.6
      }
    }

    // RIGHT PANE: Carbon Dash User Console with Real Avatar & Laser Crimson Focus Bar
    Rectangle {
      id: userTile
      anchors.left: centerDivider.right
      anchors.leftMargin: Math.round(Math.max(36, Math.min(72, stage.width * 0.042)))
      anchors.verticalCenter: parent.verticalCenter
      width: Math.min(454, Math.round(stage.width * 0.36))
      height: tileCol.implicitHeight + 56
      radius: 10
      color: Qt.rgba(10 / 255, 6 / 255, 7 / 255, 0.96)
      border.width: 1
      border.color: lock.activeInput ? lock.laserCrimson : lock.smokedRuby

      Column {
        id: tileCol
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        anchors.margins: 28
        spacing: 18

        Row {
          spacing: 18

          // Real Lock Screen Explorer Avatar with Scanner Red ring
          Item {
            width: 86
            height: 86

            Canvas {
              anchors.fill: parent
              onPaint: {
                var ctx = getContext("2d")
                ctx.clearRect(0, 0, width, height)
                var grad = ctx.createLinearGradient(0, 0, width, height)
                grad.addColorStop(0.0, "#FF2A2A")
                grad.addColorStop(0.55, "#E50914")
                grad.addColorStop(1.0, "#8A0308")
                ctx.strokeStyle = grad
                ctx.lineWidth = 2.6
                ctx.beginPath()
                ctx.arc(width / 2, height / 2, 41, 0, Math.PI * 2)
                ctx.stroke()
              }
            }

            Avatar {
              anchors.centerIn: parent
              width: 76
              height: 76
              lock: lock
              initial: lock.userName ? lock.userName.slice(0, 2).toUpperCase() : "KR"
              fillColor: lock.trueVoid
              textColor: lock.consoleSilver
              fontScale: 0.36
              borderWidth: 0
              shadow: false
            }
          }

          Column {
            anchors.verticalCenter: parent.verticalCenter
            spacing: 5

            Text {
              text: lock.userName
              textFormat: Text.PlainText
              color: lock.consoleSilver
              font.family: lock.displayFont
              font.pixelSize: 23
              font.weight: Font.Bold
            }

            Row {
              spacing: 8
              Rectangle {
                width: 8
                height: 8
                radius: 4
                anchors.verticalCenter: parent.verticalCenter
                color: lock.failedAttempts > 0 ? lock.laserCrimson : lock.telemetryGreen
              }
              Text {
                text: lock.fingerprintConfigured
                  ? lock.fingerprintHint(lock.tr("Biometric Ready"))
                  : "K.I.T.T. Security  •  Nominal"
                textFormat: Text.PlainText
                color: lock.gunmetalAsh
                font.family: lock.monoFont
                font.pixelSize: 12
                font.letterSpacing: 1.0
              }
            }
          }
        }

        PasswordField {
          id: field
          lock: lock
          width: parent.width
          height: 46
          radius: 6
          outlineThickness: 2
          showLockGlyph: true
          shakeOnFail: true
          textAlignment: TextInput.AlignLeft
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

        Row {
          width: parent.width
          spacing: 10
          opacity: lock.snapshotMode ? 0 : 0.94

          Rectangle {
            width: 24
            height: 4
            radius: 2
            anchors.verticalCenter: parent.verticalCenter
            gradient: Gradient {
              orientation: Gradient.Horizontal
              GradientStop { position: 0.0; color: lock.failedAttempts > 0 ? lock.laserCrimson : lock.scannerRed }
              GradientStop { position: 1.0; color: lock.failedAttempts > 0 ? lock.dashAmber : lock.tailLight }
            }
          }

          Text {
            text: lock.failedAttempts > 0
              ? lock.tr(lock.failedAttempts === 1 ? "1 FAILED ATTEMPT" : "%1 FAILED ATTEMPTS").arg(lock.failedAttempts)
              : "PRESS ENTER TO UNLOCK CONSOLE"
            textFormat: Text.PlainText
            color: lock.failedAttempts > 0 ? lock.laserCrimson : lock.gunmetalAsh
            font.family: lock.monoFont
            font.pixelSize: 11
            font.letterSpacing: 1.8
          }
        }
      }
    }
  }

  // 4. Bottom Pure Void Chrome Band
  Rectangle {
    id: bottomBand
    anchors { bottom: parent.bottom; left: parent.left; right: parent.right }
    height: 48
    color: Qt.rgba(0, 0, 0, 0.96)

    Rectangle {
      anchors { top: parent.top; left: parent.left; right: parent.right }
      height: 1
      color: lock.smokedRuby
    }

    Text {
      anchors.left: parent.left
      anchors.leftMargin: 36
      anchors.verticalCenter: parent.verticalCenter
      text: "KNIGHT INDUSTRIES TWO THOUSAND  —  FOUNDATION OLED"
      textFormat: Text.PlainText
      color: lock.dashAmber
      font.family: lock.monoFont
      font.pixelSize: 11
      font.letterSpacing: 1.6
    }

    Text {
      anchors.right: parent.right
      anchors.rightMargin: 36
      anchors.verticalCenter: parent.verticalCenter
      text: "K.I.T.T.  //  SPLIT CONSOLE"
      textFormat: Text.PlainText
      color: lock.scannerRed
      font.family: lock.monoFont
      font.pixelSize: 11
      font.letterSpacing: 2.0
    }
  }
}
