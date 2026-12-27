from ArkMage.image import ouvrir_image
from ArkMage.rotation import rotation

def show_correction(chemin_img: str, angle: float):
    pixels = ouvrir_image(chemin_img)
    print("Rotation de l'image")
    pixels_tourner = rotation(pixels, -angle)

    print("Affichage de l'image")
    pixels_tourner.show()



if __name__ == '__main__':
    pixels = ouvrir_image()
    rotation(pixels, -90.0).show()