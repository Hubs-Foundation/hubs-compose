import { createRequire } from "node:module";
import { writeFile } from "node:fs/promises";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.XEPA_PLAYWRIGHT || "playwright");
const room = process.argv[2] || "https://hubs.local:4000/mGXpv4X/xepa-piloto-de-entrada-e-passeio";
const output = process.argv[3] || "docs/resultados/skate-jolt-local.json";
const testFallback = process.env.XEPA_SKATE_FALLBACK === "1";
const browser = await chromium.launch({
  executablePath: process.env.XEPA_TEST_CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe",
  headless: true,
  args: [
    "--host-resolver-rules=MAP hubs.local 127.0.0.1", "--use-angle=d3d11",
    "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"
  ]
});
const pages = new Map();
const results = [];

async function enter(engine) {
  const page = await browser.newPage({ ignoreHTTPSErrors: true, viewport: { width: 1280, height: 720 } });
  const url = new URL(room);
  if (engine === "three") url.searchParams.set("xepaSkate", "three");
  else url.searchParams.delete("xepaSkate");
  const assets = [];
  const blocked = [];
  if (engine === "fallback") {
    await page.route(/\/[^/]*jolt-physics[^/]*\.wasm(?:\?|$)/, async route => {
      blocked.push(route.request().url());
      await route.abort();
    });
  }
  page.on("response", response => {
    if (response.url().includes("jolt-physics")) assets.push({ url: response.url(), status: response.status() });
  });
  await page.goto(url.href, { waitUntil: "domcontentloaded" });
  await page.waitForFunction(() => document.querySelector("a-scene")?.systems.nav?.mesh, null, { timeout: 90000 });
  await page.getByText("Entrar", { exact: true }).first().click();
  await page.getByRole("heading", { name: "Configurações do Microfone" }).waitFor();
  await page.getByRole("button", { name: /^(Continuar|Entrar)$/ }).last().click();
  const profile = page.getByRole("heading", { name: "Configuração de Avatar" });
  if (await profile.waitFor({ timeout: 8000 }).then(() => true, () => false)) {
    await page.getByRole("button", { name: "Aceitar", exact: true }).click();
  }
  await page.waitForFunction(() => document.querySelector("a-scene")?.is("entered"));
  return { page, assets, blocked };
}

async function teleport(page, coords) {
  await page.evaluate(point => {
    const controller = document.querySelector("a-scene").systems["hubs-systems"].characterController;
    controller.enqueueWaypointTravelTo(new THREE.Matrix4().setPosition(...point), true, {
      snapToNavMesh: true, willMaintainInitialOrientation: false, willDisableTeleporting: false, willDisableMotion: false
    });
  }, coords);
  await page.waitForFunction(([x, , z]) => {
    const controller = document.querySelector("a-scene").systems["hubs-systems"].characterController;
    const p = controller.avatarPOV.object3D.getWorldPosition(new THREE.Vector3());
    return Math.hypot(p.x - x, p.z - z) < 1.5;
  }, coords, { timeout: 12000 });
}

async function hold(page, keys, ms) {
  for (const key of keys) await page.keyboard.down(key);
  try {
    await page.waitForTimeout(ms);
  } finally {
    for (const key of keys.toReversed()) await page.keyboard.up(key);
  }
}

async function trick(page, steer) {
  await page.keyboard.down("e");
  if (steer) await page.keyboard.down(steer);
  try {
    await page.waitForTimeout(240);
    await page.keyboard.press("Space");
    await page.waitForTimeout(760);
  } finally {
    if (steer) await page.keyboard.up(steer);
    await page.keyboard.up("e");
  }
}

try {
  for (let repetition = 1; repetition <= (testFallback ? 1 : 3); repetition++) {
    for (const engine of testFallback ? ["fallback"] : repetition % 2 ? ["three", "jolt"] : ["jolt", "three"]) {
      if (!pages.has(engine)) pages.set(engine, await enter(engine));
      const { page, assets, blocked } = pages.get(engine);
      await page.bringToFront();
      if (repetition > 1) {
        await teleport(page, [-108, 1, 74]);
        await page.locator(".xepa-skate-primary").waitFor({ state: "detached", timeout: 10000 });
      }
      await teleport(page, [-116, 0.57, 28]);
      const button = page.getByText("Montar no skate", { exact: true });
      await button.waitFor({ timeout: 15000 });
      const mounted = page.locator(`[data-physics="${engine === "fallback" ? "three" : engine}"]`);
      const start = Date.now();
      await button.click();
      await mounted.waitFor({ timeout: 20000 });
      if (engine === "fallback" && !blocked.length) throw new Error("O teste não bloqueou o WASM do Jolt.");
      const mountMs = Date.now() - start;
      await page.evaluate(() => {
        const samples = { frames: [], poses: [], actions: [], tricks: [] };
        const scene = document.querySelector("a-scene");
        const controller = scene.systems["hubs-systems"].characterController;
        const point = new THREE.Vector3();
        let previous, lastAction, raf;
        function track(now) {
          if (previous !== undefined) samples.frames.push(now - previous);
          previous = now;
          samples.poses.push(controller.avatarPOV.object3D.getWorldPosition(point).toArray());
          const action = controller.avatarRig.components["networked-avatar"].data.locomotion_action;
          if (action && action !== lastAction) samples.actions.push(action);
          lastAction = action;
          raf = requestAnimationFrame(track);
        }
        function record(event) { samples.tricks.push(event.detail); }
        window.addEventListener("xepa-skate-trick", record);
        raf = requestAnimationFrame(track);
        window.finishXepaSkateCapture = () => {
          cancelAnimationFrame(raf);
          window.removeEventListener("xepa-skate-trick", record);
          return samples;
        };
      });
      await hold(page, ["w"], 550);
      await hold(page, ["w", "Shift"], 770);
      await trick(page);
      await hold(page, ["s"], 450);
      await trick(page, "d");
      await hold(page, ["a", "w"], 400);
      const samples = await page.evaluate(() => window.finishXepaSkateCapture());
      await page.keyboard.press("Escape");
      await mounted.waitFor({ state: "detached", timeout: 5000 });
      const metadata = await page.evaluate(() => {
        const scene = document.querySelector("a-scene");
        const gl = scene.renderer.getContext();
        const debug = gl.getExtension("WEBGL_debug_renderer_info");
        return {
          scene: window.APP.hub.scene.scene_id,
          renderer: debug && gl.getParameter(debug.UNMASKED_RENDERER_WEBGL),
          buffer: [gl.drawingBufferWidth, gl.drawingBufferHeight],
          composer: Boolean(window.APP.fx.composer),
          build: [...document.scripts].map(script => script.src).find(src => /\/hub-[a-f0-9]+\.js$/.test(src))
        };
      });
      results.push({ engine, repetition, mountMs, assets, blocked, metadata, ...samples });
      await writeFile(output, JSON.stringify({ room, browser: browser.version(), results }));
      console.log(engine, repetition, "montagem", mountMs, "ms", samples.actions.length, "saltos", samples.tricks);
    }
  }
} finally {
  await browser.close();
}
