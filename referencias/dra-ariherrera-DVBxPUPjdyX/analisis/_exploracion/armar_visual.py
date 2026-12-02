import json,csv
R={'referencia':'dra-ariherrera-DVBxPUPjdyX','fecha':'2026-11-06','formato_origen':'reel 9:16, 720x1280, 30 fps, 60,57 s',
'fuentes':{'eventos':'eventos/eventos.json','hojas_eventos':['eventos/hojas/eventos_01.png','eventos/hojas/suaves_01.png'],
 'secuencias':['secuencias/frase_clave_inicio.png','secuencias/bn_y_acercamiento.png','secuencias/tarjeta_rosa.png','secuencias/frase_clave_terminé.png','secuencias/cierre.png']},
'metricas':{
 'eventos_umbral_4':{'total':7,'cortes':5,'animaciones':2,'por_minuto':6.93,'mediana_entre_eventos_s':2.87},
 'gancho':'los primeros 25 s tienen 6 de los 7 eventos (uno cada ~4 s); el resto, 1 en 35,6 s. Con los jump cuts bajo el umbral: los cambios de toma se reparten parejo, uno cada ~5-6 s',
 'tramos_quietos':{'n':0,'s':0,'que':'no hay: la persona habla todo el tiempo y la frase cambia palabra a palabra'},
 'cambios_bajo_umbral':'5 jump cuts en el mismo encuadre (11,5 / 32,8 / 44,73 / 49,13 s y uno a 1,25 s visto en la secuencia del inicio), 4 salidas de frase clave y un fundido final; ninguno supera el umbral 4 porque el encuadre es igual',
 'sincronia_palabra':{'mediana_ms':13,'mediana_abs_ms':122,'dentro_200ms':'5/7','dentro_300ms':'7/7','cambio_antes_de_la_palabra':'5/7',
   'regla':'el cambio de toma cae en el inicio de la palabra que abre la respuesta o la pregunta (0-150 ms antes)'}},
'estados':{'P_ANCHO':'plano general fijo de la persona sentada, centrada, fondo de clinica desenfocado y oscuro, luz calida lateral','P_CERRADO':'primer plano cerrado de la misma persona (otra toma o recorte ~170 %), luz calida','P_BN':'otra toma en blanco y negro, persona riendo o mirando de lado (inserto emocional)',
 'FRASE':'subtitulo palabra a palabra al centro','FRASE_CLAVE':'frase que se arma en 2-3 lineas mezclando letra sans negrita, sans fina y manuscrita, con una palabra en rosa','NOMBRE':'nombre de la persona en manuscrita rosa claro sobre la pregunta','TARJETA':'tarjeta de pregunta a pantalla completa: degradado rosa-magenta a lila con una onda clara'},
'camara':{'tomas':'una camara fija frontal; el montaje alterna tomas de la misma camara (jump cuts) y un primer plano y un inserto B/N en el momento emotivo',
 'jump_cuts':'cada ~5-10 s entre frases, sin transicion, mismo encuadre','zoom_enfasis':'no hay zoom animado; el enfasis es un corte a primer plano cerrado (9,4-10,2 s, ~0,8 s) en la reaccion emotiva',
 'inserto_bn':'0,7 s en blanco y negro justo en la respuesta emocional (\'No, me paniquee\'), seguido del primer plano'}}
R['elementos']={
 'subtitulo_palabra':{'donde':'centro de la pantalla (~55-60 % del alto, sobre el pecho)','forma':'sans geometrica negrita blanca, chica (~4 % del alto), con sombra suave; una a tres palabras','cuando':'todo el video, siguiendo la voz','entrada':'cada palabra aparece con desenfoque en 2-3 cuadros al inicio de la palabra dicha','salida':'se reemplaza de golpe por la siguiente'},
 'frase_clave':{'donde':'el mismo lugar del subtitulo, crece hacia abajo en 2-4 lineas centradas','forma':'mezcla tipografica por palabra: sans extra negrita (blanca o rosa #ED49D9), sans fina blanca y manuscrita (blanca o lila claro); la palabra de la emocion va en rosa o en manuscrita; a veces un ? rosa grande',
   'cuando':'en las ideas clave del testimonio: presentacion, pregunta del entrevistador, beneficio (\'termine muy rapido\', \'no tuve mucho dolor\', \'no me puedo dejar de ver en el espejo\')','entrada':'palabra por palabra con desenfoque, cada una en su lugar final','salida':'corte seco cuando termina la idea; vuelve el subtitulo palabra a palabra','ejemplos':['0-1,25 s Hola / Como estan? / Soy Rachel','5,9-8,7 s Rachel / Que paso? Cuando yo le dije que se tenia que poner ortodoncia?','35,6-37 s termine muy rapido','37-39 s no tuve mucho dolor','42,5-44 s Y como se siente ahora con el resultado?','51-52,8 s No me puedo dejar de ver en el espejo']},
 'pregunta_entrevistador':{'forma':'las preguntas del entrevistador se muestran como frase clave (con el nombre en manuscrita encima) o como tarjeta a pantalla completa','ejemplo':'5,9 s y 20,8 s'},
 'tarjeta_pantalla_completa':{'fondo':'degradado rosa-magenta (#E74EE8 arriba) a lila (#9059D7 abajo), textura suave, onda de rosa claro que entra deslizandose de abajo','texto':'pregunta centrada: sans negrita blanca + sans fina + manuscrita blanca grande con sombra','duracion':'~1,1 s (20,77-21,9 s), una sola vez, separa la parte \'antes\' de la parte \'proceso\''},
 'inserto_bn':{'forma':'otra toma a pantalla completa en blanco y negro','duracion':'~0,7 s','ejemplo':'8,73-9,4 s'}}
R['animaciones']={
 'palabra_por_palabra':'fundido + desenfoque de 2-3 cuadros (~0,07-0,1 s), cada palabra en su lugar final; la manuscrita entra igual pero algo mas lento (~0,15 s)',
 'tarjeta_entra':'arranca casi blanca y se satura a rosa-magenta en ~0,5 s (efecto destello claro); el texto se escribe palabra a palabra; la onda clara entra deslizandose desde la izquierda-abajo en ~0,3 s con freno',
 'salida_frase':'corte seco, sin animacion','entre_planos':'corte seco; el unico cambio con efecto es la entrada a la tarjeta','fin':'fundido a negro corto en el ultimo ~0,3 s'}
R['colores_observados']={'nota':'medidos en cuadros del video 720x1280: aproximados; en el estilo los pone la marca, aca importa el rol.',
 'acento_principal':'#ED49D9 rosa-magenta (palabra clave en sans negrita, signo ?)','acento_secundario':'lila claro ~#E9A6EE (manuscrita del nombre y de palabras clave)','texto':'blanco con sombra suave','fondo_tarjeta':'degradado #E74EE8 -> #9059D7, version clara #F3C3ED al entrar','imagen_persona':'fondo oscuro gris-azulado (#3E3A43) con luz calida en la piel; contraste alto, vineta marcada'}
R['composicion_9_16']={'persona':'centrada, plano general sentada, cabeza en el tercio superior','texto':'centro de la pantalla, sobre el torso, nunca sobre la cara','tarjeta':'texto centrado con margenes amplios'}
R['no_observado']=['graficos de datos, iconos o contadores','b-roll de la clinica','zoom animado','barridos o deslizamientos entre tomas','emojis','logo o marca en pantalla']
ev={e['n']:e for e in json.load(open('../eventos/eventos.json',encoding='utf-8'))['eventos']}
R['eventos']=[]
for r in csv.DictReader(open('eventos_clasificados.tsv',encoding='utf-8'),delimiter='\t'):
    n=int(r['n']); R['eventos'].append({'n':n,'t':float(r['t']),'de':r['de'],'a':r['a'],'que':r['que'],'transicion':r['transicion'],'palabra':ev[n].get('palabra_despues'),'delta_palabra_ms':ev[n].get('delta_palabra_ms')})
R['suaves']=[{'n':int(r['n']),'t':float(r['t']),'tipo':r['tipo'],'clase':r['clase'],'que':r['que']} for r in csv.DictReader(open('suaves_clasificados.tsv',encoding='utf-8'),delimiter='\t')]
json.dump(R,open('../reference-visual.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok',len(R['eventos']),len(R['suaves']))