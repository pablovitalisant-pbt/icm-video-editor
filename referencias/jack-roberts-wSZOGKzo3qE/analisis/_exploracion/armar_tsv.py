# Escribe las clasificaciones de A04/A05 (miradas en las hojas) y las secciones de A06. Carpeta actual: referencias/<id>/analisis
import json, os
ev = [
 (1, 0.07, "INICIO", "PARTIDA", "abre en pantalla partida: mosaico de tarjetas que se desliza arriba, persona abajo"),
 (2, 1.67, "PARTIDA", "COMPLETA_CLARA", "corte seco a grafico a pantalla completa; el objeto entra creciendo en ~0,13 s"),
 (3, 2.00, "COMPLETA_CLARA", "COMPLETA_CLARA", "el grafico cambia por dentro (destello y contenido nuevo)"),
 (4, 2.64, "COMPLETA_CLARA", "PARTIDA", "corte seco a partida; tarjeta con contador que baja y vinetas que entran una a una"),
 (5, 3.94, "PARTIDA", "PARTIDA", "cambia solo el grafico de arriba (fondo oscuro, logo que se arma); la persona sigue"),
 (6, 5.04, "PARTIDA", "COMPLETA_OSCURA", "corte seco a grafico completo oscuro (carrusel de objetos)"),
 (7, 7.34, "COMPLETA_OSCURA", "PARTIDA", "corte seco a partida; grilla y cursor"),
 (8, 7.74, "PARTIDA", "PARTIDA", "el grafico de arriba cambia por dentro (clic del cursor)"),
 (9, 8.78, "PARTIDA", "COMPLETA_CLARA", "corte seco a grafico completo claro (editor)"),
 (10, 9.88, "COMPLETA_CLARA", "PARTIDA", "corte seco a partida; panel con interruptores que se prenden"),
 (11, 11.04, "PARTIDA", "COMPLETA_OSCURA", "corte seco a completo oscuro (resultado 1)"),
 (12, 11.81, "COMPLETA_OSCURA", "COMPLETA_OSCURA", "corte dentro del grafico (resultado 2)"),
 (13, 12.68, "COMPLETA_OSCURA", "COMPLETA_OSCURA", "corte dentro del grafico (resultado 3)"),
 (14, 13.08, "COMPLETA_OSCURA", "PARTIDA", "corte seco a partida; barra de progreso que se llena"),
 (15, 13.81, "PARTIDA", "PERSONA", "corte seco a la persona a pantalla completa, cerrada (cara grande), sin grafico"),
 (16, 14.48, "PERSONA", "PARTIDA", "corte seco a partida; grilla que va cambiando"),
 (17, 15.45, "PARTIDA", "COMPLETA_CLARA", "corte seco a completo claro; diagrama que se arma por partes (4 barras en ~1,5 s)"),
 (18, 17.52, "COMPLETA_CLARA", "PARTIDA", "corte seco a partida; texto que se escribe en una caja"),
 (19, 19.02, "PARTIDA", "COMPLETA_CLARA", "corte seco a completo claro; grilla de 4 que se llena"),
 (20, 21.05, "COMPLETA_CLARA", "PARTIDA", "corte seco a partida; foto con marco y contador de dinero que sube"),
 (21, 22.32, "PARTIDA", "PARTIDA", "cambia la imagen del marco; el contador sigue subiendo"),
 (22, 23.82, "PARTIDA", "COMPLETA_CLARA", "corte seco a completo claro; resumen (pedido + resultado + logo)"),
 (23, 25.43, "COMPLETA_CLARA", "MOSAICO_CTA", "corte seco al cierre: mosaico de tarjetas de otros videos que flotan"),
 (24, 27.03, "MOSAICO_CTA", "MOSAICO_CTA", "las tarjetas del mosaico cambian de contenido"),
 (25, 27.36, "MOSAICO_CTA", "MOSAICO_CTA", "las tarjetas del mosaico cambian de contenido"),
 (26, 28.66, "MOSAICO_CTA", "MOSAICO_CTA", "las tarjetas del mosaico cambian de contenido"),
]
su = [(1, 1.067733, "pico", "GRAFICO_SE_ARMA"), (2, 18.1181, "gradual", "GRAFICO_SE_ARMA"), (3, 26.026, "gradual", "GRAFICO_SE_ARMA")]
os.makedirs("_exploracion", exist_ok=True); os.makedirs("audio/_exploracion", exist_ok=True); os.makedirs("narrativa", exist_ok=True)
with open("_exploracion/eventos_clasificados.tsv", "w", encoding="utf-8") as f:
    for e in ev: f.write("\t".join(str(x) for x in e) + "\n")
with open("_exploracion/suaves_clasificados.tsv", "w", encoding="utf-8") as f:
    for s in su: f.write("\t".join(str(x) for x in s) + "\n")
open("audio/_exploracion/sfx_clasificados.tsv", "w", encoding="utf-8").close()
sec = [
 {"nombre": "gancho", "funcion": "HOOK", "inicio_s": 0.0, "fin_s": 4.032},
 {"nombre": "que_es", "funcion": "CONTEXTO", "inicio_s": 4.032, "fin_s": 7.433},
 {"nombre": "como_se_usa", "funcion": "PASOS", "inicio_s": 7.433, "fin_s": 13.894},
 {"nombre": "segundo_punto", "funcion": "PUNTO", "inicio_s": 13.894, "fin_s": 21.116},
 {"nombre": "remate", "funcion": "PAYOFF", "inicio_s": 21.116, "fin_s": 25.597},
 {"nombre": "cierre", "funcion": "CTA", "inicio_s": 25.597, "fin_s": 29.559},
]
json.dump(sec, open("narrativa/secciones.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK", len(ev), "eventos,", len(su), "suaves,", len(sec), "secciones")
