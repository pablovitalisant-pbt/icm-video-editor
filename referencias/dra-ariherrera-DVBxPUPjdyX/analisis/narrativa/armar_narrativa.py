import json
D=json.load(open('narrativa/densidad.json',encoding='utf-8'))
Q={'presentacion':'saludo directo a camara + nombre propio + promesa de contar su experiencia con el profesional (nombrado); el nombre y el profesional van como frase clave',
 'pregunta_antes':'pregunta del entrevistador (fuera de camara) en pantalla, encabezada por el nombre de la persona: abre el \"antes\"',
 'miedo':'la emocion del antes (miedo, rechazo, llanto) contada en primera persona; inserto B/N + primer plano en la reaccion, entra el ritmo de la musica',
 'pregunta_proceso':'pregunta del entrevistador como tarjeta a pantalla completa: separa el antes del proceso',
 'proceso':'relato del proceso: eleccion propia, como le fue, beneficios concretos dichos por ella (rapido, poco dolor) como frases clave',
 'pregunta_resultado':'pregunta del entrevistador por el resultado, frase clave con signo ? grande',
 'resultado':'una palabra de emocion (\"feliz\"), matiz honesto (al principio costo) y remate emocional (se mira al espejo, se ve mejor)'}
est=[dict(funcion=s['funcion'],nombre=s['nombre'],inicio_s=s['inicio_s'],fin_s=s['fin_s'],que_hace=Q[s['nombre']],s_por_cambio=s['s_por_cambio'],palabras_por_plano=s['palabras_por_plano'],efectos=s['efectos']) for s in D['secciones']]
N={'regla':'A-015: el estilo toma de aca como se edita cada funcion cuando aparece; el orden y las proporciones no pasan al estilo',
'estructura':est,
'gramatica':{'orden':'HOOK > (pregunta) > PROBLEMA > (pregunta) > HISTORIA > (pregunta) > PAYOFF: testimonio guiado por preguntas de un entrevistador fuera de camara',
 'hitos':{'nombre_y_profesional':'0-5 s (0-8 %)','emocion_del_antes':'8,9 s (15 %)','proceso':'21,9 s (36 %)','resultado':'44,4 s (73 %)','remate':'56,4 s (93 %)'},
 'peso':{'HOOK':'10 %','CONTEXTO (preguntas)':'10 %','PROBLEMA':'20 %','HISTORIA':'34 %','PAYOFF':'27 %'},
 'gancho':'6 s: saludo + nombre + \"les voy a contar mi experiencia con la Dra.\"; no hay contradiccion ni dato: el gancho es la persona real y la promesa de su historia'},
'densidad':dict(D['global'],lectura='un cambio de toma cada ~3,6 s (contando jump cuts y frases clave), parejo en todo el video; las preguntas son mas densas (0,6-1,4 s); casi sin efectos de sonido (1 en 60 s); 31 % de los cambios entre oraciones'),
'dispositivos_de_retencion':[
 {'t':0.9,'tipo':'concepto con nombre propio','frase':'Soy Rachel'},
 {'t':2.0,'tipo':'promesa de historia','frase':'hoy les voy a contar mi experiencia'},
 {'t':6.0,'tipo':'pregunta del entrevistador (loop abierto)','frase':'Rachel, que paso cuando yo le dije que se tenia que poner ortodoncia?'},
 {'t':8.9,'tipo':'emocion / vulnerabilidad','frase':'No, me paniquee... yo lloraba'},
 {'t':20.8,'tipo':'pregunta del entrevistador (loop abierto)','frase':'Como fue el proceso?'},
 {'t':35.6,'tipo':'enfasis de beneficio','frase':'termine muy rapido, no tuve mucho dolor'},
 {'t':42.4,'tipo':'pregunta del entrevistador (loop abierto)','frase':'Y como se siente ahora con el resultado?'},
 {'t':44.4,'tipo':'respuesta de una palabra','frase':'Feliz.'},
 {'t':51.0,'tipo':'remate emocional','frase':'no me puedo dejar de ver en el espejo'}],
'patron_de_retencion':'cada ~15-20 s una pregunta del entrevistador abre un loop que la persona cierra con emocion; los beneficios se dicen en su voz y se subrayan con frase clave'}
json.dump(N,open('reference-narrative.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print('ok')