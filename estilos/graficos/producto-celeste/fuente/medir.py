import subprocess, io, sys
from PIL import Image
v = r"estilos\graficos\producto-celeste\fuente\jack-roberts-wSZOGKzo3qE.mp4"
def cuadro(t):
    p = subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",v,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGB")
def hx(c): return "#%02X%02X%02X" % c
pts = {
 2.3: {"fondo vivo arriba-izq":(60,200),"fondo vivo abajo-der":(1000,1700),"fondo vivo centro-abajo":(540,1500)},
 3.3: {"tarjeta clara":(150,300),"boton oscuro":(540,700),"vineta azul":(560,345),"cifra tinta":(210,430)},
 4.6: {"fondo oscuro arriba":(100,120),"logo azul":(540,330),"fondo oscuro centro":(540,800)},
 6.0: {"oscuro completo esquina":(60,100),"oscuro completo abajo":(540,1700),"resplandor":(540,1050)},
 9.3: {"claro completo arriba":(60,120),"claro completo abajo":(540,1700),"claro completo medio":(100,1400),"ventana oscura":(540,500)},
 16.9:{"claro":(60,1500),"panel oscuro":(540,620),"barra azul":(380,1180),"barra violeta":(620,1235),"barra rosa":(800,1290),"barra verde":(880,1345),"titulo en panel":(540,820)},
 18.5:{"caja pedido fondo":(300,330),"borde caja":(90,395)},
 21.8:{"marco azul":(95,420),"cifra":(540,850)},
 26.5:{"gris cta centro":(540,60),"gris cta borde":(30,1000)},
 14.2:{"subtitulo letra":(0,0)},
}
for t, d in pts.items():
    im = cuadro(t)
    for n,(x,y) in d.items():
        print(t, n, hx(im.getpixel((x,y))))
# subtitulo: buscar caja en 9.3 (completa) alrededor de y 1250
im = cuadro(9.3)
ys = [y for y in range(1150,1350) if sum(1 for x in range(200,880,4) if sum(im.getpixel((x,y)))>720)>3]
print("subtitulo completa: filas con blanco", ys[0] if ys else None, ys[-1] if ys else None)
for y in (ys[0]-6, (ys[0]+ys[-1])//2):
    print("fila", y, [hx(im.getpixel((x,y))) for x in range(300,800,60)])
im = cuadro(8.2)
ys = [y for y in range(880,1040) if sum(1 for x in range(200,880,4) if sum(im.getpixel((x,y)))>720)>3]
print("subtitulo partida: filas con blanco", ys[0] if ys else None, ys[-1] if ys else None)
