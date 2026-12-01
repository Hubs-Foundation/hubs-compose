import { spawn } from "node:child_process";
import { once } from "node:events";
import { writeFile } from "node:fs/promises";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.XEPA_PLAYWRIGHT || "playwright");
const ammo = process.argv[2] ? [process.argv[2]] : [];
const output =
  process.argv[3] || "docs/resultados/jolt-carga-lobby-mGXpv4X-2026-12-01.json";
const server = spawn(
  process.execPath,
  ["services/hubs/scripts/jolt-lab/serve.mjs", ...ammo],
  {
    stdio: ["ignore", "pipe", "inherit"],
  },
);
const lab = String((await once(server.stdout, "data"))[0]).trim();
const room = "https://hubs.local:4000/mGXpv4X/xepa-piloto-de-entrada-e-passeio";
let browser;
try {
  browser = await chromium.launch({
    executablePath:
      process.env.XEPA_TEST_CHROME ||
      "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: true,
    args: [
      "--host-resolver-rules=MAP hubs.local 127.0.0.1",
      "--use-angle=d3d11",
      "--enable-unsafe-swiftshader",
    ],
  });
  const page = await browser.newPage({
    ignoreHTTPSErrors: true,
    viewport: { width: 1280, height: 720 },
  });
  const errors = [];
  page.on("pageerror", (e) => {
    errors.push(e.message);
    console.error(e.message);
  });
  await page.route(
    /https:\/\/hubs\.local:4000\/(worker\.js|jolt\/.*|ammo\/.*)$/,
    async (route) => {
      const response = await fetch(
        lab + new URL(route.request().url()).pathname,
      );
      await route.fulfill({
        status: response.status,
        contentType: response.headers.get("content-type"),
        body: Buffer.from(await response.arrayBuffer()),
      });
    },
  );
  const started = Date.now();
  console.log(
    "room",
    (
      await page.goto(room, { waitUntil: "domcontentloaded", timeout: 25000 })
    ).status(),
  );
  await page.waitForFunction(
    () => document.querySelector("a-scene")?.systems.nav?.mesh,
    null,
    { timeout: 120000 },
  );
  const navReadyMs = Date.now() - started;
  await page.waitForFunction(
    () => document.querySelector("a-scene")?.renderer?.info.render.calls > 0,
    null,
    { timeout: 20000 },
  );
  console.log("nav mesh pronta", navReadyMs);
  await page.waitForTimeout(5000);
  const metadata = await page.evaluate(() => {
    const scene = document.querySelector("a-scene"),
      gl = scene.renderer.getContext();
    const debug = gl.getExtension("WEBGL_debug_renderer_info");
    return {
      viewport: [innerWidth, innerHeight],
      buffer: [gl.drawingBufferWidth, gl.drawingBufferHeight],
      renderer: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : null,
      bundle: [...document.scripts].find((s) => /\/hub-[a-f0-9]+\.js$/i.test(s.src))?.src,
      scene: window.APP.hub?.scene?.scene_id,
      composer: Boolean(window.APP.fx.composer),
      camera: scene.camera.getWorldPosition(new THREE.Vector3()).toArray(),
      overlay: document.body.innerText.slice(0, 300),
    };
  });
  console.log(metadata);
  const results = [];
  for (let repetition = 1; repetition <= 3; repetition++) {
    for (const engine of repetition % 2
      ? ["room", "ammo", "jolt"]
      : ["jolt", "ammo", "room"]) {
      const samples = await page.evaluate(async (engine) => {
        const worker = engine === "room" ? null : new Worker("/worker.js");
        let steps = 0,
          buffer = new Float32Array(500 * 7),
          pending = false;
        let interval, watchdog, animation;
        const workerSamples = [];
        const ask = (data) =>
          new Promise((resolve, reject) => {
            worker.onmessage = ({ data: answer }) =>
              answer.error ? reject(new Error(answer.error)) : resolve(answer);
            worker.onerror = (event) => reject(new Error(event.message));
            worker.postMessage(
              data,
              ArrayBuffer.isView(data) ? [data.buffer] : [],
            );
          });
        try {
          if (worker) {
            await ask({ engine, count: 500, sleeping: false });
            for (let i = 0; i < 90; i++) {
              buffer = (await ask(buffer)).transforms;
            }
          }
          const frames = [];
          let previous;
          await new Promise((resolve, reject) => {
            const start = performance.now();
            watchdog = setTimeout(
              () => reject(new Error("Quadros indisponíveis")),
              20000,
            );
            if (worker) {
              interval = setInterval(() => {
                if (pending) return;
                pending = true;
                const sent = performance.now();
                ask(buffer)
                  .then((result) => {
                    buffer = result.transforms;
                    steps++;
                    workerSamples.push([
                      result.stepMs,
                      result.readMs,
                      performance.now() - sent,
                    ]);
                    pending = false;
                  })
                  .catch(reject);
              }, 1000 / 60);
            }
            const tick = (now) => {
              if (previous !== undefined) frames.push(now - previous);
              previous = now;
              if (now - start >= 8000) resolve();
              else animation = requestAnimationFrame(tick);
            };
            animation = requestAnimationFrame(tick);
          });
          return { frames, steps, workerSamples };
        } finally {
          clearInterval(interval);
          clearTimeout(watchdog);
          cancelAnimationFrame(animation);
          worker?.terminate();
        }
      }, engine);
      console.log(repetition, engine, samples.frames.length, samples.steps);
      results.push({ repetition, engine, ...samples });
    }
  }
  await writeFile(
    output,
    JSON.stringify({
      room,
      browser: browser.version(),
      navReadyMs,
      metadata,
      errors,
      results,
    }),
  );
} finally {
  await browser?.close();
  server.kill();
}
