"""medir.py — ancho real de un texto con las fuentes del estilo (B10b)."""
import sys
from PIL import ImageFont

FUENTES = {
    "titulos": "videos/pbravo-cambio-paradigma-reel-2/graficos/estilo/fuentes/BowlbyOne-Regular.ttf",
    "texto": "videos/pbravo-cambio-paradigma-reel-2/graficos/estilo/fuentes/Inter-wght.ttf",
}


def main():
    rol = sys.argv[1]
    tam = int(sys.argv[2])
    f = ImageFont.truetype(FUENTES[rol], tam)
    for texto in sys.argv[3:]:
        print(f"{rol} {tam}px  {texto!r}: {f.getlength(texto):.0f} px")


if __name__ == "__main__":
    main()
