# Pone en visual-moments.json los efectos de sonido segun la pauta del estilo (EDITING_STYLE §9, U01 2026-10-04):
# cada efecto anclado a la misma palabra que el golpe o el corte que acompana; sin abusar (no en cada pieza que entra).
# Uso, desde la raiz del ICM: python videos/<id>/poner_efectos.py videos/<id>/visual-moments.json
import json, sys
ruta = sys.argv[1]
vm = json.load(open(ruta, encoding="utf-8"))
# por momento: el efecto de cada golpe, en orden (None = ninguno)
TIPOS = {
    2: ["whoosh", None, "error"],                  # entra el primer grafico (Pablo, 2026-10-04: que se oiga) / herramienta / se tacha: error
    3: ["whoosh", None, "ding"],                   # corte a completa / barras / para ti: se confirma
    4: [None, None, "pop", "ding"],                # ventana / lugares / la ficha 1 se enciende / Tu, el elegido
    5: ["whoosh", None],                           # corte a completa
    6: ["ding", "ding", "ding"],                   # tres interruptores que se prenden
    7: ["whoosh", "pop"],                          # corte a completa / la ficha del Director Tecnico
    8: [None, "ding", "ding"],                     # ventana / Claude y ChatGPT se prenden
    9: ["teclado", "pop"],                         # se escribe Tu vision / el compas la toma
    10: ["whoosh", None],                          # corte a completa
    11: [None, "pop"],                             # tarjeta / la ficha del Programador
    12: ["whoosh", "teclado", None],               # corte a completa / se escribe Claude Code
    13: [None, None],
    15: ["pop"],                                   # la barra que se divide
    16: ["golpe_grave", None, None, None, "magia"],  # remate: bass drop en el cambio; cierre: el resultado final
}
RISER_ANTES_DE = 16      # el riser termina en el corte al remate
RISER_PICO_S = 2.45      # donde esta lo mas fuerte del riser (sonidos/kit-extra.json)
n_ef = 0
for m in vm["momentos"]:
    ef = []
    if m["n"] == 14:                               # corte a la persona a pantalla completa
        ef.append({"tipo": "whoosh", "en": m["desde"]})
        # el riser arranca dentro de este momento y su pico cae en el corte al remate (55,892 s, de paquetes.json: g16)
        ef.append({"tipo": "riser", "en": round(55.892 - RISER_PICO_S, 3)})
    for tipo, golpe in zip(TIPOS.get(m["n"], []), m.get("grafico", {}).get("golpes", [])):
        if tipo:
            ef.append({"tipo": tipo, "en": golpe["en"]})
    m["efectos"] = ef
    n_ef += len(ef)
json.dump(vm, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK", n_ef, "efectos")
