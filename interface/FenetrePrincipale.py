from PySide6.QtWidgets import QApplication, QMainWindow, QHBoxLayout, QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
import sys

from interface.SideBarOutils import SideBarOutils
from interface.FrameCentre import FrameCentre
from interface.FrameSettings import FrameSettings

from interface.traitement_style import application_palette, chargement_fonts
from interface.gestion_processus import gestion_processus
from interface.variables import widgets_interface

class FenetrePrincipal(QMainWindow):
    def __init__(self):
        super().__init__()

        # Propriétés de la fenêtre
        self.setWindowTitle("ArkGlyph")
        self.setGeometry(200,200,1024,768)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint) # On retire les bords
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.frame_all = QFrame(self)
        self.frame_all.setObjectName("fenetre")
        self.est_maximiser = False

        self.sidebar_outils = SideBarOutils(self)
        self.frame_centre = FrameCentre(self)
        self.frame_settings = FrameSettings(self)

        widgets_interface.set_widgets(self)
        
        # Disposition
        self.disposition = QHBoxLayout(self.frame_all)
        self.disposition.setContentsMargins(0,0,0,0)

        self.disposition.addWidget(self.sidebar_outils, 1)
        self.disposition.addWidget(self.frame_centre)

        self.setCentralWidget(self.frame_all)
        self.frame_settings.raise_()

        self.move(50, 45)

    def normal(self):
        self.frame_all.setStyleSheet("QFrame#fenetre {border-radius:12px}")
        self.est_maximiser = False

    def maximizer(self):
        self.est_maximiser = not self.est_maximiser

        if self.est_maximiser:
            self.showMaximized()
            self.frame_all.setStyleSheet("QFrame#fenetre {border-radius:0px}")

            if not self.sidebar_outils.visible:
                self.sidebar_outils.switch_visible()
        else:
            self.normal()
            self.showNormal()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        x = (self.width() - self.frame_settings.width()) // 2
        y = (self.height() - self.frame_settings.height()) // 2
        self.frame_settings.move(max(0, x), max(0, y))
        self.frame_settings.raise_()

    def closeEvent(self, event):
        self.frame_centre.save_lots()
        event.accept()

    def switch_settings(self):
        self.frame_settings.switch_visible()

def chargement_app():
    app = QApplication(sys.argv)

    # Style
    chargement_fonts()
    app.setFont(QFont("JetBrains Mono", 10))
    application_palette()

    with open("style.qss", "r") as f:
        _style = f.read()
        app.setStyleSheet(_style)

    fenetre_principal = FenetrePrincipal()
    fenetre_principal.show()

    sys.exit(app.exec())
