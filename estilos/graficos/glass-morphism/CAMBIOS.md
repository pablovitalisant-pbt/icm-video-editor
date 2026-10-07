# CAMBIOS — Glass Morphism

Un renglon por cambio: fecha · que pidio Pablo · que se cambio · por que.

- 2026-10-05 · Pablo: "los graficos necesito que sean en estilo Glass Morphism" · se creo el estilo (G01 y G02): `DESIGN.md` de 9 secciones, `kit/` (base.css 10.211 B, dos fuentes libres, el svg de pictogramas) y cinco ejemplos que arman la linea de 27 s · no habia ningun estilo con ese look y la fuente describe el material, no lo trae.
- 2026-10-05 · sin pedido de Pablo (hallazgo del `check` de G02) · se agrego al kit la pieza `.k-mascara` y `e5` la usa; `DESIGN.md` §7 la nombra · el texto en linea dentro de la mascara medía su cuadro de fuente (132,81 px) y no su renglon (107,05 px), y eso daba `container_overflow`; el atributo para taparlo esta prohibido. El lienzo queda igual.
