R={
'referencia':'alex-hormozi-21flGkcZO3A','fecha':'2026-09-30','formato_origen':'largo 16:9, 1920x1080, 29,97 fps, 620,9 s',
'fuentes':{'eventos':'eventos/eventos.json','hojas_eventos':['eventos/hojas/eventos_01.png','eventos/hojas/eventos_02.png','eventos/hojas/eventos_03.png'],
 'secuencias':['secuencias/s1_caption_y_contador.png','secuencias/s2_grafico_pantalla_completa.png','secuencias/s3_panel_lateral.png','secuencias/s4_transicion_a_grafico.png','secuencias/s5_diagrama_se_arma.png']},
'metricas':{
 'eventos_umbral_4':{'total':70,'cortes':58,'animaciones':12,'por_minuto':6.76,'mediana_entre_eventos_s':5.74},
 'gancho':'los primeros 25 s tienen 11 eventos (uno cada ~2,3 s); el resto, 59 en 596 s (uno cada ~10 s): el arranque es ~4 veces mas denso',
 'tramos_quietos':{'n':32,'s':44.8,'que':'graficos que terminan de armarse y quedan fijos'},
 'cambios_bajo_umbral':'jump cuts de la camara A, cambios de frase y brillos sobre paneles dan puntajes de 1,5 a 4 y no entran como eventos; confirmados mirando: 70,24 / 197,36 / 368,57 / 515,28 / 593,16 s (jump cuts), 164,8 y 211,71 s (frases), 498,97 s (brillo). Paneles y graficos que se arman de a poco tampoco (ej. 181,8-183,1 s).',
 'sincronia_palabra':{'mediana_ms':90,'mediana_abs_ms':113,'dentro_200ms':'61/70','dentro_300ms':'67/70','cambio_antes_de_la_palabra':'51/70',
   'regla':'el cambio visual cae ~0,1 s antes del inicio de la palabra que abre la frase o idea nueva (And, So, The, But, If)'}},
'estados':{'TH_A':'camara A frontal, plano medio, sentado a la mesa, fondo azul oscuro con cortinas y luces','TH_A_CERRADO':'camara A mas cerrada (jump cut ~110-120 %)',
 'TH_B':'camara B lateral, mas abierta, fondo oscuro con luces de estudio','TH_A_IZQ':'camara A reencuadrada: persona a la izquierda y la derecha oscurecida para un panel',
 'TH_A_DER':'camara A reencuadrada: persona a la derecha y la izquierda oscurecida para lista o grafico','TH_RECORTE':'persona recortada (fondo quitado) delante de un muro de capturas',
 'GRAFICO':'grafico a pantalla completa sobre azul marino','GRAFICO_BLANCO':'grafico a pantalla completa sobre blanco (documento en 3D)','CAPTURA':'captura de pantalla a pantalla completa (web, canal)',
 'BROLL':'otra filmacion o foto a pantalla completa','FRASE':'frase clave sobreimpresa','NUM':'contador grande','PANEL':'panel lateral de capturas','LISTA':'lista o texto al costado de la persona','TITULO':'tarjeta de titulo','NEGRO':'negro final'},
'camara':{'A_vs_B':'la camara B aparece 6 veces, tramos de ~10-15 s; se entra y se sale de ella al inicio de una frase',
 'jump_cuts':'entre A y A_CERRADO, sin transicion, cada tanto (7 confirmados); nunca dos seguidos',
 'zoom_enfasis':'acercamiento animado de ~0,6-0,9 s hasta ~125 % cuando muestra un objeto (231,3-232,2 s)',
 'reencuadre':'para poner un panel, lista o grafico al lado, la persona se corre a un tercio y el otro lado se oscurece casi a negro'}}
R['elementos']={
 'frase_clave':{'donde':'abajo al centro (~75-85 % del alto)','forma':'dos niveles: linea chica blanca en tipo oracion (peso medio) + linea grande amarilla en MAYUSCULAS (extra negrita); a veces solo la amarilla',
   'cuando':'solo en ideas clave (gancho, cifras, conclusiones), no durante todo el video','entrada':'palabra por palabra al inicio de cada palabra dicha','salida':'se apaga en 1-2 cuadros con desenfoque cuando empieza la frase siguiente'},
 'contador':{'forma':'numero enorme blanco con sombra suave, junto a la frase amarilla que lo nombra','animacion':'entra con desenfoque y cuenta hacia arriba rapido hasta la cifra dicha (1,7-2,7 s: de ~0,8 a 6,2 millones)','ejemplos':['1,67-2,74 s','~8 s 3.000.000.000 IMPRESSIONS','16,5-19 s 106.000.000','410,8-411,9 s $2 / $0 -> $98']},
 'grafico_pantalla_completa':{'fondo':'azul marino liso','contenido':'diagramas con iconos de linea blancos, mapas de puntos, tortas, barras, tuits, iconos en cuadrados morados, camino que se bifurca con carteles',
   'texto':'titulos amarillos en MAYUSCULAS extra negrita; secundarios blancos; palabras clave en amarillo dentro de parrafos','negacion':'X roja sobre lo descartado; flecha roja abajo / verde arriba',
   'bloques':'~15 bloques en 621 s (uno cada ~40 s), de 2 a 35 s; tipico 5-8 s','se_arma':'nunca aparece completo: sus partes entran en orden con la narracion'},
 'panel_lateral':{'forma':'columna de filas tipo YouTube (miniatura + titulo + datos) a la derecha, ~30 % del ancho','entrada':'filas escalonadas de arriba a abajo (~0,1-0,15 s entre filas; cada una aparece en ~0,2-0,3 s)','duracion':'tramos largos (30-50 s) mientras habla del tema'},
 'lista_al_costado':{'forma':'vinetas blancas o frase amarilla al lado de la persona reencuadrada','entrada':'renglon por renglon con la narracion'},
 'tarjeta_titulo':{'forma':'foto + titulo blanco extra negrita + subtitulo chico, arriba a la izquierda','ejemplo':'397,8 s THE 51-1 RULE'},
 'recorte_fondo':{'forma':'persona recortada delante de un muro de capturas','ejemplo':'33-38,6 s'},
 'captura_pantalla':{'forma':'captura de web o canal a pantalla completa, con contador o frase encima','movimiento':'deriva lenta (zoom o paneo)'},
 'broll':{'forma':'otras filmaciones o fotos del autor (escenario, estudio), a veces con contador y etiqueta'},
 'aviso_legal':{'forma':'texto blanco muy chico abajo al centro','ejemplo':'~79 s'}}
R['animaciones']={
 'inicio_video':'de desenfocado a nitido en ~0,1 s',
 'palabra_por_palabra':'cada palabra aparece en su lugar final (la linea ya esta compuesta y centrada) con fundido + desenfoque de 2-3 cuadros, al inicio de la palabra dicha; si la linea crece, se re-centra suave',
 'pop_con_rebote':'escala 0 -> ~110 % -> 100 % en ~0,25 s (circulos, iconos); la foto de adentro sube desde abajo con mascara (161,27-161,53 s)',
 'escalonado':'filas o items de a uno, ~0,1-0,15 s entre si',
 'maquina_de_escribir':'letra por letra, ~25 caracteres por segundo (rotulos de diagramas, carteles)',
 'asentamiento':'al entrar, el grafico esta a ~105 % y baja a 100 % en ~0,4 s con freno; despues queda quieto',
 'transicion_luz':'destello de luz / quemado de pelicula de ~0,3 s (rojo, azul, naranja, blanco) para entrar a un bloque grande; poco frecuente (38,57-38,9 s)',
 'brillo':'barrido de brillo sobre un elemento del panel para senalarlo (498,97 s)',
 'movimiento_3d':'documento en perspectiva que la camara recorre y en el que se acerca a un detalle (321-348 s)',
 'fin':'fundido a negro con resplandor azul',
 'entre_planos':'corte seco (no hay barridos ni deslizamientos entre planos en lo observado)'}
R['colores_observados']={'nota':'medidos en cuadros JPG de 240 px: aproximados. En el estilo se reemplazan por la marca (A-011); aca importa el ROL de cada color.',
 'fondo_graficos':'#131627 azul marino','acento_principal':'#F8FF30 amarillo limon (frases clave, titulos)','acento_secundario':'#6604EF morado (circulos, iconos, mapas)','texto':'blanco','negativo':'rojo ~#C40F22 (pocos pixeles)','positivo':'verde ~#1EE318'}
R['composicion_16_9']={'persona':'centrada en A; en reencuadres ocupa ~40 % a un lado','frase_clave':'abajo al centro','panel':'derecha ~30 %','graficos':'centrados, margenes amplios, mucho espacio vacio'}
R['no_observado']=['barridos o deslizamientos entre planos','subtitulos continuos durante todo el video','emojis','pantalla dividida entre dos personas']
import json,csv
ev={e['n']:e for e in json.load(open('../eventos/eventos.json',encoding='utf-8'))['eventos']}
R['eventos']=[]
for r in csv.reader(open('eventos_clasificados.tsv',encoding='utf-8'),delimiter='\t'):
    n=int(r[0]); R['eventos'].append({'n':n,'t':float(r[1]),'de':r[2],'a':r[3],'que':r[4],'palabra':ev[n].get('palabra_despues'),'delta_palabra_ms':ev[n].get('delta_palabra_ms')})
json.dump(R,open('../reference-visual.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok',len(R['eventos']))
