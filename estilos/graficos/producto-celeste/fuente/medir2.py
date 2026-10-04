import subprocess, io, colorsys
from collections import Counter
from PIL import Image
v = r"estilos\graficos\producto-celeste\fuente\jack-roberts-wSZOGKzo3qE.mp4"
def cuadro(t):
    p = subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",v,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGB")
def top(t, box, sat_min=0.0, n=6, q=16):
    im = cuadro(t).crop(box).resize((200, 200))
    c = Counter()
    for r,g,b in im.getdata():
        h,s,val = colorsys.rgb_to_hsv(r/255,g/255,b/255)
        if s >= sat_min and val > 0.25:
            c[(r//q*q+q//2, g//q*q+q//2, b//q*q+q//2)] += 1
    tot = sum(c.values()) or 1
    return ["#%02X%02X%02X %d%%" % (k[0],k[1],k[2], 100*v_/tot) for k,v_ in c.most_common(n)]
arriba = (0,0,1080,940)
print("3.3 tarjeta precio (todo)", top(3.3, arriba))
print("3.3 saturados", top(3.3, arriba, 0.6))
print("16.9 diagrama (todo)", top(16.9, (0,0,1080,1150)))
print("16.9 saturados", top(16.9, (0,400,1080,1150), 0.6, 8))
print("21.8 foto contador saturados", top(21.8, arriba, 0.6))
print("13.4 barra progreso saturados", top(13.4, arriba, 0.6))
print("10.6 interruptores saturados", top(10.6, arriba, 0.6))
print("4.6 logo saturados", top(4.6, arriba, 0.5))
print("9.3 completa clara", top(9.3, (0,1400,1080,1920)))
print("6.0 oscura", top(6.0, (0,0,1080,400), 0.0, 4))
print("26.5 cta", top(26.5, (0,0,1080,1920), 0.0, 4))
