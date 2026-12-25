import QtQuick
import QtQuick.Controls.Basic

Image {
    source: "/usr/share/pixel-os/fond.svg"
    fillMode: Image.PreserveAspectCrop
    readonly property string blanc: "#F3F6F5"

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
        font { family: "Manrope"; pixelSize: 20 }
        color: "#000000"; selectionColor: "#00E0BB"; selectedTextColor: "#000000"
        placeholderTextColor: "#55605D"
        background: Rectangle {
            radius: 6; color: "#FFFFFF"
            border { width: parent.activeFocus ? 3 : 0; color: "#00E0BB" }
        }
        onAccepted: connecter()
    }
    component Bouton: Button {
        id: b
        property bool plein: false
        height: 56; leftPadding: 24; rightPadding: 24
        font { family: "Manrope"; pixelSize: 20; weight: Font.DemiBold }
        contentItem: Text {
            text: b.text; font: b.font; color: b.plein ? "#000000" : blanc
            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle {
            radius: 6; color: b.plein ? "#00E0BB" : b.hovered ? "#1F2A28" : "#0D1312"
            border { width: b.activeFocus ? 3 : 1; color: b.activeFocus ? blanc : "#1F2A28" }
        }
        Keys.onReturnPressed: clicked()
    }

    Text {
        id: heure
        x: 72; y: 72; color: blanc
        font { family: "Sora"; pixelSize: 96; weight: Font.DemiBold; letterSpacing: -3 }
    }
    Text {
        id: jour
        anchors { left: heure.left; top: heure.bottom }
        color: blanc; font { family: "Manrope"; pixelSize: 24; weight: Font.Medium }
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
        anchors { right: parent.right; rightMargin: 104; verticalCenter: parent.verticalCenter }
        spacing: 16
        Text { text: "Bonjour"; color: blanc; font { family: "Sora"; pixelSize: 48; weight: Font.DemiBold } }
        Champ { id: nom; placeholderText: "Votre nom"; text: userModel.lastUser; KeyNavigation.tab: passe }
        Champ { id: passe; placeholderText: "Mot de passe"; echoMode: TextInput.Password; KeyNavigation.tab: entrer }
        Bouton { id: entrer; text: "Entrer"; plein: true; width: 360; onClicked: connecter(); KeyNavigation.tab: eteindre }
        Text {
            id: message
            width: 360; height: 56; wrapMode: Text.WordWrap; color: blanc
            font { family: "Manrope"; pixelSize: 18 }
            property string erreur
            text: keyboard.capsLock ? "Les majuscules sont verrouillées." : erreur
        }
    }

    Row {
        anchors { right: parent.right; bottom: parent.bottom; rightMargin: 104; bottomMargin: 40 }
        spacing: 16
        Bouton { text: "Redémarrer"; onClicked: sddm.reboot(); KeyNavigation.tab: eteindre }
        Bouton { id: eteindre; text: "Éteindre"; onClicked: sddm.powerOff(); KeyNavigation.tab: nom }
    }

    Component.onCompleted: (nom.text === "" ? nom : passe).forceActiveFocus()
}
