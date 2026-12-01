import { createRequire } from "node:module";
import { writeFile } from "node:fs/promises";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.XEPA_PLAYWRIGHT || "playwright");
const room = "https://hubs.local:4000/mGXpv4X/xepa-piloto-de-entrada-e-passeio";
const output = process.argv[2] || "docs/resultados/transicoes-fisica-local.json";
const browser = await chromium.launch({
  executablePath: process.env.XEPA_TEST_CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe",
  headless: true,
  args: [
    "--host-resolver-rules=MAP hubs.local 127.0.0.1", "--use-angle=d3d11",
    "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"
  ]
});
const evidence = { scenario: "xepa-real-zone-transitions-v1", room, browser: browser.version(), results: [] };

async function hold(page, keys, duration) {
  for (const key of keys) await page.keyboard.down(key);
  try {
    await page.waitForTimeout(duration);
  } finally {
    for (const key of keys.toReversed()) await page.keyboard.up(key);
  }
}

async function walkToZ(page, keys, threshold, increasing, timeout) {
  for (const key of keys) await page.keyboard.down(key);
  try {
    await page.waitForFunction(({ threshold, increasing }) => {
      const rig = document.getElementById("avatar-rig").object3D;
      const z = rig.getWorldPosition(new THREE.Vector3()).z;
      return increasing ? z >= threshold : z <= threshold;
    }, { threshold, increasing }, { timeout });
    return true;
  } catch (error) {
    if (error.name !== "TimeoutError") throw error;
    return false;
  } finally {
    for (const key of keys.toReversed()) await page.keyboard.up(key);
  }
}

async function position(page, xyz, yaw) {
  await page.evaluate(({ xyz, yaw }) => {
    const controller = document.querySelector("a-scene").systems["hubs-systems"].characterController;
    controller.enqueueWaypointTravelTo(new THREE.Matrix4().makeRotationY(yaw).setPosition(...xyz), true, {
      snapToNavMesh: true, willMaintainInitialOrientation: false, willDisableTeleporting: false, willDisableMotion: false
    });
  }, { xyz, yaw });
  await page.waitForFunction(([x, , z]) => {
    const controller = document.querySelector("a-scene").systems["hubs-systems"].characterController;
    const p = controller.avatarPOV.object3D.getWorldPosition(new THREE.Vector3());
    return Math.hypot(p.x - x, p.z - z) < 1.5 && !controller.activeWaypoint && !controller.waypoints.length;
  }, xyz, { timeout: 12000 });
}

async function startSampling(page) {
  await page.evaluate(() => {
    const scene = document.querySelector("a-scene");
    const rig = document.getElementById("avatar-rig").object3D;
    const point = new THREE.Vector3();
    const holder = () => scene.object3D.getObjectByName("xepa-zone-holder");
    const state = () => (holder()?.children || []).map(zone => [zone.name, zone.visible]);
    const samples = [];
    const events = [];
    const start = performance.now();
    let previous, frame, last;
    const sample = now => {
      rig.getWorldPosition(point);
      const zones = state();
      const bodies = scene.systems["hubs-systems"].physicsSystem.bodyUuidToData.size;
      const key = JSON.stringify([zones, bodies]);
      if (key !== last) {
        const { geometries, textures } = scene.renderer.info.memory;
        events.push({
          elapsedMs: now - start, position: point.toArray(), zones, bodies, geometries, textures,
          jsHeapBytes: performance.memory?.usedJSHeapSize ?? null
        });
      }
      last = key;
      if (previous !== undefined) samples.push([now - start, now - previous, ...point.toArray()]);
      previous = now;
      frame = requestAnimationFrame(sample);
    };
    frame = requestAnimationFrame(sample);
    window.finishXepaZoneCapture = () => {
      cancelAnimationFrame(frame);
      delete window.finishXepaZoneCapture;
      return { samples, events };
    };
  });
}

try {
  const page = await browser.newPage({ ignoreHTTPSErrors: true, viewport: { width: 1280, height: 720 } });
  const started = Date.now();
  await page.goto(room, { waitUntil: "domcontentloaded" });
  await page.waitForFunction(() => document.querySelector("a-scene")?.systems.nav?.mesh, null, { timeout: 90000 });
  evidence.navReadyMs = Date.now() - started;
  await page.getByText("Entrar", { exact: true }).first().click();
  await page.getByRole("heading", { name: "Configurações do Microfone" }).waitFor();
  await page.getByRole("button", { name: /^(Continuar|Entrar)$/ }).last().click();
  const avatar = page.getByRole("heading", { name: "Configuração de Avatar" });
  if (await avatar.waitFor({ timeout: 8000 }).then(() => true, () => false)) {
    await page.getByRole("button", { name: "Aceitar", exact: true }).click();
  }
  await page.waitForFunction(() => document.querySelector("a-scene")?.is("entered"));
  evidence.metadata = await page.evaluate(() => {
    const scene = document.querySelector("a-scene");
    const gl = scene.renderer.getContext();
    const debug = gl.getExtension("WEBGL_debug_renderer_info");
    return {
      scene: window.APP.hub.scene.scene_id,
      build: [...document.scripts].find(script => /\/hub-[a-f0-9]+\.js$/.test(script.src))?.src,
      mode: window.APP.fx.composer ? "composer" : "direct",
      renderer: debug && gl.getParameter(debug.UNMASKED_RENDERER_WEBGL),
      buffer: [gl.drawingBufferWidth, gl.drawingBufferHeight],
      occupancy: document.body.innerText.match(/Participantes\s*\(\d+\)/)?.[0] ?? null
    };
  });
  for (let repetition = 1; repetition <= 3; repetition++) {
    const order = repetition % 2 ? ["omni", "gallery"] : ["gallery", "omni"];
    for (const route of order) {
      if (route === "omni") {
        await position(page, [344, 0.57, 124], 0);
        await page.waitForFunction(() => {
          const names = document.querySelector("a-scene").object3D.getObjectByName("xepa-zone-holder")?.children || [];
          return !names.some(zone => /^xepa-zone-dc-/i.test(zone.name));
        }, null, { timeout: 10000 });
      } else {
        await position(page, [0, 0.57, 85], Math.PI);
        await page.waitForFunction(() => {
          const holder = document.querySelector("a-scene").object3D.getObjectByName("xepa-zone-holder");
          return !holder?.children.some(zone => /^xepa-zone-dc-/i.test(zone.name));
        }, null, { timeout: 10000 });
      }
      await startSampling(page);
      const reached = {};
      if (route === "omni") {
        reached.inside = await walkToZ(page, ["Shift", "w"], 167, true, 14000);
        reached.outside = await walkToZ(page, ["s"], 126, false, 16000);
        await page.waitForTimeout(600);
      } else {
        reached.approach = await walkToZ(page, ["w"], 79, false, 4500);
        await hold(page, ["d"], 2000);
        reached.inside = await walkToZ(page, ["w"], 66, false, 7000);
        reached.outside = await walkToZ(page, ["s"], 85, true, 8500);
      }
      const capture = await page.evaluate(() => window.finishXepaZoneCapture());
      evidence.results.push({ route, repetition, reached, ...capture });
      await writeFile(output, JSON.stringify(evidence));
      console.log(route, repetition, capture.samples.length, "quadros", capture.events.map(event => [event.position[2].toFixed(1), event.zones]));
    }
  }
} finally {
  await browser.close();
}
