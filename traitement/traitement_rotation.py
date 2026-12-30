from gestion_lot.Lot import get_lots_saved, Lot

from numba import njit, prange
import numpy as np

from ArkMage.image import ouvrir_image, Pixels
from ArkMage.commun import conversion_gris

import plotly.graph_objects as go
from time import perf_counter

def afficher_histogramme(histogramme):
    w = histogramme.shape[0]

    figure = go.Figure(data=[go.Bar(
        x=list(range(w)),
        y=histogramme,
    )])
    figure.write_html("graphiques\\distribution.html")

@njit
def histogramme_colonne(data):
    w, h, n = data.shape
    histogramme = np.zeros(h, dtype=np.float32)

    for y in prange(h):
        for x in range(w):
            histogramme[y] += data[x, y, 0] 

    return histogramme

@njit
def find_marge_interieure(data):
    # Trouve le centre entre les 2 pages pour bien séparer les 2 pages
    ECART_MILIEU = 50

    histogramme = histogramme_colonne(data)
    histogramme = histogramme / histogramme.max()
    w = histogramme.shape[0]

    milieu = w // 2
    milieu_debut, milieu_fin = milieu - ECART_MILIEU, milieu + ECART_MILIEU

    y_marge = np.float64(0)
    somme_poids = np.float64(0)

    for y in range(milieu_debut, milieu_fin+1):
        poids = histogramme[y]

        somme_poids += poids
        y_marge += y * poids

    return int(y_marge / somme_poids)

def separation_page(pixels_page: Pixels):
    y_marge = find_marge_interieure(pixels_page.data)
    print(f"{y_marge=}")

    return Pixels(pixels_page.data[:, :y_marge]), Pixels(pixels_page.data[:, y_marge:])

def get_paths_lot(lot: Lot):
    liste_paths_lot = list()
    chemins_pages = lot.get_chemins_pages()

    for indice_page in range(lot.nb_pages):
        chemin_page = chemins_pages[indice_page]
        double = lot.data_double[indice_page]
        rotation_gauche, rotation_droite = lot.data_rotation[indice_page]

        if rotation_droite > 500.0 and rotation_gauche > 500:
            # On exclut les pages sans aucun label de rotation
            continue

        liste_paths_lot.append((chemin_page, double, rotation_gauche, rotation_droite))

    return liste_paths_lot

def get_paths_lots():
    liste_paths = list()

    for lot in get_lots_saved():
        liste_paths += get_paths_lot(lot)
    return liste_paths

def update_dataset():
    pass

if __name__ == '__main__':
    print(get_paths_lots())

    
