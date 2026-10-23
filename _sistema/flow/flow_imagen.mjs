// S-158 — una imagen en Google Flow con pasos fijos y clics reales del navegador
// (los menus de Flow no responden a element.click() de JavaScript; medido el 2026-10-23).
// Uso: _sistema/flow/CONTEXT.md
import puppeteer from "puppeteer-core";
import { existsSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, basename, join, resolve } from "node:path";
import { homedir } from "node:os";
import { parseArgs } from "node:util";

const { values: op } = parseArgs({
  options: {
    login: { type: "boolean" },
    referencia: { type: "string" },
    "prompt-archivo": { type: "string" },
    salida: { type: "string" },
    aspecto: { type: "string", default: "9:16" },
    perfil: { type: "string" },
    timeout: { type: "string", default: "240" },
    url: { type: "string", default: "https://labs.google/fx/tools/flow" },
  },
});
const PERFIL = op.perfil || join(process.env.LOCALAPPDATA || homedir(), "google-flow-mcp", "profile");
const CHROME = process.env.CHROME_EXECUTABLE_PATH || "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const ASPECTO = { "9:16": "vertical 9:16", "16:9": "horizontal 16:9" };

class Falla extends Error { constructor(codigo, motivo) { super(motivo); this.codigo = codigo; } }

function lanzar() {
  return puppeteer.launch({
    executablePath: CHROME,
    userDataDir: PERFIL,
    headless: false,          // ponytail: Flow con Chrome sin pantalla esta SIN MEDIR
    defaultViewport: null,
    ignoreDefaultArgs: ["--enable-automation"],
    args: ["--disable-blink-features=AutomationControlled", "--window-size=1440,900", "--window-position=0,0"],
  });
}

async function primeraPagina(browser) {
  const page = (await browser.pages())[0] ?? (await browser.newPage());
  page.setDefaultTimeout(30000);
  return page;
}

// Un boton visible con ese texto (medido en Flow: el texto va en un span y antes hay un tooltip oculto con el mismo texto)
function boton(page, texto, timeout = 30000) {
  return page.waitForFunction((t) => [...document.querySelectorAll("button,[role=button],[role=menuitem]")]
    .find((b) => b.checkVisibility() && b.innerText.includes(t)), { timeout, polling: 250 }, texto);
}

// Abre Flow con el perfil y espera a que la persona cierre la ventana (nunca matar Chrome: pierde la sesion)
async function login() {
  const browser = await lanzar();
  const page = await primeraPagina(browser);
  await page.goto(op.url, { waitUntil: "domcontentloaded" });
  console.log("Inicia sesion en Flow y cierra la ventana de Chrome cuando termines.");
  await new Promise((ok) => browser.once("disconnected", ok));
  console.log(`SESION GUARDADA en ${PERFIL}`);
}

async function imagen() {
  for (const k of ["referencia", "prompt-archivo", "salida"]) if (!op[k]) throw new Falla(1, `falta --${k}`);
  if (!ASPECTO[op.aspecto]) throw new Falla(1, `--aspecto ${op.aspecto}: va 9:16 o 16:9`);
  const salida = resolve(op.salida);
  const referencia = resolve(op.referencia);
  if (!existsSync(referencia)) throw new Falla(1, `no existe la foto ${referencia}`);
  const texto = readFileSync(op["prompt-archivo"], "utf8").split(/\r?\n/).map((l) => l.trim()).filter(Boolean).join(" ");
  // Idempotencia: la salida hecha no se vuelve a generar
  if (existsSync(salida) && existsSync(salida + ".json")) {
    try {
      if (JSON.parse(readFileSync(salida + ".json", "utf8")).ok) return console.log(`YA ESTA ${salida}`);
    } catch {}
  }
  mkdirSync(dirname(salida), { recursive: true });
  const nombre = basename(referencia);
  const mensaje = `1 imagen, x1, modelo Nano Banana Pro, ${ASPECTO[op.aspecto]}, con la imagen adjunta como referencia. ${texto}`;
  const t0 = Date.now();
  const pasos = {};
  let paso = "abrir";
  const hacer = async (nombrePaso, fn) => {
    paso = nombrePaso;
    const t = Date.now();
    const r = await fn();
    pasos[nombrePaso] = +((Date.now() - t) / 1000).toFixed(1);
    return r;
  };
  const escribirJson = (datos) => writeFileSync(salida + ".json", JSON.stringify(datos, null, 2), "utf8");

  const browser = await lanzar();
  const page = await primeraPagina(browser);
  try {
    await hacer("abrir", async () => {
      await page.goto(op.url, { waitUntil: "domcontentloaded", timeout: 60000 });
      await page.waitForFunction(() => /\/about|accounts\.google\.com/.test(location.href) ||
        [...document.querySelectorAll("button")].some((b) => b.textContent.includes("New project")));
      if (/\/about|accounts\.google\.com/.test(page.url())) throw new Falla(2, "SIN SESION: corre --login");
    });
    const proyecto = await hacer("proyecto", async () => {
      await (await boton(page, "New project")).click();
      await page.waitForFunction(() => /\/project\/[^/]+/.test(location.pathname));
      return page.url();
    });
    await hacer("aviso", async () => {
      const cerrar = await page.waitForSelector('[aria-label="Close"]', { visible: true, timeout: 5000 }).catch(() => null);
      if (cerrar) await cerrar.click();
    });
    await hacer("adjuntar", async () => {
      await page.locator('[aria-label="Add ingredients to the prompt box"]').click();
      const [selector] = await Promise.all([
        page.waitForFileChooser(),
        boton(page, "Upload media").then((b) => b.click()),
      ]);
      await selector.accept([referencia]);
      const acepto = await boton(page, "I agree", 5000).catch(() => null);
      if (acepto) await acepto.click();
      // la fila del archivo es role=option (medido: el nombre sale antes en otro boton y en el input oculto)
      const fila = await page.waitForFunction((n) => [...document.querySelectorAll("[role=option]")]
        .find((e) => e.checkVisibility() && e.innerText.includes(n)), { timeout: 120000, polling: 500 }, nombre);
      // la subida termina cuando no queda ningun porcentaje por debajo de 100
      await page.waitForFunction(() => !/(^|\D)\d{1,2}\s?%/.test(document.body.innerText), { timeout: 120000 });
      await fila.click();
      // medido: a veces el clic en la fila ya la agrega al cuadro y cierra el panel; si no, "Add to prompt"
      const miniatura = () => {
        let c = document.querySelector('[aria-label="What do you want to create?"]');
        // medido: la miniatura esta 3 niveles arriba del cuadro; sin llegar a body (ahi esta la grilla)
        for (let i = 0; i < 3 && (c = c?.parentElement) && c !== document.body; i++) if (c.querySelector("img")) return true;
        return false;
      };
      const listo = await page.waitForFunction(`(${miniatura})() || [...document.querySelectorAll("button")]
        .find((b) => b.checkVisibility() && b.innerText.includes("Add to prompt"))`, { polling: 250 });
      if (listo.asElement()) await listo.asElement().click();
      await page.waitForFunction(miniatura, { timeout: 15000 });
    });
    const antes = await hacer("escribir", async () => {
      await page.locator('[aria-label="What do you want to create?"]').click();
      await page.keyboard.type(mensaje);
      const vistas = await page.evaluate(() => [...document.images].map((i) => i.src));
      await page.keyboard.press("Enter");
      return vistas;
    });
    const src = await hacer("esperar", async () => {
      // la nueva: una imagen que no estaba antes de enviar. Se compara sin la firma (?Expires=...) ni el
      // tamano (=s<n>): medido, Flow vuelve a dibujar la referencia con otra firma
      const h = await page.waitForFunction((antes) => {
        const clave = (s) => s.split("?")[0].replace(/=s\d+(-[a-z]+)*$/, "");
        const vistas = antes.map(clave);
        return [...document.images].find((i) => i.naturalWidth > 100 && !vistas.includes(clave(i.src)))?.src;
      }, { timeout: Number(op.timeout) * 1000, polling: 1000 }, antes).catch((e) => {
        if (e.name === "TimeoutError") throw new Falla(4, `no aparecio la imagen nueva en ${op.timeout} s`);
        throw e;
      });
      return h.jsonValue();
    });
    // ponytail: la respuesta se busca por "Nano Banana" en el chat; el selector real de Flow esta SIN MEDIR
    const respuesta = await page.evaluate((cab) => {
      const t = [...document.querySelectorAll("body *")].filter((e) => [...e.childNodes].some((n) =>
        n.nodeType === 3 && /Nano Banana/i.test(n.textContent) && !n.textContent.includes(cab)));
      return t.at(-1)?.textContent.trim() ?? null;
    }, "1 imagen, x1");
    const img = await hacer("bajar", async () => {
      // en su propia pestana: va con las cookies de la sesion y sin CORS; el canvas la deja en PNG
      const tab = await browser.newPage();
      const r = await tab.goto(src.replace(/=s\d+(-[a-z]+)*$/, "=s1920"), { waitUntil: "load" });
      if (!r?.ok()) throw new Falla(3, `la imagen respondio ${r?.status()}`);
      const d = await tab.evaluate(async () => {
        const im = document.querySelector("img");
        if (!im) return null;
        await im.decode().catch(() => {});
        if (!im.naturalWidth) return null;
        const c = document.createElement("canvas");
        [c.width, c.height] = [im.naturalWidth, im.naturalHeight];
        c.getContext("2d").drawImage(im, 0, 0);
        return { ancho: c.width, alto: c.height, png: c.toDataURL("image/png").split(",")[1] };
      });
      await tab.close();
      if (!d) throw new Falla(3, "la imagen bajada no se puede leer");
      if (Math.min(d.ancho, d.alto) <= 200) throw new Falla(3, `la imagen bajada es de ${d.ancho} x ${d.alto}`);
      writeFileSync(salida, Buffer.from(d.png, "base64"));
      return d;
    });
    const segundos = +((Date.now() - t0) / 1000).toFixed(1);
    escribirJson({ ok: true, proyecto, segundos, ancho: img.ancho, alto: img.alto, respuesta_flow: respuesta, pasos });
    console.log(`OK ${salida} (${img.ancho} x ${img.alto}, ${segundos} s)`);
  } catch (e) {
    const codigo = e instanceof Falla ? e.codigo : 3;
    await page.screenshot({ path: `${salida}.${paso}.png` }).catch(() => {});
    escribirJson({ ok: false, paso, motivo: e.message, pasos });
    console.log(codigo === 2 ? e.message : `FALLA ${paso}: ${e.message}`);
    process.exitCode = codigo;
  } finally {
    await browser.close();
  }
}

try {
  await (op.login ? login() : imagen());
} catch (e) {
  console.log(e instanceof Falla ? e.message : `FALLA: ${e.message}`);
  process.exitCode = e.codigo ?? 3;
}
