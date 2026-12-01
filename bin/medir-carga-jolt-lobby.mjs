import { spawn } from "node:child_process";
import { once } from "node:events";
import { writeFile } from "node:fs/promises";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.XEPA_PLAYWRIGHT || "playwright");
const ammo = process.argv[2] ? [process.argv[2]] : [];
const routeMode = process.env.XEPA_JOLT_ROUTES === "1";
const output =
  process.argv[3] || (routeMode
    ? "docs/resultados/jolt-carga-tres-locais-2026-12-01.json"
    : "docs/resultados/jolt-carga-lobby-mGXpv4X-2026-12-01.json");
const server = spawn(
  process.execPath,
  ["services/hubs/scripts/jolt-lab/serve.mjs", ...ammo],
  {
    stdio: ["ignore", "pipe", "inherit"],
  },
);
const lab = String((await once(server.stdout, "data"))[0]).trim();
const routes =
  routeMode
    ? [
        {
          name: "OmniCloud",
          position: [344, 0.57, 165],
          keys: ["Shift+w", "s"],
        },
        {
          name: "Xepa Gallery",
          position: [0, 0.57, 64],
          keys: ["w", "a", "s", "d"],
        },
        {
          name: "Pista de skate",
          position: [-116, 0.57, 28],
          keys: ["w", "e+Space", "a", "d"],
        },
      ]
    : [{ name: "Lobby" }];
const room = routes[0].position
  ? "https://hubs.local:4000/SqDQEUc/xepa-laboratorio-jolt-fps"
  : "https://hubs.local:4000/mGXpv4X/xepa-piloto-de-entrada-e-passeio";

async function enterRoom(page) {
  await page.getByText("Entrar", { exact: true }).first().click();
  await page
    .getByRole("heading", { name: "Configurações do Microfone" })
    .waitFor();
  await page
    .getByRole("button", { name: /^(Continuar|Entrar)$/ })
    .last()
    .click();
  const avatar = page.getByRole("heading", { name: "Configuração de Avatar" });
  if (
    await avatar.waitFor({ timeout: 8000 }).then(
      () => true,
      () => false,
    )
  ) {
    await page.getByRole("button", { name: "Aceitar", exact: true }).click();
  }
  await page.waitForFunction(() =>
    document.querySelector("a-scene")?.is("entered"),
  );
}

async function positionAvatar(page, route) {
  const dismount = page.getByRole("button", { name: "Descer do skate" });
  if (await dismount.isVisible()) await dismount.click();
  await page.evaluate((coords) => {
    const controller =
      document.querySelector("a-scene").systems["hubs-systems"]
        .characterController;
    controller.enqueueWaypointTravelTo(
      new THREE.Matrix4().setPosition(...coords),
      true,
      {
        snapToNavMesh: true,
        willMaintainInitialOrientation: false,
        willDisableTeleporting: false,
        willDisableMotion: false,
      },
    );
  }, route.position);
  await page.waitForFunction(
    ([x, , z]) => {
      const controller =
        document.querySelector("a-scene").systems["hubs-systems"]
          .characterController;
      const p = controller.avatarPOV.object3D.getWorldPosition(
        new THREE.Vector3(),
      );
      return Math.hypot(p.x - x, p.z - z) < 3;
    },
    route.position,
    { timeout: 10000 },
  );
  if (route.name === "Pista de skate") {
    const mount = page.getByText("Montar no skate", { exact: true });
    if (
      await mount.waitFor({ timeout: 3000 }).then(
        () => true,
        () => false,
      )
    ) {
      await mount.click();
      return true;
    }
  }
  return false;
}

async function moveAvatar(page, keys) {
  for (const chord of keys) {
    const parts = chord.split("+");
    for (const key of parts) await page.keyboard.down(key);
    try {
      await page.waitForTimeout(2400 / keys.length);
    } finally {
      for (const key of parts.reverse()) await page.keyboard.up(key);
    }
  }
}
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
      "--use-fake-device-for-media-stream",
      "--use-fake-ui-for-media-stream",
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
      bundle: [...document.scripts].find((s) =>
        /\/hub-[a-f0-9]+\.js$/i.test(s.src),
      )?.src,
      scene: window.APP.hub?.scene?.scene_id,
      composer: Boolean(window.APP.fx.composer),
      camera: scene.camera.getWorldPosition(new THREE.Vector3()).toArray(),
      overlay: document.body.innerText.slice(0, 300),
    };
  });
  console.log(metadata);
  if (routes[0].position) await enterRoom(page);
  const results = [];
  const save = () =>
    writeFile(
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
  for (const route of routes) {
    for (let repetition = 1; repetition <= 3; repetition++) {
      for (const engine of route.position
        ? repetition % 2
          ? ["ammo", "jolt"]
          : ["jolt", "ammo"]
        : repetition % 2
          ? ["room", "ammo", "jolt"]
          : ["jolt", "ammo", "room"]) {
        const mounted = route.position
          ? await positionAvatar(page, route)
          : false;
        await page.evaluate(() => delete document.body.dataset.xepaMeasuring);
        const measurement = page.evaluate(
          async ({ engine, duration }) => {
            const worker = engine === "room" ? null : new Worker("/worker.js");
            let steps = 0,
              buffer = new Float32Array(500 * 7),
              pending = false;
            let interval, watchdog, animation;
            const workerSamples = [];
            const ask = (data) =>
              new Promise((resolve, reject) => {
                worker.onmessage = ({ data: answer }) =>
                  answer.error
                    ? reject(new Error(answer.error))
                    : resolve(answer);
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
              const camera = () =>
                document
                  .querySelector("a-scene")
                  .camera.getWorldPosition(new THREE.Vector3())
                  .toArray();
              const startPosition = camera();
              let previous;
              await new Promise((resolve, reject) => {
                const start = performance.now();
                document.body.dataset.xepaMeasuring = "yes";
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
                  if (now - start >= duration) resolve();
                  else animation = requestAnimationFrame(tick);
                };
                animation = requestAnimationFrame(tick);
              });
              return {
                frames,
                steps,
                workerSamples,
                startPosition,
                endPosition: camera(),
              };
            } finally {
              clearInterval(interval);
              clearTimeout(watchdog);
              cancelAnimationFrame(animation);
              worker?.terminate();
            }
          },
          { engine, duration: route.position ? 4000 : 8000 },
        );
        const [samples] = await Promise.all([
          measurement,
          route.keys &&
            page
              .waitForFunction(
                () => document.body.dataset.xepaMeasuring === "yes",
                null,
                { timeout: 15000 },
              )
              .then(() =>
                moveAvatar(
                  page,
                  route.name === "Pista de skate" && !mounted
                    ? ["w", "a", "s", "d"]
                    : route.keys,
                ),
              ),
        ]);
        console.log(
          route.name,
          repetition,
          engine,
          samples.frames.length,
          samples.steps,
        );
        results.push({
          route: route.name,
          repetition,
          engine,
          mounted,
          ...samples,
        });
        await save();
      }
    }
  }
} finally {
  await browser?.close();
  server.kill();
}
