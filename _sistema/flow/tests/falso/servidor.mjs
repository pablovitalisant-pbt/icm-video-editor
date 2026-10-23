// S-158 — servidor falso de Flow para los tests: imita lo medido el 2026-10-23
// (aria-labels, textos, el menu del "+" que solo abre con clic real, la subida,
// la grilla con la referencia y la imagen nueva). Imagenes sinteticas con FFmpeg.
import http from "node:http";
import { readFileSync, existsSync, mkdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { join, dirname } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";

const AQUI = dirname(fileURLToPath(import.meta.url));
export const COOKIE = "SID=secreto-falso-123";

// opciones.modo: "normal" | "sin_sesion" | "nunca" | "ref_tarde"
// opciones.aviso: si aparece el aviso de novedades (por defecto true)
// opciones.filaAgrega: el clic en la fila ya agrega la foto al cuadro y cierra el panel (medido el 2026-10-23)
// opciones.formato: "png" | "jpeg" | "corrupto" (la imagen grande que sirve)
export function imagenes() {
  const dir = join(tmpdir(), "icm-flow-falso-imagenes");
  mkdirSync(dir, { recursive: true });
  const hacer = (nombre, color, w, h) => {
    const p = join(dir, nombre);
    if (!existsSync(p)) {
      execFileSync("ffmpeg", ["-y", "-v", "error", "-f", "lavfi", "-i", `color=c=${color}:s=${w}x${h}`,
        "-frames:v", "1", p]);
    }
    return p;
  };
  return {
    gen1920: hacer("gen1920.png", "red", 768, 1376),
    gen1920jpg: hacer("gen1920.jpg", "red", 768, 1376),
    gen512: hacer("gen512.png", "red", 286, 512),
    ref1920: hacer("ref1920.png", "blue", 600, 800),
    ref512: hacer("ref512.png", "blue", 384, 512),
    foto: hacer("foto.jpg", "green", 600, 800),
  };
}

export function iniciar(opciones = {}) {
  const op = { modo: "normal", aviso: true, formato: "png", ...opciones };
  const img = imagenes();
  const estado = { peticiones: [], eventos: [], mensajes: [] };
  const pagina = readFileSync(join(AQUI, "proyecto.html"), "utf8")
    .replace("__CONFIG__", JSON.stringify({ modo: op.modo, aviso: op.aviso, filaAgrega: !!op.filaAgrega }));
  const inicio = readFileSync(join(AQUI, "inicio.html"), "utf8");

  const servidor = http.createServer((req, res) => {
    const url = new URL(req.url, "http://x");
    estado.peticiones.push(url.pathname);
    const cuerpo = () => new Promise((ok) => {
      let b = "";
      req.on("data", (c) => (b += c));
      req.on("end", () => ok(b ? JSON.parse(b) : null));
    });
    if (url.pathname === "/fx/tools/flow") {
      if (op.modo === "sin_sesion") {
        res.writeHead(302, { Location: "/fx/tools/flow/about" });
        return res.end();
      }
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8", "Set-Cookie": `${COOKIE}; Path=/` });
      return res.end(inicio);
    }
    if (url.pathname === "/fx/tools/flow/about") {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      return res.end("<html><body><h1>Flow</h1><a>Sign in</a></body></html>");
    }
    if (url.pathname.startsWith("/fx/tools/flow/project/")) {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      return res.end(pagina);
    }
    if (url.pathname === "/evento" || url.pathname === "/mensaje") {
      return cuerpo().then((b) => {
        (url.pathname === "/evento" ? estado.eventos : estado.mensajes).push(b);
        res.writeHead(204);
        res.end();
      });
    }
    if (url.pathname.startsWith("/media/") || url.pathname.startsWith("/image/")) {
      // las imagenes de Flow solo salen con la sesion (cookie)
      if (!(req.headers.cookie || "").includes(COOKIE)) {
        res.writeHead(403);
        return res.end("sin sesion");
      }
      if (/^\/image\/ref-[a-z0-9]+$/.test(url.pathname)) {
        res.writeHead(200, { "Content-Type": "image/png" });
        return res.end(readFileSync(img.ref1920));
      }
      const m = url.pathname.match(/^\/media\/(gen|ref)-[a-z0-9]+=s(\d+)(-rw)?$/);
      if (!m) {
        res.writeHead(404);
        return res.end();
      }
      const grande = m[2] === "1920";
      if (m[1] === "ref") {
        res.writeHead(200, { "Content-Type": "image/png" });
        return res.end(readFileSync(grande ? img.ref1920 : img.ref512));
      }
      if (!grande) {
        res.writeHead(200, { "Content-Type": "image/png" });
        return res.end(readFileSync(img.gen512));
      }
      if (op.formato === "corrupto") {
        res.writeHead(200, { "Content-Type": "image/png" });
        return res.end(Buffer.from("\x89PNG\r\n\x1a\nesto no es una imagen"));
      }
      if (op.formato === "jpeg") {
        res.writeHead(200, { "Content-Type": "image/jpeg" });
        return res.end(readFileSync(img.gen1920jpg));
      }
      res.writeHead(200, { "Content-Type": "image/png" });
      return res.end(readFileSync(img.gen1920));
    }
    res.writeHead(404);
    res.end();
  });

  return new Promise((ok) => {
    servidor.listen(0, "127.0.0.1", () => {
      const puerto = servidor.address().port;
      ok({
        ...estado,
        estado,
        url: `http://127.0.0.1:${puerto}/fx/tools/flow`,
        foto: img.foto,
        cerrar: () => new Promise((fin) => { servidor.closeAllConnections(); servidor.close(fin); }),
      });
    });
  });
}
