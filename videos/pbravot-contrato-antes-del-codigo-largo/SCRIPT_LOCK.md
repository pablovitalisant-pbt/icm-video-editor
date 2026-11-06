# SCRIPT_LOCK — pbravot-contrato-antes-del-codigo-largo

- Version: 1
- Fecha: 2026-10-12
- Aprobo: Pablo (opcion 1 de ESTRUCTURA.md, con repaso)
- Cambio sobre el guion: en la oracion 42 se quita "de Excel" (el contrato dice CSV).
- Fuera: tomas repetidas [13-14] y [84-85], muletillas [32] "¿Te das cuenta?" y [92] "Ok."

| # | Funcion | Desde-hasta raw (s) | Texto |
|---|---|---|---|
| 1 | HOOK | 7.07-14.26 | Cuando estás haciendo tu aplicación con Inteligencia Artificial, podrías pedirle algo como agrega un botón para exportar mis pedidos. |
| 2 | HOOK | 14.28-14.30 | Y |
| 3 | HOOK | 15.02-24.47 | la Inteligencia Artificial lo va a hacer, pero es muy probable que exporte todos los pedidos, aunque tú solo querías exportar los que aparecían en la pantalla. |
| 4 | HOOK | 24.49-26.57 | ¿Y entonces qué pasó en este caso? |
| 5 | HOOK | 26.59-28.81 | ¿Será que la Inteligencia Artificial falló? |
| 6 | HOOK | 29.65-35.74 | Bueno, tal vez, pero lo más probable es que realmente nunca le dijiste con claridad qué cosa tenía que hacer. |
| 7 | PROMESA / loop abierto | 37.01-41.71 | En el método pebrabot, antes del código hay una pausa obligatoria. |
| 8 | PROMESA / loop abierto | 43.09-49.23 | Hoy te voy a mostrar qué cosas deben quedar claras antes de que la IA se ponga a programar. |
| 9 | PROMESA / loop abierto | 50.27-54.27 | Así que vamos a usar el mismo ejemplo del principio, exportar pedidos. |
| 10 | PROMESA / loop abierto | 55.31-63.82 | Al final vas a poder hacer tres preguntas para revisar si una tarea está lista para pasar a código o si todavía falta responder algunas dudas. |
| 11 | CONTEXTO / CONTRASTE | 65.82-69.94 | Si tú le dices a la IA, agrega un botón para exportar. |
| 12 | CONTEXTO / CONTRASTE | 70.77-79.53 | Parece que está muy clara la instrucción, pero no lo está. |
| 13 | CONTEXTO / CONTRASTE | 89.56-96.58 | Con una indicación así tan genérica, en realidad no sabes si va a exportar todos los pedidos o |
| 14 | CONTEXTO / CONTRASTE | 97.56-100.41 | si solo va a exportar los pedidos que filtraste |
| 15 | CONTEXTO / CONTRASTE | 101.11-105.47 | o si el archivo lo va a exportar en Excel o en CSV |
| 16 | CONTEXTO / CONTRASTE | 106.53-113.14 | o quién puede usar ese botón de exportar, puede usarlo todos los usuarios o solo alguna o usuarios de la aplicación. |
| 17 | CONTEXTO / CONTRASTE | 114.30-118.98 | Te das cuenta entonces si no respondes estas preguntas, alguien va a tener que adivinar. |
| 18 | CONTEXTO / CONTRASTE | 120.11-126.23 | Y si nadie hace estas preguntas, la inteligencia artificial va a tomar esas decisiones por ti. |
| 19 | REVELACION / concepto con nombre | 127.66-132.96 | En el método PEBRABOT, antes de ponerse a programar, definimos un contrato. |
| 20 | REVELACION / concepto con nombre | 134.22-141.81 | Un contrato es un acuerdo claro sobre lo que se va a construir y cómo sabremos si es que quedó bien o no quedó bien. |
| 21 | REVELACION / concepto con nombre | 142.53-147.39 | No es un documento para impresionar a nadie, es una forma de evitar los malentendidos. |
| 22 | REVELACION / concepto con nombre | 147.41-148.46 | ¿Te das cuenta? |
| 23 | REVELACION / concepto con nombre | 148.47-150.38 | El típico, ah, es que yo pensé. |
| 24 | REVELACION / concepto con nombre | 151.08-152.32 | Yo pensé que hacía otra cosa. |
| 25 | DEMOSTRACION | 153.26-156.54 | Para nuestro ejemplo, el contrato podría decir algo así. |
| 26 | DEMOSTRACION | 158.02-163.37 | El usuario va a haber un botón para exportar los pedidos que aparecen después de aplicar sus filtros. |
| 27 | DEMOSTRACION | 164.50-166.12 | El archivo va a descargar |
| 28 | DEMOSTRACION | 166.92-168.66 | en formato CSV. |
| 29 | DEMOSTRACION | 169.74-176.36 | Y si no hay pedidos en pantalla, la aplicación va a mostrar un mensaje y no va a descargar un archivo vacío. |
| 30 | DEMOSTRACION | 180.49-187.19 | Ahora ya no le estamos diciendo a la inteligencia artificial solamente agrega la función de exportar. |
| 31 | DEMOSTRACION | 187.69-193.97 | Sino que le estamos diciendo qué debe hacer el botón y qué debe pasar en cada situación concreta. |
| 32 | PUNTO numerado | 195.39-201.91 | Entonces, para saber si el contrato, o sea el acuerdo, está claro, puedes usar estas tres preguntas. |
| 33 | PUNTO numerado | 202.87-203.79 | La primera pregunta. |
| 34 | PUNTO numerado | 203.81-206.47 | ¿Qué vamos a hacer exactamente? |
| 35 | PUNTO numerado | 207.07-207.84 | En nuestro ejemplo, |
| 36 | PUNTO numerado | 208.75-211.74 | vamos a exportar los pedidos que cumplen ciertos filtros. |
| 37 | PUNTO numerado | 212.68-213.62 | La segunda pregunta. |
| 38 | PUNTO numerado | 213.64-218.28 | ¿Qué va a recibir la persona después de que ocurre la acción? |
| 39 | PUNTO numerado | 218.74-221.50 | En nuestro ejemplo, la persona va a recibir un archivo |
| 40 | PUNTO numerado | 222.07-223.06 | que puede descargar. |
| 41 | PUNTO numerado | 224.09-228.44 | La tercera pregunta, ¿qué pasa cuando algo sale distinto a lo esperado? |
| 42 | PUNTO numerado | 229.34-232.20 | Por ejemplo, si no hay pedidos, ¿qué pasaría en ese caso? |
| 43 | PUNTO numerado | 232.92-234.40 | Pues va a aparecer un mensaje. |
| 44 | PUNTO numerado | 235.66-242.77 | Y si no tienes la respuesta todavía a alguna de estas preguntas, significa que todavía quedan cosas por decidir. |
| 45 | PUNTO numerado | 243.99-251.10 | No es necesario usar palabras complicadas, lo que sí es necesario es que dos personas puedan leer el contrato |
| 46 | PUNTO numerado | 251.85-255.13 | o sea el acuerdo y entiendan exactamente lo mismo |
| 47 | PUNTO numerado / REVELACION | 256.43-256.95 | pero ojo que |
| 48 | PUNTO numerado / REVELACION | 257.85-260.49 | eso no es todo todavía falta una pregunta |
| 49 | PUNTO numerado / REVELACION | 261.27-264.03 | muy muy muy importante y esa pregunta es |
| 50 | PUNTO numerado / REVELACION | 265.11-268.45 | el botón nuevo afecta otras partes de la aplicación |
| 51 | PUNTO numerado / REVELACION | 270.01-279.42 | tal vez haya que agregarlo al menú o tal vez tiene que respetar los permisos de cada usuario o tal vez la pantalla ya tiene filtros que el archivo tiene que usar |
| 52 | PUNTO numerado / REVELACION | 280.32-295.56 | Por eso, en el método PEBRABOT, antes de cerrar el contrato, o sea el acuerdo, el director técnico, que es una inteligencia artificial, revisa el proyecto y busca qué partes existentes podrían necesitar cambios para que todo funcione bien en conjunto. |
| 53 | PUNTO numerado / REVELACION | 296.46-301.79 | Entonces, si encuentran archivos o partes relacionadas, los incluyen el alcance de esa tarea. |
| 54 | PUNTO numerado / REVELACION | 302.19-305.85 | Y si no encuentran ninguna, simplemente te lo dice y te explica por qué. |
| 55 | PUNTO numerado / REVELACION | 306.93-312.03 | Así, no queda ninguna parte importante bajo un misterioso lo veremos después. |
| 56 | CONTRASTE | 312.77-313.29 | Por ejemplo, |
| 57 | CONTRASTE | 314.19-315.09 | mira este acuerdo. |
| 58 | CONTRASTE | 317.09-319.07 | Agrega un botón para exportar pedidos. |
| 59 | CONTRASTE | 319.09-321.52 | ¿Sabes qué archivo crea? |
| 60 | CONTRASTE | 322.26-322.42 | No. |
| 61 | CONTRASTE | 323.60-325.10 | ¿Sabes si exporta a todos |
| 62 | CONTRASTE | 325.90-326.92 | o solo a los filtrados? |
| 63 | CONTRASTE | 327.56-327.94 | Tampoco. |
| 64 | CONTRASTE | 327.96-330.44 | ¿Sabes qué pasa si no hay pedidos? |
| 65 | CONTRASTE | 331.22-331.46 | No. |
| 66 | CONTRASTE | 333.40-335.69 | Cacha y todavía hay demasiadas preguntas. |
| 67 | CONTRASTE | 336.42-338.12 | Ahora mira esta otra versión de |
| 68 | CONTRASTE | 339.02-339.54 | ese acuerdo. |
| 69 | CONTRASTE | 340.96-346.40 | Agrega un botón que descargue un Excel con los pedidos visibles después de aplicar los filtros. |
| 70 | CONTRASTE | 346.92-348.00 | Si no hay resultados, |
| 71 | CONTRASTE | 348.86-351.90 | muéstrame un mensaje y no descargues ningún archivo. |
| 72 | CONTRASTE | 353.06-356.04 | Cachai, este segundo acuerdo es mucho más claro. |
| 73 | CONTRASTE | 356.98-360.76 | Podemos revisarlo y decir si eso es exactamente lo que quiero. |
| 74 | CONTRASTE | 361.98-367.67 | esto no significa que ya la función está construida sino que significa que ahora tienes una descripción |
| 75 | CONTRASTE | 368.53-370.57 | muy detallada que puedes aprobar |
| 76 | REVELACION / MATIZ | 371.47-389.34 | y aquí viene una regla clave la fase A o sea la fase del contrato es bloqueante eso significa que el trabajo se detiene aquí hasta que el Product Owner o sea tú el dueño del producto apruebes el contrato que en realidad |
| 77 | REVELACION / MATIZ | 390.53-391.27 | es este acuerdo. |
| 78 | REVELACION / MATIZ | 392.01-396.03 | En el método Pebrabot, el ProductOwner, o sea, al dueño del producto que eres tú, |
| 79 | REVELACION / MATIZ | 396.91-401.60 | eres la persona que decide qué cosa, qué funciones necesita el producto. |
| 80 | REVELACION / MATIZ | 402.12-406.14 | Si el contrato dice todos los pedidos y tú querías solo los que están filtrados, |
| 81 | REVELACION / MATIZ | 406.86-411.67 | lo corriges antes de que la Inteligencia Artificial Programadora se ponga a escribir el código. |
| 82 | REVELACION / MATIZ | 419.56-419.92 | ¿Por qué? |
| 83 | REVELACION / MATIZ | 420.28-423.52 | Porque cambiar una frase en este punto es muy sencillo, |
| 84 | REVELACION / MATIZ | 424.30-434.18 | pero descubrir más adelante que se construyó otra cosa distinta a lo que tú pretendías puede costar y normalmente cuesta mucho mucho trabajo. |
| 85 | REVELACION / MATIZ | 435.06-443.17 | Por eso en el método PEBRABOT hacemos esta pausa de revisión del contrato antes de ponerse a escribir el código. |
| 86 | PAYOFF | 446.07-447.93 | Ahora repasemos el ejemplo. |
| 87 | PAYOFF | 448.53-450.73 | Queríamos un botón para exportar pedidos. |
| 88 | PAYOFF | 452.81-453.61 | Antes del código, |
| 89 | PAYOFF | 454.49-460.45 | aclaramos qué pedidos va a exportar, qué archivos va a entregar y qué pasa si no hay resultados. |
| 90 | PAYOFF | 461.58-466.24 | Después revisamos qué otras partes de la aplicación podrían verse afectadas por este cambio. |
| 91 | PAYOFF | 467.02-473.18 | Y recién cuando el product owner, o sea tú, aprueba ese contrato, el trabajo puede avanzar. |
| 92 | CTA + Cierre | 476.07-479.19 | Ahora piensen una función que quieras agregar a tu aplicación |
| 93 | CTA + Cierre | 482.89-490.04 | y preguntate ¿Puedo explicar en detalle qué debe hacer, qué resultado debe entregar y qué pasa si algo sale mal? |
| 94 | CTA + Cierre | 491.20-495.44 | y si quieres practicar puedes escribir tu ejemplo acá en los comentarios y |
| 95 | CTA + Cierre | 496.28-501.46 | puedes utilizar esta frase algo así como quiero que mi aplicación XXX haga |
| 96 | CTA + Cierre | 502.42-504.16 | tal cosa y si ocurre |
| 97 | CTA + Cierre | 505.02-507.42 | esto entonces debe hacer esto otro |
| 98 | CTA + Cierre | 509.06-512.79 | en el próximo vídeo vamos a ver cómo pensar en los riesgos |
| 99 | CTA + Cierre | 513.53-519.49 | para mitigarlos y cómo preparar pruebas para intentar encontrar fallas antes de construir nada |
| 100 | CTA + Cierre | 520.73-521.47 | Sígueme para más. |

Sin voz: nada.

Nota B06: fila de la oracion 12 termina en 73,70 s (se quita audio sin palabras despues de 'no lo esta').

Nueva version (B11, 2026-10-12): mismo texto; las oraciones seguidas del raw van en un solo tramo para que los cortes no repitan sonidos (ver script-lock.json, nota_union).
