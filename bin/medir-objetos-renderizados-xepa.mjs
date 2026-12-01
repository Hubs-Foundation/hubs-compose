import { spawn } from "node:child_process";
import { once } from "node:events";
import { writeFile } from "node:fs/promises";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.XEPA_PLAYWRIGHT || "playwright");
const args = process.argv[2] ? [process.argv[2]] : [];
const output = process.argv[3] || "docs/resultados/objetos-renderizados-local.json";
const room = "https://hubs.local:4000/mGXpv4X/xepa-piloto-de-entrada-e-passeio";
const server = spawn(process.execPath, ["services/hubs/scripts/jolt-lab/serve.mjs", ...args], {
  stdio: ["ignore", "pipe", "inherit"]
});
let browser;
try {
  const lab = String((await once(server.stdout, "data"))[0]).trim();
  browser = await chromium.launch({
    executablePath: process.env.XEPA_TEST_CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: true,
    args: ["--host-resolver-rules=MAP hubs.local 127.0.0.1", "--use-angle=d3d11"]
  });
  const page = await browser.newPage({ ignoreHTTPSErrors: true, viewport: { width: 1280, height: 720 } });
  const labPaths = new Set([
    "/worker.js", "/jolt/jolt-physics.wasm.mjs", "/jolt/jolt-physics.wasm.wasm",
    "/ammo/ammo.wasm.js", "/ammo/ammo.wasm.wasm"
  ]);
  await page.route(url => url.origin === new URL(room).origin && labPaths.has(url.pathname), async route => {
    const response = await fetch(lab + new URL(route.request().url()).pathname);
    await route.fulfill({ status: response.status, contentType: response.headers.get("content-type"), body: Buffer.from(await response.arrayBuffer()) });
  });
  const started = Date.now();
  await page.goto(room, { waitUntil: "domcontentloaded" });
  await page.waitForFunction(() => document.querySelector("a-scene")?.systems.nav?.mesh, null, { timeout: 90000 });
  const navReadyMs = Date.now() - started;
  await page.waitForFunction(() => document.querySelector("a-scene")?.renderer?.info.render.calls > 0);
  await page.waitForTimeout(2500);
  const metadata = await page.evaluate(() => {
    const scene = document.querySelector("a-scene");
    const gl = scene.renderer.getContext();
    const debug = gl.getExtension("WEBGL_debug_renderer_info");
    return {
      scene: APP.hub.scene.scene_id,
      build: [...document.scripts].find(script => /\/hub-[a-f0-9]+\.js$/.test(script.src))?.src,
      mode: APP.fx.composer ? "composer" : "direct",
      renderer: debug && gl.getParameter(debug.UNMASKED_RENDERER_WEBGL),
      buffer: [gl.drawingBufferWidth, gl.drawingBufferHeight],
      camera: scene.camera.getWorldPosition(new THREE.Vector3()).toArray(),
      occupancy: document.body.innerText.match(/Participantes\s*\(\d+\)/)?.[0] ?? null
    };
  });
  console.log(metadata);
  const evidence = { room, metadata, browser: browser.version(), navReadyMs, results: [] };
  for (let repetition = 1; repetition <= 3; repetition++) {
    const order = repetition % 2 ? ["ammo", "jolt"] : ["jolt", "ammo"];
    for (const count of [50, 500]) {
      for (const engine of order) {
        const result = await page.evaluate(async ({ engine, count }) => {
          const scene = document.querySelector("a-scene");
          const camera = scene.camera;
          const worker = new Worker("/worker.js");
          const geometry = new THREE.BoxGeometry(1, 1, 1);
          const material = new THREE.MeshBasicMaterial({ color: 0xffbc61, depthTest: false, depthWrite: false });
          const mesh = new THREE.InstancedMesh(geometry, material, count);
          mesh.frustumCulled = false;
          mesh.renderOrder = 10000;
          mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
          mesh.scale.setScalar(0.24);
          mesh.position.set(0, -1, -18);
          const matrix = new THREE.Matrix4();
          const position = new THREE.Vector3();
          const rotation = new THREE.Quaternion();
          const scale = new THREE.Vector3(1, 1, 1);
          const frames = [];
          const steps = [];
          let rendered = 0, raf, previous, phase = "before";
          mesh.onAfterRender = () => rendered++;
          let transforms = new Float32Array(count * 7);
          const request = (data, transfer = []) => new Promise((resolve, reject) => {
            const timeout = setTimeout(() => reject(new Error("Worker sem resposta.")), 10000);
            worker.onmessage = ({ data: reply }) => {
              clearTimeout(timeout);
              if (reply.error) reject(new Error(reply.error));
              else resolve(reply);
            };
            worker.onerror = error => {
              clearTimeout(timeout);
              reject(new Error(error.message));
            };
            worker.postMessage(data, transfer);
          });
          const onFrame = () => new Promise(resolve => requestAnimationFrame(resolve));
          const start = performance.now();
          const monitor = now => {
            if (previous !== undefined) frames.push([now - start, now - previous, phase]);
            previous = now;
            raf = requestAnimationFrame(monitor);
          };
          try {
            await request({ engine, count: 0, sleeping: false, allowSleep: true });
            raf = requestAnimationFrame(monitor);
            for (let frame = 0; frame < 25; frame++) await onFrame();
            phase = "spawn";
            const spawn = await request({ operation: "spawn", count });
            if (spawn.dynamic !== count) throw new Error("Lote incompleto.");
            for (let step = 0; step < 150; step++) {
              await onFrame();
              const sent = performance.now();
              const sample = await request(transforms, [transforms.buffer]);
              transforms = sample.transforms;
              const applyStart = performance.now();
              for (let index = 0; index < count; index++) {
                const offset = index * 7;
                position.set(transforms[offset], transforms[offset + 1], transforms[offset + 2] - 17);
                rotation.fromArray(transforms, offset + 3);
                mesh.setMatrixAt(index, matrix.compose(position, rotation, scale));
              }
              mesh.instanceMatrix.needsUpdate = true;
              steps.push([sample.stepMs, sample.readMs, applyStart - sent, performance.now() - applyStart]);
              if (step === 0) camera.add(mesh);
              phase = "motion";
            }
            phase = "remove";
            const remove = await request({ operation: "remove" });
            mesh.removeFromParent();
            await onFrame();
            phase = "after";
            for (let frame = 0; frame < 25; frame++) await onFrame();
            if (!rendered || remove.dynamic !== 0 || !transforms.every(Number.isFinite)) throw new Error("Falha de renderização ou descarte.");
            return { frames, steps, rendered, spawnMs: spawn.elapsedMs, removeMs: remove.elapsedMs };
          } finally {
            cancelAnimationFrame(raf);
            worker.terminate();
            mesh.removeFromParent();
            mesh.dispose?.();
            geometry.dispose();
            material.dispose();
          }
        }, { engine, count });
        evidence.results.push({ engine, count, repetition, ...result });
        await writeFile(output, JSON.stringify(evidence));
        console.log(repetition, engine, count, result.rendered, "quadros desenhados");
      }
    }
  }
} finally {
  await browser?.close();
  server.kill();
}
