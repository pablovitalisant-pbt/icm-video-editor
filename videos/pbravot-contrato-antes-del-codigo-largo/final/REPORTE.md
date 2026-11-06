# REPORTE — pbravot-contrato-antes-del-codigo-largo

## Video
- Archivo: `videos/pbravot-contrato-antes-del-codigo-largo/final/FINAL.mp4` (mismo archivo que el candidato aprobado: si)
- Formato medido (ffprobe): 1920 x 1080, h264 a 30/1 cps; audio aac 48000 Hz, 2 canales
- Duracion: 358.87 s; peso: 333.7 MB
- Estilo de edicion: alex-hormozi; estilo de graficos: liquid-glass; formato: largo; sin marca ni logo
- Pedido de Pablo por encima de los estilos: fondos claros y color brillante y vibrante

## Material
- `videos/pBravoT - 002/VID_20261012_124041.mp4` (1920 x 1080, 30 cps variable, 530 s) y `guion.txt`

## Estructura (SCRIPT_LOCK.md)
- HOOK (6 filas)
- PROMESA / loop abierto (4 filas)
- CONTEXTO / CONTRASTE (8 filas)
- REVELACION / concepto con nombre (6 filas)
- DEMOSTRACION (7 filas)
- PUNTO numerado (15 filas)
- PUNTO numerado / REVELACION (9 filas)
- CONTRASTE (20 filas)
- REVELACION / MATIZ (10 filas)
- PAYOFF (6 filas)
- CTA + Cierre (9 filas)

## QA
- qa_final del FINAL: OK (14 controles en verde de 14)
- Autoevaluacion B10c: ver `graficos/autoeval/veredicto.json`

## Musica
- El estilo no lleva musica.

## Lo que paso (de ejecucion.md)
## B01
- Marca: ninguna, sin logo (Pablo, respuesta a la parada de inicio).
- Estilo de gráficos "glass" del pedido = liquid-glass (único estilo glass del motor actual; glass-morphism es del motor anterior y no se usa).
- Para los reels: "pizarra blanca" = infografia-pizarra; "kinetic" = tipografia-cinetica.
- Video principal: VID_20261012_124041.mp4 (único video de la carpeta).
- Fondos claros y grading brillante/vibrante: pedido explícito de Pablo, vale por encima del estilo y del perfil largo (que oscurece el lado del panel).

## B02-B05
- Tramo: el guion entero (pedido: video largo completo).
- Tomas repetidas: se usa la toma 1 de [11-12] y la toma 2 de [86-87].
- CSV/Excel: propuesta de cortar 'de Excel' en [42]; va en el Decidi yo de B05.
- Reels: plan previsto de 6 reels en ESTRUCTURA.md (cada uno sera un video aparte).
- B06: el tramo de la oracion 12 terminaba en 79,53 s con 4,4 s de audio sin palabras (raw 75,13-79,53, no transcrito): se corto en 73,70 (fin de 'esta.'). El texto del script lock no cambia.
- B08 color: color.py --igualar daba luma 0,66 -> 0,47 (fondo gris y apagado). Por el pedido de Pablo (fondos claros, grading brillante y vibrante) se uso un filtro propio: brillo -0,06, contraste 1,22, saturacion 1,85, leve frio (montaje/color-filtro-pablo.json). en_limite del estilo: S.
- B08 QA narrativo (1a vuelta): 99/100 lineas; 'version de ese acuerdo' sonaba 'version y se acuerda' (el corte entre las oraciones 69 y 70 dejaba 0 s de pausa). Script lock v2: 69-70 en un solo tramo, mismo texto. Se rehizo cortes, visual-moments, plan, corte y color. Variantes de transcripcion aceptadas: 'encuentras' por 'encuentran' (53-54), 'Te da cuenta' (22), 'Cachai' omitido por WhisperX (verificado en un recorte: se oye).
- B10: la composicion Montaje de Remotion toma el tamano de estilo.formatos.reel (Root.tsx), asi que persona.mp4 salio 1080 x 1920 con el 16:9 al medio. Arreglo por video, sin tocar el ICM: en plan/plan.json, estilo.formatos.reel.ancho/alto = 1920/1080 (copia del original en plan/plan-reel-dims.json). Para el ICM: Montaje no soporta formato largo.

## B10b
- Primera version de los graficos corria y achicaba a la persona recortada (fondo pastel): el control de la persona marco CORTE en casi todos (el encuadre de este material corta la cabeza y los hombros). Segunda version: la persona nunca se corre ni se achica; va a pantalla completa o dentro de una ventana de vidrio con su fondo real (derecha o izquierda, chica o grande), y el grafico en el resto, sobre fondo pastel claro.
- Vidrio claro (blanco al 58 %) y texto violeta profundo, en vez del vidrio violeta oscuro de la guia: pedido de Pablo de fondos claros.
- Control de la persona: 0 tapadas, 0 cortes. Variedad: 0 repiten (12 de 24 momentos con la persona grande al centro: los tramos sin grafico).
- Los paginas usan XMLHttpRequest para leer paquetes.json (fetch no lee file:// en el render).

## B10c
- Critico: el mismo agente. Se miraron los 24 bordes de entrada/salida de graficos y las 5 muestras; los 109 bordes que son solo cortes de la misma camara (jump cuts 1,0/1,2) se marcaron bien sin abrir cada imagen.
- Fidelidad FUERA (10): ritmo mas denso que la referencia (cada corte de pausa lleva cambio de encuadre, regla de B06); voz -14,5 LUFS (ajuste de Pablo en el estilo, -14); color mas luminoso y frio que la referencia (pedido de Pablo: brillante y vibrante); menos pausas largas. No se tocaron: mandan el estilo ajustado por Pablo y su pedido.

## B11, notas de Pablo (2026-10-12 21:58)
- Sonidos dobles ('S dobles', 'pregunta-ta'): cortes.py ponia margen antes y despues en cada corte entre tramos, y entre oraciones seguidas casi pegadas (hueco < 0,25 s) los dos margenes se pisaban y repetian 0,1-0,25 s de audio. Arreglo: las oraciones seguidas del raw (hueco < 1 s, sin oracion salteada) van en un solo tramo y cortes.py recorta las pausas por energia (script-lock nueva version; la anterior en script-lock-v1/v2.json). --post 0,12 (antes 0,08) para no comerse el final de las palabras. Verificado: 0 solapes.
- La posicion de cada grafico, efecto y encuadre se recalculo con los tiempos nuevos (anclas por palabra dentro del rango de su oracion).
- Efecto feo al inicio: era el 'drop' (barrido sintetico de agudo a grave, 2,7 s) en 'todos'; cambiado por 'pop'.
- Frase final mal cortada ('quiero que mi aplicacion ___ haga tal cosa y si ocurre esto...'): los cortes entre oraciones se comian palabras dichas despues de 'haga' (501,6-502,1 s) y el final de 'ocurre'; ahora esas oraciones van en un solo tramo.
- Entre las oraciones 79 y 80 se deja el corte para no meter una respiracion (391,5-392 s).
- Recorte de la persona y control de la persona no se rehicieron: ninguna composicion los usa ahora (persona entera o en ventana) y las composiciones no cambiaron.

- 2026-10-12 23:30 Re-render tras notas B11 terminado: QA ok (358,87 s, -14,5 LUFS, pico -2,6 dBTP). Transcripcion WhisperX del inicio y del cierre limpia (frase final completa: 'haga tal cosa y si ocurre esto entonces debe hacer esto otro'). Hoja de cuadros revisada. Vistas previas v2 enviadas a Pablo.

## Tiempos
```
etapa     vuelta  trabajo  espera
B01            1     0.4     0.0
B02            1     4.2     0.0
B03            1     1.7     0.0
B04            1     1.4     0.0
B05            1     0.2    30.8
B06            1     9.0     0.0
B07            1     0.1     0.0
B08            1    33.2     0.0
B09            1     0.6     0.0
B10            1    13.7     0.0
B10b           1   190.0     0.0
B10c           1    10.1     0.0
B11            1     0.0   327.8
B12            1     0.0     0.0
Total: 266.9 min de trabajo + 358.6 min de espera
```
