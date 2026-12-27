"""
Variables globales pour simplifier la transmission d'actions / informations dans l'interface
"""

class Variables:
    def __init__(self):
        self.mode_developpeur = False

        self.angle_actuel = 0

class WidgetsInterface:
    def set_widgets(self, fenetre_principale):
        self.fenetre_principale = fenetre_principale

        self.sidebar_outils = self.fenetre_principale.sidebar_outils
        self.frame_centre = self.fenetre_principale.frame_centre
        self.frame_settings = self.fenetre_principale.frame_settings

        self.liste_processus = self.frame_centre.liste_processus
        self.liste_notifs = self.frame_centre.liste_notifs

        self.frame_ajout = self.frame_centre.frame_ajout
        self.widget_download_sidebar = self.sidebar_outils.widget_download
        self.widget_download_frame_ajout = self.frame_ajout.widget_download

        self.widget_rotation = self.sidebar_outils.widget_rotation

        self.vue_scene = self.frame_centre.vue_scene

widgets_interface = WidgetsInterface()
variables = Variables()
