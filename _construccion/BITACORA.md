# BITÁCORA de construcción

Una línea por sesión, la más nueva abajo: `AAAA-MM-DD · cuenta A|B · qué quedó · siguiente acción`.

- 2026-09-30 · cuenta A · Verificado que v2 contiene todo v1; esqueleto del ICM (ACUERDOS, RELEVO, ESTADO, PROGRAMADOR, contrato S-001); fuentes movidas a `_construccion/fuentes/`; git iniciado. · Siguiente: S-001 y caso piloto.
- 2026-09-30 · cuenta A · A-011 repositorio de estilos, A-012 piloto; S-001 y S-002 verdes con claude-deep (lanzador headless probado); S00 base, A01 y A02 documentadas. · Siguiente: A03.
- 2026-09-30 · cuenta A · A-013 (Reel y largo en un ICM), A-014 (transcribir antes de analizar); WhisperX instalado; A03 documentada; S-003 y S-004 verdes (eventos.py); A04 a medio hacer (ver ESTADO). · Siguiente: clasificar eventos de A04 mirando las hojas.
- 2026-09-30 · cuenta A · A04 cerrada: 70 eventos clasificados, 5 secuencias cuadro a cuadro, reference-visual.json. · Siguiente: A05 audio.
- 2026-09-30 · cuenta A · S-005 (suaves.py, A04 sin código propio del agente); A05 cerrada: Demucs, S-006 sfx.py, S-007 voz.py, reference-audio.json. · Siguiente: A06 narrativo.
- 2026-09-30 · cuenta A · A06 cerrada: 16 secciones, S-008/S-009 narrativa.py, reference-narrative.json. Bloque de análisis de la referencia completo (A01-A06). · Siguiente: A07 estilo + marca + perfil reel.
- 2026-09-30 · cuenta A · A-015 (copy por video); A07: marca desde la web (navegador), perfil reel con zonas seguras, EDITING_STYLE.md de 20 secciones. · Siguiente: parada de Pablo (aprobar estilo) y A08.
- 2026-09-30 · cuenta A · A-016 estilo aprobado. A08 en curso: S-010 a S-014 verdes (Remotion, FraseClave, Contador, primitivas, composición), catálogo COMPONENTES.md, fuentes del estilo como archivos, borrador GRAPHICS_GUIDE. Bloque B adelantado en paralelo: B01 documentada (S-019 inventario.py), raw transcrito y segmentado (S-020 segmentos.py), modelo de caras YuNet. · Siguiente: S-015, S-022, S-016, S-017, S-018, S-023 (Remotion, en serie); S-021 ubicar.py y S-024 rostro.py; cerrar A08; B02-B04 y parada B05.
- 2026-10-01 · cuenta A · A08 cerrada (catálogo comparado con A04). Bloque B: B01-B04 documentadas; herramientas cortes/montar/master_voz/sfx_kit/mezclar/armar_plan/qa_final verdes y probadas con el raw; prueba provisoria de punta a punta en _sistema/remotion/out/prueba-piloto/. · Siguiente: S-029 Montaje, render provisorio; B05 espera a Pablo.
- 2026-10-01 · cuenta A · S-029 Montaje + S-038 cajas: el reel provisorio del piloto se renderiza de punta a punta (2 min) y pasa qa_final 75/75; vista previa mandada a Pablo. · Siguiente: respuesta de Pablo a B05 y al render; SCRIPT_LOCK; documentar B05-B13.
- 2026-10-01 · cuenta A · Pablo aprobó B05 (opción 1 + CTA visual). Pipeline real del piloto en videos/<id>: cortes, plan, corte, voz, mezcla, render y QA (75/75, narrativo 8/8). B05-B11 documentadas y ruteadas; A-017 orden real del bloque B. · Siguiente: OK de Pablo al candidato (B11) y B12 entrega.
