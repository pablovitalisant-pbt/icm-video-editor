import json
D=json.load(open('narrativa/densidad.json',encoding='utf-8'))
Q={'gancho':'pregunta directa al espectador + giro que contradice lo esperado, en 2 oraciones (4,4 s)',
 'credenciales':'4 cifras de autoridad seguidas, cada una con su imagen (contador, captura, b-roll)',
 'promesa':'que se va a enseñar + por que es distinto de lo que dicen todos + dato prometido + loop abierto ("guess what? they are not the same")',
 'punto_1_para_que':'punto numerado ("Number one") que plantea el marco (dos modelos opuestos) con diagrama; cierra con llamado directo ("si ese eres tu, presta atencion")',
 'historia_nicho':'anecdota de un tercero que rompio la creencia del autor (caso extremo con numeros)',
 'experimento_1':'"lo puse a prueba": experimento propio, resultado sorprendente con metricas, decision personal',
 'experimento_2_vistas':'segundo experimento con datos reales en pantalla (lista de videos), revelacion ("no vendieron nada") y confesion personal',
 'experimento_2_ingresos':'ranking ("numero uno") con cifras y explicacion con datos de poblacion (mapa, torta)',
 'cta_intermedio':'"real quick": regalo gratis (lead magnet) con demostracion visual y enlace en pantalla, a mitad del video (52 %)',
 'experimento_2_cierre':'cierra el ranking y deja un loop abierto ("algo secreto que te dire despues")',
 'revelacion':'principio general que explica todo ("el algoritmo te da la senal equivocada") + concepto con nombre propio y grafico ($2 contra $98, "qualume")',
 'matiz_embudo':'responde la objecion obvia ("y el embudo?") con "si y no" + segundo concepto con nombre ("vertical value") + ejemplos',
 'desafio':'"este es mi desafio para ti": reencuadre emocional y analogia de negocio',
 'pasos':'pasos concretos en lista ("mira a tus clientes, el 20 % de arriba...") con vinetas en pantalla',
 'remate':'cierre en tres golpes paralelos ("vistas abajo, suscriptores abajo, ventas arriba")',
 'extra_medicion':'como medirlo (dato practico final)'}
dur=sum(s['duracion_s'] for s in D['secciones'])
por_funcion={}
for s in D['secciones']:
    por_funcion[s['funcion']]=round(por_funcion.get(s['funcion'],0)+s['duracion_s']/dur*100,1)
N={'referencia':'alex-hormozi-21flGkcZO3A','fecha':'2026-09-30',
'fuentes':{'secciones':'narrativa/secciones.json','densidad':'narrativa/densidad.json (narrativa.py)'},
'uso':'A-015: el estilo toma de aqui como se edita cada funcion (densidad, elementos, efectos, recursos de retencion); el orden y las proporciones son solo un ejemplo que B05 puede consultar, no seguir',
'regla':'no se copia el contenido (temas, cifras, historias): se extrae la gramatica (que funcion cumple cada tramo, en que orden, con que ritmo)',
'estructura':[dict(nombre=s['nombre'],funcion=s['funcion'],inicio_s=s['inicio_s'],fin_s=s['fin_s'],que_hace=Q[s['nombre']],s_por_cambio=s['s_por_cambio'],palabras_por_plano=s['palabras_por_plano'],efectos=s['efectos']) for s in D['secciones']],
'gramatica':{
 'orden':'HOOK -> PRUEBA -> PROMESA (con loop abierto) -> PUNTO numerado -> HISTORIA -> DEMOSTRACION x4 (con CTA intermedio al 52 %) -> REVELACION -> MATIZ -> DESAFIO -> PASOS -> PAYOFF -> EXTRA',
 'hitos':{'gancho_termina_s':4.4,'prueba_termina_s':21.1,'promesa_y_loop_terminan_s':38.8,'arranque_pct_del_video':6.2,'cta_intermedio_pct':51.7,'remate_pct':96.6},
 'peso_por_funcion_pct':por_funcion,
 'gancho':'2 oraciones: pregunta que el espectador se hace + respuesta a contramano ("no necesariamente la que mas alcance tiene"). Todo el gancho dura 4,4 s y ya trae frase clave, contador y 2 efectos.'},
'densidad':{'global':D['global'],
 'lectura':['arranque (gancho + credenciales + promesa, primeros 38,8 s = 6 % del video): un cambio de imagen cada 0,9 / 1,4 / 2,5 s y 4 a 11 palabras por plano; ahi estan 11 de los 15 efectos',
  'desarrollo: un cambio cada 4 a 16 s y 15 a 60 palabras por plano; las historias y el desafio son los tramos mas quietos (13 y 16 s por cambio)',
  'el CTA intermedio vuelve a ser denso (1,9 s por cambio): grafico 3D, b-roll, frases y rotulo del enlace',
  '62 % de los cambios caen dentro de una oracion (no esperan el punto): siguen las ideas y las palabras, no la puntuacion',
  '29 % de los cambios caen en una palabra enfatizada (por definicion el 20 % de las palabras lo son): el enfasis atrae cambios, pero no manda']},
'dispositivos_de_retencion':[
 {'t':2.8,'tipo':'contradiccion','ejemplo':'"Not necessarily gets the most reach."'},
 {'t':31.5,'tipo':'promesa de dato exclusivo','ejemplo':'"I am also going to show you our behind the scenes data"'},
 {'t':37.7,'tipo':'loop abierto','ejemplo':'"And guess what? They are not the same."'},
 {'t':38.8,'tipo':'numeracion','ejemplo':'"Number one is..."'},
 {'t':76.8,'tipo':'llamado directo','ejemplo':'"if that is you, then pay attention"'},
 {'t':79.1,'tipo':'historia','ejemplo':'"I remember when I had my biggest belief broken"'},
 {'t':118.2,'tipo':'experimento','ejemplo':'"I decided to put this to the test"'},
 {'t':181.8,'tipo':'anticipacion','ejemplo':'"I wanted to show you something really, really cool. Check this out."'},
 {'t':214.8,'tipo':'enfasis','ejemplo':'"Think about how wild that is."'},
 {'t':256.4,'tipo':'ranking','ejemplo':'"So number one, most revenue video"'},
 {'t':321.3,'tipo':'CTA intermedio','ejemplo':'"Real quick, I am gonna show you..."'},
 {'t':359.5,'tipo':'loop abierto','ejemplo':'"something secretive, which I will tell you later"'},
 {'t':432.5,'tipo':'concepto con nombre','ejemplo':'"quality + volume = qualume"'},
 {'t':466.8,'tipo':'concepto con nombre','ejemplo':'"vertical value"'},
 {'t':532.8,'tipo':'desafio','ejemplo':'"So this is my challenge to you."'},
 {'t':599.8,'tipo':'remate en tres golpes','ejemplo':'"views go down, subscribers go down, sales go up"'}],
'patron_de_retencion':'cada 30-60 s aparece un dispositivo nuevo (loop abierto, numeracion, historia, experimento, dato en pantalla, concepto con nombre); los loops abiertos se abren temprano (37,7 s) y a mitad (359,5 s)'}
json.dump(N,open('reference-narrative.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok',por_funcion)
