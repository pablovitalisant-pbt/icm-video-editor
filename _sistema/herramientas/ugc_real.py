#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ugc_real.py - el texto fijo del metodo UGC real para `nano-banana-pro`.

No es un script: es un **modulo**. Todos los cambios van en un solo prompt (A-051):
la foto de referencia se recrea como una foto real y la persona es otra.
"""

BASE = ("Use the reference image as the base and recreate it as a new, real phone photo. "
        "Keep exactly the same camera angle, framing, distance, lighting, background, and "
        "every object with its shape, color and position. Keep the unpolished phone look: "
        "natural grain and noise, slight softness, real skin texture with pores and small "
        "imperfections, video-like compression, no retouching, no professional styling, no "
        "bokeh, no extra shine, no added objects.")
PERSONA = ("The person must be a different, non-identifiable person, not the one in the "
           "reference: change the eye color, the nose shape, the face shape and the "
           "hairline, while keeping the same pose, body position, type of clothing, "
           "expression and energy.")
PARTE = ("The hands, arms or body belong to a different person, with different skin details, "
         "while keeping the same position, gesture and action. Do not add a face, a head or "
         "any other person that is not in the reference.")
CIERRE = ("Nothing else changes. No text, captions, logos or watermarks anywhere. Do not "
          "show a doctor, nurse or any health professional as an authority figure.")


VALORES = ("cara", "parte", "no")


def valor_persona(persona):
    """`cara`, `parte` o `no` (S-159; True = cara, False = no); otro valor: ValueError."""
    if persona is True or persona is False:
        return "cara" if persona else "no"
    if persona not in VALORES:
        raise ValueError(f"persona tiene que ser 'cara', 'parte', 'no', true o false: {persona!r}")
    return persona


def prompt_imagen(cambios, persona="parte"):
    """El prompt completo: BASE, PERSONA o PARTE (S-159: con solo una mano, PERSONA agregaba
    una cara), los cambios y el CIERRE."""
    persona = valor_persona(persona)
    cambios = (cambios or "").strip().rstrip(".")
    if len(cambios) > 600:
        raise ValueError("los cambios tienen que tener 600 caracteres o menos")
    texto = BASE + " "
    if persona != "no":
        texto += (PERSONA if persona == "cara" else PARTE) + " "
    if cambios:
        texto += "Also: " + cambios + ". "
    return texto + CIERRE
