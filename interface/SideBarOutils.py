from PySide6.QtWidgets import QApplication, QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, QWidget, QLabel, QLineEdit
from PySide6.QtCore import Qt, QMimeData, QRect, QPoint
from PySide6.QtGui import QDrag, QPixmap, QPainter

from interface.traitement_style import icones, couleurs_hexs, IconLabel, Icon, creation_btn_simple
from interface.gestion_processus import gestion_processus

from interface.variables import variables, widgets_interface
from gestion_lot.download_lot import is_valide

class SideBarOutils(QFrame):
    def __init__(self, fenetre_principale):
        super().__init__()
        self.setObjectName("SideBarOutils")
        self.fenetre_principale = fenetre_principale

        # Variables
        self.visible = True

        # Widgets
        self.label_titre = IconLabel(icones["logo"], "ArkGlyph", 20, "Titre")
        self.icon_titre = Icon(icones["logo"], 20)

        self.btn_show_hide = creation_btn_simple("hide", True)
        self.btn_show_hide.clicked.connect(self.switch_visible)

        self.widget_download = WidgetDownload(self)
        self.section_download = SectionFeature("Téléchargement", "Sauvegarder un lot en ligne", self.widget_download)

        self.widget_types = WidgetTypes(self)
        self.section_types = SectionFeature("Sélection", "Noms des colonnes", self.widget_types)

        self.widget_rotation = WidgetRotation(self)
        self.section_rotation = SectionFeature("Rotation", "A partir d'une ligne", self.widget_rotation)

        # Disposition
        self.disposition = QVBoxLayout(self)
        self.disposition.setSpacing(0)

        self.disposition.addWidget(self.label_titre)
        self.disposition.addWidget(self.icon_titre)
        self.disposition.addSpacing(30)

        self.disposition.addWidget(self.section_download)
        self.disposition.addWidget(self.section_types)
        self.disposition.addWidget(self.section_rotation)

        self.disposition.addStretch(1)
        self.disposition.addWidget(self.btn_show_hide, 1, Qt.AlignmentFlag.AlignRight)

        self.switch_visible()

    def switch_visible(self):
        self.visible = not self.visible

        if self.visible:
            self.btn_show_hide.setIcon(icones["show"])
            self.setFixedWidth(350)

            for widget in (self.label_titre, self.section_download, self.section_types, self.section_rotation):
                widget.show()
            self.icon_titre.hide()
        else:
            self.btn_show_hide.setIcon(icones["hide"])
            self.setFixedWidth(54)

            for widget in (self.label_titre, self.section_download, self.section_types, self.section_rotation):
                widget.hide()
            self.icon_titre.show()

class SectionFeature(QFrame):
    def __init__(self, titre: str, description: str, widget_feature):
        super().__init__()
        self.setObjectName("SectionFeature")

        # Widgets
        self.label_titre = QLabel(titre)
        self.label_titre.setObjectName("Titre")

        self.label_description = QLabel(description)
        self.label_description.setObjectName("MiniInfo")

        # Disposition
        self.disposition = QVBoxLayout(self)

        self.disposition.addWidget(self.label_titre)
        self.disposition.addWidget(self.label_description)
        self.disposition.addSpacing(5)

        self.disposition.addWidget(widget_feature)

class WidgetDownload(QWidget):
    def __init__(self, parent, centrer=False):
        super().__init__(parent)
        self.parent = parent 
        self.actif = True

        # Widgets
        self.line_edit = QLineEdit(parent=self, placeholderText="https://archives.calvados.fr/")
        self.line_edit.setMaximumWidth(400)
        self.line_edit.textChanged.connect(self.changement_texte)
        self.line_edit.returnPressed.connect(self.download_url)

        self.btn_download = creation_btn_simple("global-search")
        self.btn_download.clicked.connect(self.download_url)

        self.label_erreur = IconLabel(icones["smallwarning"], "Url invalide !", 14, "MiniInfo")

        # Disposition
        self.disposition = QVBoxLayout(self)

        self.disposition_h = QHBoxLayout()
        if centrer: self.disposition_h.addStretch(1)
        self.disposition_h.addWidget(self.line_edit, 1)
        self.disposition_h.addWidget(self.btn_download, 1)
        if centrer: self.disposition_h.addStretch(1)

        self.disposition.addLayout(self.disposition_h)
        self.disposition.addWidget(self.label_erreur, alignment=Qt.AlignmentFlag.AlignCenter)

        self.changement_texte("")
        
    def changement_texte(self, new_texte):
        self.line_edit.setToolTip(new_texte)
        valide = is_valide(new_texte)

        self.btn_download.setEnabled(valide)
        if valide or new_texte == "":
            self.label_erreur.hide()
        else:
            self.label_erreur.show()


    def set_actif(self, actif: bool):
        self.btn_download.setEnabled(actif)
        self.actif = actif

    def download_url(self):
        if not self.actif:
            return 
        self.set_actif(False)
        print("-"*50)
        gestion_processus.download_lot(self.line_edit.text())

class WidgetTypes(QWidget):
    def __init__(self, sidebar: SideBarOutils):
        super().__init__()
        self.sidebar = sidebar

        self.noms_type = ["Prénom"]
        self.disposition = QGridLayout(self)
        self.idx_max, self.indice_selected = 1, 1

        self.btn_ajout = creation_btn_simple("new", True, False)
        self.btn_ajout.clicked.connect(self.ajout_type)

        self.update_types()
        self.change_selected(0)

    def update_types(self):
        # Supprime les widget types
        while self.disposition.count():
            item = self.disposition.takeAt(0)
            widget = item.widget()
            if isinstance(widget, WidgetType):
                widget.deleteLater()

        # Créé les widgets types
        self.idx_max =  0
        for nom_type in self.noms_type:
            widget_type = WidgetType(nom_type, couleurs_hexs[self.idx_max%len(couleurs_hexs)], self, self.idx_max)

            self.disposition.addWidget(widget_type, self.idx_max//2, self.idx_max%2)
            self.idx_max += 1

        # Placement du bouton
        self.disposition.addWidget(self.btn_ajout, self.idx_max//2, self.idx_max%2)

    def get_widget(self, indice):
        return self.disposition.itemAtPosition(indice//2, indice%2).widget()

    def ajout_type(self):
        nom_type = f"Type {self.idx_max+1}"
        widget_type = WidgetType(nom_type, couleurs_hexs[self.idx_max%len(couleurs_hexs)], self, self.idx_max)
        self.disposition.addWidget(widget_type, self.idx_max//2, self.idx_max%2)        
        self.noms_type.append(nom_type)
        self.sidebar.fenetre_principale.frame_centre.vue_scene.menu_types.update_types(self.noms_type)
        self.change_selected(self.idx_max)
        
        self.idx_max += 1
        self.disposition.addWidget(self.btn_ajout, self.idx_max//2, self.idx_max%2)

        if len(self.noms_type) == 14:
            self.btn_ajout.hide()


    def change_selected(self, new_indice):
        ancien = self.get_widget(self.indice_selected)
        if isinstance(ancien, WidgetType): ancien.switch_bordure(False)

        self.indice_selected = new_indice
        new = self.get_widget(new_indice)
        if isinstance(new, WidgetType): new.switch_bordure(True)

    def update_noms(self, indice: int, new_nom: str):
        self.noms_type[indice] = new_nom
        self.sidebar.fenetre_principale.frame_centre.vue_scene.menu_types.update_types(self.noms_type)

class WidgetType(QLineEdit):
    def __init__(self, nom_type: str, couleur: str, widget_types: WidgetTypes, indice: int):
        super().__init__()
        self.widget_types, self.indice = widget_types, indice

        # Style
        self.setObjectName("Type")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.couleur, self.bordure = couleur, f"border: 1px solid {couleur};"
        self.update_style()

        # Infos
        self.setText(nom_type)
        self.setToolTip(nom_type)

        self.textChanged.connect(self.changer_nom_type)

        # Drag
        self.setAcceptDrops(False)
        self.debut_drag = None

    def update_style(self):
        self.setStyleSheet(f"QLineEdit {{ {self.bordure} background-color: {self.couleur}; }} QLineEdit:hover {{border: 1px solid #7b55fd;}}")

    def changer_nom_type(self):
        self.setToolTip(self.text())
        self.widget_types.update_noms(self.indice, self.text())

    def switch_bordure(self, selected: bool):
        if selected:
            self.bordure = "border: 1px solid #7b55fd;"
        else:
            self.bordure = f"border: 1px solid {self.couleur};"
        self.update_style()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.widget_types.change_selected(self.indice)

            self.debut_drag = event.position().toPoint()
        
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.debut_drag is None:
            return

        if not(event.buttons() & Qt.MouseButton.LeftButton):
            return

        if (event.position().toPoint() - self.debut_drag).manhattanLength() < QApplication.startDragDistance():
            return

        drag = QDrag(self)
        drag = QDrag(self)

        mime_data = QMimeData()
        indice_column = str(self.indice)
        mime_data.setText(indice_column)

        drag.setMimeData(mime_data)

        # Affichage du contenu
        w = self.width()
        h = self.height()
        pixmap = QPixmap(w, h)
        pixmap.fill(Qt.transparent)

        rectangle = QRect(0, 0, w, h)

        painter = QPainter(pixmap)
        self.render(painter, QPoint(0,0), rectangle)
        painter.end()

        drag.setPixmap(pixmap)
        drag.setHotSpot(event.position().toPoint() - rectangle.topLeft()) # Point d'accroche

        drag.exec(Qt.DropAction.MoveAction)
        self.debut_drag = None

class WidgetRotation(QFrame): # Mode Développeur
    def __init__(self, sidebar: SideBarOutils):
        super().__init__()
        self.sidebar = sidebar

        # Widgets

        self.label_angle = QLabel("-90°")
        self.label_angle.setObjectName("TextInfo")
        self.label_angle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_angle.setMinimumWidth(63)

        self.btn_save = creation_btn_simple("SAUVEGARDER L'ANGLE", False, False)
        self.btn_save.clicked.connect(self.save_rotation)

        # Disposition
        self.disposition = QHBoxLayout(self)

        self.disposition.addWidget(self.label_angle)
        self.disposition.addWidget(self.btn_save)

    def update_angle(self):
        angle = round(variables.angle_actuel, 2)
        texte_angle = f"{angle}°"
        texte_angle = " " * (4-len(texte_angle)) + texte_angle

        self.label_angle.setText(texte_angle)

    def save_rotation(self):
        widgets_interface.vue_scene.save_rotation()


