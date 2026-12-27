from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QHBoxLayout,QScrollArea, QAbstractButton
from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QColor, QPainter

from interface.traitement_style import creation_btn_simple
from interface.traitement_style import palette
from interface.variables import variables

class FrameSettings(QFrame):
    def __init__(self, fenetre_principal):
        super().__init__(parent=fenetre_principal)
        self.fenetre_principal = fenetre_principal
        self.setObjectName("Settings")
        self.setFixedSize(820, 614)

        self.visible = True

        # Widgets
        self.btn_fermer = creation_btn_simple("close",True)
        self.btn_fermer.setParent(self)
        self.btn_fermer.clicked.connect(self.switch_visible)

        self.sidebar = SideBarSettings(self)
        self.scroll  = ScrollSettings(self)

        # Disposition
        self.disposition = QHBoxLayout(self)
        self.disposition.addWidget(self.sidebar)
        self.disposition.addWidget(self.scroll)
        self.disposition.setContentsMargins(0, 0, 0, 0)

        self.btn_fermer.move(self.width()-34-10, 15)
        self.btn_fermer.raise_()

        self.switch_visible()


    def switch_visible(self):
        self.visible = not self.visible

        if self.visible:
            self.show()
        else:
            self.hide()

class SideBarSettings(QFrame):
    def __init__(self, parent):
        super().__init__(parent=parent)
        self.setFixedWidth(250)
        self.setObjectName("SideBarSettings")

        # Widgets
        self.label_titre = QLabel("Paramètres")
        self.label_titre.setObjectName("Titre")

        # Disposition
        self.disposition = QVBoxLayout(self)
        self.disposition.addSpacing(20)
        self.disposition.addWidget(self.label_titre)

        self.disposition.addStretch(1)


class ScrollSettings(QScrollArea):
    def __init__(self, parent):
        super().__init__(parent=parent)
        self.setObjectName("ScrollSettings")
        self.setWidgetResizable(True)

        self.verticalScrollBar().setStyleSheet("""QScrollBar:vertical {margin-top:40px;margin-bottom:10px}""")

        # Widgets
        contenu = QFrame()

        self.btn_dev = SwitchButton()
        self.btn_dev.clicked.connect(self.set_developpeur)
        self.param_dev = Parametre("Mode Développeur", "Active ou désactive le mode développeur", self.btn_dev)

        # Disposition
        self.disposition = QVBoxLayout(contenu)
        self.disposition.addWidget(self.param_dev)

        self.disposition.addStretch(1)

        self.setWidget(contenu)

    def set_developpeur(self):
        variables.mode_developpeur = self.btn_dev.cocher

class Parametre(QFrame):
    def __init__(self, titre: str, description: str, widget_action):
        super().__init__()

        # Widgets
        self.label_titre = QLabel(titre)
        self.label_titre.setObjectName("Titre")

        self.label_description = QLabel(description)
        self.label_description.setObjectName("texte")

        # Disposition
        self.disposition = QHBoxLayout(self)

        self.disposition_texte = QVBoxLayout()
        self.disposition_texte.addWidget(self.label_titre)
        self.disposition_texte.addWidget(self.label_description)

        self.disposition.addLayout(self.disposition_texte)
        self.disposition.addWidget(widget_action)
        self.disposition.addSpacing(20)


class SwitchButton(QAbstractButton): # Baser sur le code de github.com/HPC2H2/PySide6-SwitchButton
    def __init__(self):
        super().__init__()
        self.cocher = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.color_keymap = {
            "slider": QColor(palette["ptextsimple"]),
            "on bg": QColor(palette["pprimdark"]),
            "off bg": QColor(palette["pbgbright"]),
        }

        self.clicked.connect(self.onClicked)

    def paintEvent(self, event):
        slider_space = 2
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        if self.cocher:
            # Fond
            background_rect = QRect(0, 0, self.width(), self.height())
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(self.color_keymap["on bg"])
            painter.drawRoundedRect(background_rect, self.height() / 2, self.height() / 2)

            # Slider
            painter.setBrush(self.color_keymap["slider"])
            slider_width = min(self.width(), self.height() - slider_space * 2)
            slider_rect = QRect(self.width() - slider_width - slider_space, slider_space, slider_width, slider_width)
            painter.drawEllipse(slider_rect)

        else:
            # Fond
            background_rect = QRect(0, 0, self.width(), self.height())
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(self.color_keymap["off bg"])
            painter.drawRoundedRect(background_rect, self.height() / 2, self.height() / 2)

            # Slider
            painter.setBrush(self.color_keymap["slider"])
            slider_width = min(self.width(), self.height() - slider_space * 2)
            slider_rect = QRect(slider_space, slider_space, slider_width, slider_width)
            painter.drawEllipse(slider_rect)

    def onClicked(self):
        self.cocher = not self.cocher
        self.update()




