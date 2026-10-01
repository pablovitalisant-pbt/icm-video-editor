# A06_narrativa — la gramática narrativa de la referencia

Un solo trabajo: saber qué función cumple cada tramo de la referencia, en qué orden, con qué ritmo de palabras, cambios de imagen y efectos, y con qué recursos retiene al espectador (v2 §8 pasos 22-23; C-3). No se copia el contenido (temas, cifras, historias): se extrae la gramática. Uso (A-015): el estilo (A07) toma de aquí cómo se edita cada función cuando aparece; el orden y las proporciones del referente NO pasan al estilo (la estructura de cada video se decide en B05 con su raw).

## Entradas

- `referencias/<id>/analisis/reference-transcript.json` (A03).
- Para medir: `referencias/<id>/analisis/eventos/` y `_exploracion/suaves_clasificados.tsv` (A04); `referencias/<id>/analisis/audio/sfx/sfx.json`, `audio/_exploracion/sfx_clasificados.tsv` y `audio/demucs/htdemucs/reference/vocals.wav` (A05).
- Referencia: `_sistema/herramientas/CONTEXT.md`, sección narrativa.py.
- No cargar: hojas de imágenes ni espectrogramas (A06 trabaja con el texto y las medidas).

## Proceso

Desde la raíz del ICM, en PowerShell. `R` = `referencias\<id>\analisis` y `PY` = `_sistema\herramientas\.venv\Scripts\python.exe` (marcadores: en cada comando va la ruta real).

1. Leer la transcripción por segmentos: `(Get-Content R\reference-transcript.json -Raw | ConvertFrom-Json).segments | ForEach-Object { "[{0:N1}] {1}" -f $_.start, $_.text.Trim() }` (10 min ≈ 3.500 tokens).
2. Dividir en secciones seguidas, sin huecos ni solapes, y darle a cada una su función. Vocabulario: HOOK, CONTEXTO, PROBLEMA, PRUEBA (autoridad, credenciales), PROMESA (qué se va a ver, loop abierto), PUNTO (punto numerado del desarrollo), HISTORIA, DEMOSTRACION (experimento, datos en pantalla), CONTRASTE, REVELACION (principio que lo explica todo), MATIZ (responde una objeción), DESAFIO, PASOS (acciones concretas), PAYOFF (remate), CTA, EXTRA. Solo las que existen: no se asume que un video las tiene todas. Los cortes entre secciones caen en el inicio de un segmento de la transcripción. Escribir `R\narrativa\secciones.json`: `[{"nombre", "funcion", "inicio_s", "fin_s"}]` (modelo: `referencias/alex-hormozi-21flGkcZO3A/analisis/narrativa/secciones.json`).
3. Medir (~5 s): `PY _sistema\herramientas\narrativa.py R\narrativa\secciones.json R\reference-transcript.json R\narrativa\densidad.json --eventos R\eventos --suaves-tsv R\_exploracion\suaves_clasificados.tsv --sfx R\audio\sfx\sfx.json --sfx-tsv R\audio\_exploracion\sfx_clasificados.tsv --voz R\audio\demucs\htdemucs\reference\vocals.wav`.
4. Anotar los dispositivos de retención con su segundo y la frase exacta: contradicción, promesa de dato, loop abierto, numeración, llamado directo, historia, experimento, anticipación ("mira esto"), énfasis, ranking, CTA intermedio, concepto con nombre propio, desafío, remate en tres golpes, u otro nuevo (se agrega a esta lista).
5. Escribir `R\reference-narrative.json` (modelo y script que lo arma: `referencias/alex-hormozi-21flGkcZO3A/analisis/narrativa/armar_narrativa.py`; se copia a `R\narrativa\`, se cambian los textos y se corre con la carpeta `R` como carpeta actual, porque usa rutas relativas a `R`).

## Salidas

- `R/narrativa/secciones.json`, `R/narrativa/densidad.json` (narrativa.py).
- `R/reference-narrative.json`: `regla`, `estructura` (por sección: función, qué hace en una línea sin el contenido, segundos por cambio, palabras por plano, efectos), `gramatica` (orden de funciones, hitos en segundos y en % del video, peso de cada función, cómo es el gancho), `densidad` (global + lectura), `dispositivos_de_retencion`, `patron_de_retencion`.
- Sigue A07.

## Revisión

Sin parada de Pablo (A-008). Chequeo: las secciones cubren el video entero sin solapes (narrativa.py falla si no); cada sección tiene su "qué hace" sin repetir el contenido del referente.

## Medido

- 2026-09-30, `alex-hormozi-21flGkcZO3A`: 16 secciones. Arranque de 38,8 s (6 % del video): gancho de 4,4 s (pregunta + contradicción), credenciales con 4 cifras, promesa con loop abierto. CTA intermedio al 52 %, remate al 97 %. Las demostraciones son el 36 % del video.
- Densidad: arranque con un cambio cada 0,9-2,5 s y 4-11 palabras por plano (11 de los 15 efectos); desarrollo con un cambio cada 4-16 s y 15-60 palabras por plano; el CTA vuelve a ser denso (1,9 s). 62 % de los cambios caen dentro de una oración; 29 % en una palabra enfatizada (el 20 % de las palabras lo es).
- 16 dispositivos de retención, uno cada 30-60 s.
- Leer la transcripción de 10 min: ~3.500 tokens; narrativa.py: ~5 s.
- 2026-10-01, prueba de punta a punta (auditoría), 90 s: narrativa.py 1 s (4 secciones). El modelo armar_narrativa.py copiado sin cambiar sus textos falla con `KeyError` (el diccionario de "qué hace" es del referente): es un modelo, se cambian los textos antes de correrlo.
