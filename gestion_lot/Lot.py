from pathlib import Path
import json

from time import time, localtime
from PIL import Image
import numpy as np

class Lot:
    def __init__(self, chemin_lot: Path):
        self.chemin_lot = chemin_lot
        self.chemins_pages = None

        self.nb_pages = count_pages(self.chemin_lot)
        self.nom = remplacer(self.chemin_lot.name)
        self.get_data_json()

    def get_data_json(self):
        with open(self.chemin_lot / "data.json", "r", encoding="utf-8") as fichier:
            data = json.load(fichier)

        self.date_download = data["date_download"]
        self.url = data["url"]
        self.date_download = data["date_download"]

        self.data_disqualified = int_vers_bools(data["data_disqualified"], self.nb_pages)
        self.data_double = int_vers_bools(data["data_double"], self.nb_pages)
        self.data_rotation = list_vers_array(data["data_rotation"], (self.nb_pages, 2))
   
    def get_chemins_pages(self):
        if self.chemins_pages is None:
            self.chemins_pages = get_chemins_pages(self.chemin_lot)
        return self.chemins_pages

    def save_json(self):
        data = {
            "url": self.url,
            "date_download": self.date_download,

            "data_disqualified": bools_vers_int(self.data_disqualified),  # Les pages à lire
            "data_double": bools_vers_int(self.data_double),
            "data_rotation": list(self.data_rotation.flatten()),
        }

        save_json(data, self.chemin_lot)

    def changer_rotation(self, rotation: float, indice_page: int, indice_side: int):
        if not self.data_double[indice_page]:
            indice_side = 0
        self.data_rotation[indice_page, indice_side] = rotation

def count_pages(chemin_lot: Path):
    return len(list(chemin_lot.glob("*.jpg")))

def get_chemins_pages(chemin_lot):
    chemins_pages = list(chemin_lot.glob("*.jpg"))
    chemins_pages.sort(key=lambda chemin_page: int(chemin_page.stem))
    return chemins_pages

def int_vers_bools(n: int, nb_pages: int):
    return np.array([(n >> i) & 1 for i in range(nb_pages)], dtype=bool)

def bools_vers_int(array_bools):
    packed_byte_array = np.packbits(array_bools.astype(np.uint8))
    return int.from_bytes(packed_byte_array, byteorder="big")

def list_vers_array(liste: list, shape: tuple):
    return np.array(liste).reshape(shape)

def remplacer(nom_lot):
    return nom_lot.replace("~", "/").replace("#", ":")

def clean_date(date_download):
    delta_time = int(time() - date_download)

    if delta_time < 60:
        return f"{delta_time}s"
    elif delta_time < 3600:
        return f"{delta_time//60}min"
    elif delta_time < 86400:
        return f"{delta_time//3600}h"
    elif delta_time < 2592000:
        return f"{delta_time//86400}j"
    elif delta_time < 31104000:
        return f"{delta_time//2592000}m"
    return f"{delta_time//31104000}a"

def clean_url(url: str):
    idx_debut = url.find("//") + 1
    url = url[idx_debut+1:]
    idx_fin_slash = url.find("/")
    idx_debut_slash = url[::-1].find("/")
    
    if idx_fin_slash == -1 or url.count("/") == 1:
        return url
    return f"{url[:idx_fin_slash]}/.../{url[-idx_debut_slash:]}"

def clean_nom(lot: Lot):
    nom = lot.nom
    indice_tiret = len(nom) - nom[::-1].find("-")

    if len(nom[:indice_tiret]) < 12:
        return nom
    return f"{nom[:6]}... -{nom[indice_tiret:]}"

def trie_lots(lots: list[Lot], type_trie: str):
    reverse = True
    if type_trie == "pages":
        key = lambda lot: lot.nb_pages
        
    elif type_trie == "nom":
        key = lambda lot: lot.nom
        reverse = False
    else:
        key = lambda lot: lot.date_download
    lots.sort(key=key, reverse=reverse)

def get_lots_saved(lots_show: list[Lot]=list(), type_trie: str="nb_pages"):
    chemins_lot_show = [lot.chemin_lot for lot in lots_show]

    chemins_lot = [chemin_lot for chemin_lot in chemin_lots.iterdir() if (chemin_lot.is_dir() and not chemin_lot in chemins_lot_show)]
    lots = [Lot(chemin_lot) for chemin_lot in chemins_lot] + lots_show
    trie_lots(lots, type_trie)
    return lots

def creation_json(chemin_lot: Path, url_lot: str):
    nb_pages = count_pages(chemin_lot)
    chemins_pages = get_chemins_pages(chemin_lot)

    width_max, height_max = 0, 0
    data_disqualified = np.zeros(nb_pages, dtype=bool)
    data_double = np.zeros(nb_pages, dtype=bool)

    # Recherche des dimensions maximales & classification des doubles pages
    for indice, chemin_page in enumerate(chemins_pages):
        img = Image.open(chemin_page)
        w, h = img.size

        # Dimensions maximales
        if w > width_max:width_max = w
        if h > height_max:height_max = h

        # Classification des doubles pages
        if w >= h:
            data_double[indice] = True
    # Disqualification des images 2x plus petite que le max
    nb_pixels = (width_max*height_max) / 2
    for indice, chemin_page in enumerate(chemins_pages):
        img = Image.open(chemin_page)
        w, h = img.size

        if w*h < nb_pixels:
            data_disqualified[indice] = True

    # 1000.0 angle énorme pour signifier que la valeur n'a pas été rentré par l'utilisateur
    data_rotation = [1000.0 for _ in range(nb_pages*2)]

    data = {
        "url": url_lot,
        "date_download": time(),

        "data_disqualified": bools_vers_int(data_disqualified), # Les pages à lire
        "data_double": bools_vers_int(data_double),
        "data_rotation": data_rotation,
    }

    save_json(data, chemin_lot)


def save_json(data: dict, chemin_lot: Path):
    with open(chemin_lot / "data.json", "w", encoding="utf-8") as fichier:
        json.dump(data, fichier, indent=4, ensure_ascii=False)

chemin_lots = Path("Lots_ArkGlyph")


if __name__ == '__main__':
    chemins_lot, noms_lots = get_lots_saved(list())
    print(chemins_lot, noms_lots, "\n")

    if  chemins_lot:
        creation_json(chemins_lot[0], "www.test.com")

        lot_1 = Lot(chemins_lot[0])
        print(lot_1.chemins_pages[0].resolve(), "\n")
        print(lot_1.chemins_pages, "\n")

        post_traitement(lot_1)
        print(lot_1.nom, lot_1.data_disqualified, lot_1.width_max, lot_1.height_max)


