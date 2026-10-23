// S-158 — flow_imagen.mjs contra una pagina falsa de Flow (tests/falso/), con el
// Chrome instalado y un perfil temporal. Nunca con la cuenta ni fotos reales.
import { test, before } from "node:test";
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { mkdtempSync, writeFileSync, readFileSync, existsSync, copyFileSync, statSync } from "node:fs";
import { join, dirname, resolve, basename } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer-core";
import { iniciar, imagenes, COOKIE } from "./falso/servidor.mjs";

const AQUI = dirname(fileURLToPath(import.meta.url));
const HERRAMIENTA = resolve(AQUI, "..", "flow_imagen.mjs");
const CHROME = process.env.CHROME_EXECUTABLE_PATH || "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const CABECERA = "1 imagen, x1, modelo Nano Banana Pro, vertical 9:16, con la imagen adjunta como referencia.";
const LINEAS = ["Línea uno: betarraga y piña sobre la tabla.", "Línea dos: la mano tiene uñas cortas."];
const PASOS = ["abrir", "proyecto", "aviso", "adjuntar", "escribir", "esperar", "bajar"];
const SECRETO = COOKIE.split("=")[1];

let raiz;      // carpeta temporal de la corrida
let prompt;    // el texto, en dos lineas y con tildes
let foto;      // foto sintetica (FFmpeg)

before(() => {
  raiz = mkdtempSync(join(tmpdir(), "icm-flow-"));
  prompt = join(raiz, "prompt.txt");
  writeFileSync(prompt, LINEAS.join("\n") + "\n", "utf8");
  foto = join(raiz, "foto.jpg");
  copyFileSync(imagenes().foto, foto);
});

// --- utilidades -----------------------------------------------------------

function corre(args, ms = 170000) {
  return new Promise((ok) => {
    const t0 = Date.now();
    const p = spawn(process.execPath, [HERRAMIENTA, ...args]);
    let out = "";
    p.stdout.on("data", (d) => (out += d));
    p.stderr.on("data", (d) => (out += d));
    const reloj = setTimeout(() => p.kill(), ms);
    p.on("close", (code) => {
      clearTimeout(reloj);
      ok({ code, out, ms: Date.now() - t0 });
    });
  });
}

function args(srv, salida, extra = [], referencia = foto) {
  const perfil = mkdtempSync(join(raiz, "perfil-"));
  return ["--referencia", referencia, "--prompt-archivo", prompt, "--salida", salida,
    "--perfil", perfil, "--url", srv.url, ...extra];
}

// ancho y alto de un PNG (cabecera IHDR); null si no es PNG
function png(ruta) {
  const b = readFileSync(ruta);
  if (b.length < 24 || b.toString("latin1", 1, 4) !== "PNG") return null;
  return { ancho: b.readUInt32BE(16), alto: b.readUInt32BE(20) };
}

function json(salida) {
  return JSON.parse(readFileSync(salida + ".json", "utf8"));
}

async function conServidor(opciones, fn) {
  const srv = await iniciar(opciones);
  try {
    return await fn(srv);
  } finally {
    await srv.cerrar();
  }
}

// --- tests ----------------------------------------------------------------

test("flujo completo: la imagen grande, el .json y el mensaje entero", { timeout: 180000 }, async () => {
  await conServidor({}, async (srv) => {
    const salida = join(raiz, "uno.png");
    const r = await corre(args(srv, salida));
    assert.equal(r.code, 0, r.out);
    assert.deepEqual(png(salida), { ancho: 768, alto: 1376 }, "baja la de =s1920, no la miniatura");
    const j = json(salida);
    assert.equal(j.ok, true);
    assert.match(j.proyecto, /\/project\/[^/]+/);
    assert.equal(typeof j.segundos, "number");
    assert.equal(j.ancho, 768);
    assert.equal(j.alto, 1376);
    assert.ok("respuesta_flow" in j);
    for (const paso of PASOS) assert.equal(typeof j.pasos[paso], "number", `pasos.${paso}`);
    // ningun dato de la cuenta en la salida
    assert.ok(!readFileSync(salida + ".json", "utf8").includes(SECRETO));
    assert.ok(!r.out.includes(SECRETO));
    // un solo mensaje, con la foto adjunta, la cabecera y el texto entero
    assert.equal(srv.mensajes.length, 1, JSON.stringify(srv.mensajes));
    const m = srv.mensajes[0];
    assert.equal(m.adjunto, true, "el cuadro tenia la miniatura al enviar");
    // las lineas del texto se juntan con un espacio (un Enter en el medio enviaria antes)
    assert.equal(m.texto, CABECERA + " " + LINEAS.join(" "));
    assert.ok(!srv.eventos.some((e) => e.tipo === "tecla_modificador"), "sin Ctrl ni Meta");
    assert.ok(srv.eventos.some((e) => e.tipo === "archivo" && e.nombre === "foto.jpg"));
  });
});

test("el menu del + no abre con element.click() y la herramienta igual lo abre", { timeout: 180000 }, async () => {
  await conServidor({}, async (srv) => {
    // la pagina falsa rechaza el clic de JavaScript
    const browser = await puppeteer.launch({
      executablePath: CHROME, headless: true, userDataDir: mkdtempSync(join(raiz, "perfil-js-")),
    });
    try {
      const page = await browser.newPage();
      await page.goto(srv.url);
      await page.click("::-p-text(New project)");
      await page.waitForFunction(() => location.pathname.includes("/project/"));
      await page.waitForSelector("[aria-label=Close]", { visible: true });
      await page.click("[aria-label=Close]");
      await page.$eval("[aria-label='Add ingredients to the prompt box']", (el) => el.click());
      await new Promise((ok) => setTimeout(ok, 500));
      assert.equal(await page.$eval("#menu", (el) => el.hidden), true, "el menu no se abre con element.click()");
      assert.ok(srv.eventos.some((e) => e.tipo === "menu_rechazado"));
    } finally {
      await browser.close();
    }
    srv.eventos.length = 0;
    const salida = join(raiz, "dos.png");
    const r = await corre(args(srv, salida));
    assert.equal(r.code, 0, r.out);
    assert.ok(srv.eventos.some((e) => e.tipo === "menu_abierto"), "la herramienta abre el menu con un clic real");
  });
});

test("sin sesion: codigo 2 y SIN SESION", { timeout: 180000 }, async () => {
  await conServidor({ modo: "sin_sesion" }, async (srv) => {
    const salida = join(raiz, "tres.png");
    const r = await corre(args(srv, salida));
    assert.equal(r.code, 2, r.out);
    assert.match(r.out, /SIN SESION: corre --login/);
    assert.ok(!existsSync(salida));
    const j = json(salida);
    assert.equal(j.ok, false);
    assert.equal(j.paso, "abrir");
    assert.equal(typeof j.motivo, "string");
  });
});

test("la imagen nueva nunca aparece: codigo 4 y captura de esperar", { timeout: 180000 }, async () => {
  await conServidor({ modo: "nunca" }, async (srv) => {
    const salida = join(raiz, "cuatro.png");
    const r = await corre(args(srv, salida, ["--timeout", "5"]));
    assert.equal(r.code, 4, r.out);
    assert.ok(r.ms < 90000, `tardo ${r.ms} ms con --timeout 5`);
    assert.ok(png(salida + ".esperar.png"), "captura del paso esperar");
    const j = json(salida);
    assert.equal(j.ok, false);
    assert.equal(j.paso, "esperar");
    assert.equal(typeof j.motivo, "string");
  });
});

test("la referencia aparece en la grilla antes que la generada: baja la generada", { timeout: 180000 }, async () => {
  await conServidor({ modo: "ref_tarde" }, async (srv) => {
    const salida = join(raiz, "cinco.png");
    const r = await corre(args(srv, salida));
    assert.equal(r.code, 0, r.out);
    assert.deepEqual(png(salida), { ancho: 768, alto: 1376 }, "la referencia grande es de 600 x 800");
  });
});

test("ruta con espacio y ñ en la foto y en la salida", { timeout: 180000 }, async () => {
  await conServidor({}, async (srv) => {
    const dir = mkdtempSync(join(raiz, "carpeta con ñandú "));
    const fotoÑ = join(dir, "foto de la mañana.jpg");
    copyFileSync(foto, fotoÑ);
    const salida = join(dir, "imagen final ñ.png");
    const r = await corre(args(srv, salida, [], fotoÑ));
    assert.equal(r.code, 0, r.out);
    assert.deepEqual(png(salida), { ancho: 768, alto: 1376 });
    assert.equal(json(salida).ok, true);
    assert.ok(srv.eventos.some((e) => e.tipo === "archivo" && e.nombre === basename(fotoÑ)));
  });
});

test("segunda corrida con la salida hecha: no abre Chrome y sale con 0", { timeout: 60000 }, async () => {
  await conServidor({}, async (srv) => {
    const salida = join(raiz, "siete.png");
    copyFileSync(imagenes().gen1920, salida);
    writeFileSync(salida + ".json", JSON.stringify({ ok: true }), "utf8");
    const antes = statSync(salida).mtimeMs;
    const r = await corre(args(srv, salida));
    assert.equal(r.code, 0, r.out);
    assert.ok(r.ms < 5000, `tardo ${r.ms} ms`);
    assert.equal(srv.peticiones.length, 0, "no fue a Flow");
    assert.equal(statSync(salida).mtimeMs, antes);
  });
});

test("--aspecto 16:9 cambia la cabecera (y sin aviso de novedades sigue)", { timeout: 180000 }, async () => {
  await conServidor({ aviso: false }, async (srv) => {
    const salida = join(raiz, "ocho.png");
    const r = await corre(args(srv, salida, ["--aspecto", "16:9"]));
    assert.equal(r.code, 0, r.out);
    assert.equal(srv.mensajes.length, 1);
    assert.ok(srv.mensajes[0].texto.startsWith(CABECERA.replace("vertical 9:16", "horizontal 16:9") + " "),
      srv.mensajes[0].texto);
  });
});

test("la imagen bajada viene rota: FALLA bajar, codigo 3, sin PNG de salida", { timeout: 180000 }, async () => {
  await conServidor({ formato: "corrupto" }, async (srv) => {
    const salida = join(raiz, "rota.png");
    const r = await corre(args(srv, salida));
    assert.equal(r.code, 3, r.out);
    assert.match(r.out, /FALLA bajar: /);
    assert.ok(!existsSync(salida), "no deja un PNG roto donde va la salida");
    assert.ok(png(salida + ".bajar.png"), "captura del paso bajar");
    const j = json(salida);
    assert.equal(j.ok, false);
    assert.equal(j.paso, "bajar");
  });
});

test("Flow da JPEG: la salida es un PNG de 768 x 1376", { timeout: 180000 }, async () => {
  await conServidor({ formato: "jpeg" }, async (srv) => {
    const salida = join(raiz, "jpeg.png");
    const r = await corre(args(srv, salida));
    assert.equal(r.code, 0, r.out);
    assert.deepEqual(png(salida), { ancho: 768, alto: 1376 });
  });
});

test("el clic en la fila ya agrega la foto (sin Add to prompt): sigue", { timeout: 180000 }, async () => {
  await conServidor({ filaAgrega: true }, async (srv) => {
    const salida = join(raiz, "fila.png");
    const r = await corre(args(srv, salida));
    assert.equal(r.code, 0, r.out);
    assert.equal(srv.mensajes[0].adjunto, true);
  });
});
