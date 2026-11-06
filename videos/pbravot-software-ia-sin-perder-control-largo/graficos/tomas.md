# tomas.md — plan del tratamiento gráfico

Estilo de gráficos `3d-estilizado` (guia.md): estudio casi negro #101319 con halo naranja al 12 %, piso con reflejo, piezas con volumen por luz (esfera, caja redondeada, disco), pictogramas `fill` en silueta doble (sombra + claro al 92 %), acento naranja #FF8A2B, contra azul #4C9BFF, neutro #F2F5FA, acero #9AA5B5. Letra Hanken Grotesk 800/900 en títulos, 500 en etiquetas; tinta clara. Resortes: piezas `pesado` (vienen desde atrás: más chicas y apagadas), textos `ui` después de su pieza.
Video sin marca y sin logo. Formato largo 1920 × 1080: todo lo que se lee dentro de x 96-1824, y 54-972; texto principal de 56 px o más, nada bajo 36 px. Sin subtítulos (el estilo de edición no los lleva).

## Composiciones (la persona siempre adelante; nunca se dibuja nada encima de ella)

- **I**: la persona corrida a la izquierda (el cuadro entero se desplaza con su fondo real), el estudio ocupa la derecha y la pieza vive ahí.
- **D**: espejo de I: persona a la derecha, estudio a la izquierda.
- **R**: espejo de V: la persona recortada chica, apoyada abajo a la derecha; la pieza ocupa la izquierda y el centro.
- **V**: estudio a pantalla completa; la persona recortada achicada, apoyada abajo a la izquierda (su borde cortado sigue pegado al borde de abajo); la pieza grande ocupa el resto.
- **P**: pantalla: solo el estudio (la persona sale empujada por el estudio, sin taparla); para los tres diagramas que necesitan todo el ancho.
- Sin gráfico: la persona a pantalla completa con su fondo real.

Entrada de la composición: el estudio entra deslizándose desde su lado con resorte (0,45 s) y la persona se corre a la vez; salida al revés en los últimos 0,4 s del gráfico. Nunca un fundido solo.

## Gráficos (golpes del plan de B06; cada cosa entra en su palabra)

| g | Comp | Función | Qué se entiende sin sonido | Piezas |
|---|---|---|---|---|
| g01 HOOK | R | refuerzo de guion | alguien le pide "hazme una app" a la IA y recibe algo que solo se ve bonito | izquierda: globo de diálogo con «Hazme una app»; derecha (en "bonito"): ventana de app naranja con destello y "Se ve bonita" |
| g02 HOOK | P | sustitución de lo invisible | pedir sin decir qué necesitas = casa sin planos, sin piezas y sin revisar | esfera de gel naranja con "?" + "Nunca dijiste qué necesitabas"; casa grande sobre el piso; "Sin planos / Sin piezas definidas / Sin revisar" con X; llave naranja: "¿Y te entregan las llaves?" |
| g03 PRUEBA | V | refuerzo de guion | el método tiene nombre y se usa en software real en producción | caja grande "PBRAVOT"; bodega + camión: "Software en producción" / "alto volumen de mercadería" |
| g04 PROMESA | D | segmentación | lo que trae el video y la regla final | tres cajas que entran una por palabra (engranaje, personas, pausa), "Decides → Dirige → Ejecuta"; candado naranja "Al final: la regla" |
| g05 CONTEXTO | V | simplificación de datos | el ejemplo: app de pedidos con cliente, producto y cantidad; inventado | tarjeta 3D "Registrar pedidos", pastilla "Ejemplo inventado", tres filas; "¿Qué hace exactamente? ¿Cómo se revisa?" |
| g06 PUNTO | I | segmentación | parte 1; la IA no decide el negocio | disco "1" + "Tú decides qué se construye"; robot + tienda prohibida: "La IA no decide tu negocio" |
| g07 PUNTO | D | sustitución de lo invisible | "¿se puede editar un pedido?" es decisión de negocio y la toma la persona | tarjeta con la pregunta; esferas SÍ / NO; "Decisión de negocio"; persona naranja "La decides tú" |
| g08 REVELACION | R | refuerzo de guion | el rol se llama Product Owner y hace tres cosas | corona naranja sobre pedestal "Product Owner"; "Qué va primero / Qué queda fuera / Revisas el resultado" |
| g09 PUNTO | D | sustitución de lo invisible | lo que no se sabe queda pendiente; la IA no inventa | nota "Pregunta pendiente"; robot + prohibido "La IA no inventa reglas" |
| g10 PUNTO | V | simplificación de datos | parte 2: tres roles | "Parte 2 · Tres roles"; tres cajas: Product Owner "Decide y revisa", Director Técnico "Convierte tu decisión en un plan", Programador "Claude Code escribe el código" |
| g11 PUNTO | P | sustitución de lo invisible | la casa: tú → arquitecto → equipo; sin plano se adivina; igual en software | tres pedestales con persona / plano / casco; aviso "Cambia sin preguntar"; puerta "¿Dónde va la puerta?"; en "software" los rótulos pasan a los tres roles |
| g12 PUNTO | D | refuerzo de guion | parte 3: el cambio grande se parte en slices | caja "Cambio grande" que se parte en discos; "Slice = rebanada"; lupa "Se revisa por separado" |
| g13 CONTRASTE | D | simplificación de datos | el primer slice es solo guardar un pedido | tarjeta naranja "Slice 1: Guardar un pedido"; tarjetas tachadas: Reportes, Usuarios, Notificaciones +20 |
| g14 PRUEBA | R | simplificación de datos | máximo 200 líneas por slice | contador hasta 200 "líneas máx. por slice"; disco que se parte en dos "Sub-slices" |
| g15 PUNTO | D | sustitución de lo invisible | no se cambia medio sistema; lista exacta de cambios | pila con prohibido "Medio sistema de una vez"; documento +/− "Lista exacta de cambios" |
| g16 PASOS | V | segmentación | el ciclo; paso A: acordar y aprobar antes de programar | riel A B C D ✓ (A encendida); contrato; rompecabezas "Qué partes cambian"; botón "Aprobar" |
| g17 PASOS | D | sustitución de lo invisible | paso B: qué podría salir mal y pruebas | riel con B; "¿Qué podría salir mal?"; tres riesgos; matraz "Una prueba por riesgo + flujo principal" |
| g18 PASOS | R | sustitución de lo invisible | paso C: construir solo lo acordado | riel con C; terminal "Construir el slice"; "Nada fuera del plan" |
| g19 PASOS | I | sustitución de lo invisible | paso D: comprobar; feature flag apagado hasta aprobar | riel con D; terminal "Comandos + resultados"; «Listo, funciona» tachado; interruptor apagado → encendido |
| g20 PASOS | R | simplificación de datos | al cierre: resumen y decisión | portapapeles "Qué cambió · Qué pruebas · Qué falta"; botones "Ajustar" / "Aprobar" |
| (momento 21) | — | sin gráfico | Pablo dice la regla: la persona sola (remate del loop) | — |
| g21 PAYOFF | V | refuerzo de guion | la regla en cuatro pasos y lo que deja ver | caja tachada "Cambiar todo de una vez"; Acordar → Probar → Construir → Revisar; ojo "Ves qué decidió, qué cambió y la evidencia" |
| g22 PAYOFF | P | segmentación | el mapa de PBRAVOT | "El mapa de PBRAVOT"; tú → director técnico (IA) → programador (IA); discos "Partes pequeñas con pruebas"; "Tú decides lo importante" |
| g23 CTA | D | refuerzo de guion | pregunta para comentar | globos "Cuéntalo en los comentarios"; "¿Qué software te gustaría construir?" |
| g24 Cierre | I | segmentación | próximo video | play naranja "Próximo video": "Cómo acordar un cambio antes de programar"; fundido a negro del motor |

Cambios de la revision (revision.md): en V y R la persona va en una ventana con su fondo real (640 x 728, esquinas redondeadas, borde de luz), no recortada y achicada: asi el borde cortado de su cuadro no queda a la vista. En I y D el estudio mide 800 px y la persona queda solo en su lado (lo que entra al estudio queda detras). g03 paso a V, g09, g13 y g17 a D y g18 a R (su contenido se corre con OFFX en index.html).

Dos momentos seguidos nunca tienen la misma composición.
