import QtQuick
import QtQuick.Controls.Basic

Image {
    source: "/usr/share/pixel-os/fond.jpg"
    fillMode: Image.PreserveAspectCrop
    readonly property string blanc: "#E9EDF1"

    function connecter() {
        message.erreur = ""
        sddm.login(nom.text, passe.text, sessionModel.lastIndex)
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            message.erreur = "Mot de passe incorrect. Réessayez."
            passe.clear()
            passe.forceActiveFocus()
        }
    }

    component Champ: TextField {
        width: 360; height: 56; leftPadding: 16
        font { family: "Exo 2"; pixelSize: 20 }
        color: "#2A323C"; selectionColor: "#8CE5D5"; selectedTextColor: "#2A323C"
        placeholderTextColor: "#5F6B78"
        background: Rectangle {
            radius: 12; color: "#FAFBFC"
            border { width: parent.activeFocus ? 3 : 0; color: "#8CE5D5" }
        }
        onAccepted: connecter()
    }
    component Bouton: Button {
        id: b
        property bool plein: false
        height: 56; leftPadding: 24; rightPadding: 24
        font { family: "Exo 2"; pixelSize: 20; weight: Font.DemiBold }
        contentItem: Text {
            text: b.text; font: b.font; color: b.plein ? "#2A323C" : blanc
            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle {
            radius: 12; color: b.plein ? "#2FD3B8" : b.hovered ? "#3B4550" : "#2B333D"
            border { width: b.activeFocus ? 3 : 1; color: b.activeFocus ? blanc : "#3B4550" }
        }
        Keys.onReturnPressed: clicked()
    }

    Text {
        id: heure
        x: 72; y: 72; color: blanc
        font { family: "Exo 2"; pixelSize: 96; weight: Font.DemiBold; letterSpacing: -3 }
    }
    Text {
        id: jour
        anchors { left: heure.left; top: heure.bottom }
        color: blanc; font { family: "Exo 2"; pixelSize: 24; weight: Font.Medium }
    }
    Timer {
        interval: 1000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: {
            const d = new Date(), fr = Qt.locale("fr_BE")
            heure.text = d.toLocaleString(fr, "HH:mm")
            const j = d.toLocaleString(fr, "dddd d MMMM")
            jour.text = j[0].toUpperCase() + j.slice(1)
        }
    }

    Column {
        anchors.centerIn: parent // Pix est à droite
        spacing: 16
        Text { text: "Bonjour"; color: blanc; font { family: "Exo 2"; pixelSize: 48; weight: Font.DemiBold } }
        Champ { id: nom; placeholderText: "Votre nom"; text: userModel.lastUser; KeyNavigation.tab: passe }
        Champ { id: passe; placeholderText: "Mot de passe"; echoMode: TextInput.Password; KeyNavigation.tab: entrer }
        Bouton { id: entrer; text: "Entrer"; plein: true; width: 360; onClicked: connecter(); KeyNavigation.tab: eteindre }
        Text {
            id: message
            width: 360; height: 56; wrapMode: Text.WordWrap; color: blanc
            font { family: "Exo 2"; pixelSize: 18 }
            property string erreur
            text: keyboard.capsLock ? "Les majuscules sont verrouillées." : erreur
        }
    }

    Row {
        anchors { left: heure.left; bottom: parent.bottom; bottomMargin: 40 }
        spacing: 16
        Bouton { text: "Redémarrer"; onClicked: sddm.reboot(); KeyNavigation.tab: eteindre }
        Bouton { id: eteindre; text: "Éteindre"; onClicked: sddm.powerOff(); KeyNavigation.tab: nom }
    }

    Component.onCompleted: (nom.text === "" ? nom : passe).forceActiveFocus()
}
