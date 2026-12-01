import { spawn } from "node:child_process";
import { once } from "node:events";
import { writeFile } from "node:fs/promises";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.XEPA_PLAYWRIGHT || "playwright");
const args = process.argv[2] ? [process.argv[2]] : [];
const arenaMode = process.env.XEPA_OBJECT_ARENA === "1";
const output = process.argv[3] || (arenaMode
  ? "docs/resultados/objetos-no-cenario-local.json"
  : "docs/resultados/objetos-renderizados-local.json");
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
  const arena = arenaMode ? await page.evaluate(() => {
    const scene = document.querySelector("a-scene");
    const environment = document.querySelector("#environment-scene").object3D;
    const surface = [];
    environment.traverseVisible(object => { if (object.isMesh && object.geometry) surface.push(object); });
    const nav = scene.systems.nav.mesh;
    const down = new THREE.Vector3(0, -1, 0);
    const ray = new THREE.Raycaster();
    const floor = (x, z) => {
      ray.set(new THREE.Vector3(x, 5, z), down);
      ray.far = 6;
      return ray.intersectObject(nav, false)[0]?.point.y;
    };
    const starts = [[344, 124], [0, 78], [344, 165], [336, 113], [0, 68], [4, 76]];
    for (const x of [-130, -125, -120, -116, -110]) for (const z of [-12, 0, 16, 28, 36]) starts.push([x, z]);
    const checked = [];
    for (const [x, z] of starts) {
      const y = floor(x, z);
      if (y === undefined) continue;
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const dir = new THREE.Vector3(dx, 0, dz);
        function wallHit(px, py, pz) {
          ray.set(new THREE.Vector3(px, py, pz), dir);
          ray.far = 10;
          return ray.intersectObjects(surface, false).find(hit => {
            if (!hit.face || hit.distance < 1.5) return false;
            const normal = hit.face.normal.clone().applyNormalMatrix(new THREE.Matrix3().getNormalMatrix(hit.object.matrixWorld));
            return Math.abs(normal.dot(dir)) > 0.97;
          });
        }
        const hit = wallHit(x, y + 0.9, z);
        if (!hit) continue;
        checked.push([x, z, dx, dz, hit.object.name, hit.distance.toFixed(1)]);
        const offsets = [-1.35, 0, 1.35];
        if (!offsets.every(offset => [0.4, 1.6].every(height => {
          const adjacent = wallHit(x + dz * offset, y + height, z - dx * offset);
          return adjacent && Math.abs(adjacent.distance - hit.distance) < 0.12;
        }))) continue;
        if (!offsets.every(offset => {
          const sample = floor(hit.point.x - dx + dz * offset, hit.point.z - dz - dx * offset);
          return sample !== undefined && Math.abs(sample - y) < 0.18;
        })) continue;
        return {
          origin: [hit.point.x, y, hit.point.z],
          yaw: Math.atan2(-dx, -dz),
          wall: hit.object.name || hit.object.parent?.name || "malha da cena",
          scale: 0.20
        };
      }
    }
    throw new Error(`Nenhuma parede plana e piso navegável compatíveis. ${surface.length} malhas, sondas: ${JSON.stringify(checked.slice(0, 9))}`);
  }) : null;
  if (arena) console.log("arena", arena);
  if (arena) {
    await page.evaluate(() => {
      const renderer = document.querySelector("a-scene").renderer;
      renderer.setPixelRatio(1);
      renderer.setSize(1280, 624, false);
    });
  }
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
  const evidence = { room, metadata, arena, browser: browser.version(), navReadyMs, results: [] };
  for (let repetition = 1; repetition <= 3; repetition++) {
    const order = repetition % 2 ? ["ammo", "jolt"] : ["jolt", "ammo"];
    for (const count of arena ? [50] : [50, 500]) {
      for (const engine of order) {
        const result = await page.evaluate(async ({ engine, count, arena }) => {
          const scene = document.querySelector("a-scene");
          const camera = scene.camera;
          const worker = new Worker("/worker.js");
          const geometry = new THREE.BoxGeometry(1, 1, 1);
          const material = new THREE.MeshBasicMaterial({ color: 0xffbc61, depthTest: Boolean(arena), depthWrite: Boolean(arena) });
          const mesh = new THREE.InstancedMesh(geometry, material, count);
          mesh.frustumCulled = false;
          mesh.renderOrder = 10000;
          mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
          mesh.scale.setScalar(arena?.scale ?? 0.24);
          mesh.position.set(...(arena?.origin ?? [0, -1, -18]));
          if (arena) mesh.rotation.y = arena.yaw;
          const matrix = new THREE.Matrix4();
          const position = new THREE.Vector3();
          const rotation = new THREE.Quaternion();
          const scale = new THREE.Vector3(1, 1, 1);
          const frames = [];
          const steps = [];
          const contact = { wallStep: null, minWallGap: Infinity, maxPenetration: 0, fallen: 0, minY: Infinity, visible: 0 };
          const cameraPosition = new THREE.Vector3();
          const cameraTarget = new THREE.Vector3();
          const sceneRoot = scene.object3D;
          const renderer = scene.renderer;
          const originalRender = renderer.render;
          let view = camera;
          if (arena) {
            cameraTarget.set(...arena.origin).y += 0.7;
            cameraPosition.copy(cameraTarget).add(new THREE.Vector3(Math.sin(arena.yaw) * 5, 1.6, Math.cos(arena.yaw) * 5));
            const gl = renderer.getContext();
            view = new THREE.PerspectiveCamera(camera.fov, gl.drawingBufferWidth / gl.drawingBufferHeight, camera.near, camera.far);
            view.position.copy(cameraPosition);
            view.lookAt(cameraTarget);
            view.matrixNeedsUpdate = true;
            view.updateMatrices?.(true, true);
            view.updateMatrixWorld(true);
            renderer.render = function (root, activeCamera, ...args) {
              return originalRender.call(this, root, root === sceneRoot ? view : activeCamera, ...args);
            };
          }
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
            await request({ engine, count: 0, sleeping: false, allowSleep: true, arena: Boolean(arena) });
            raf = requestAnimationFrame(monitor);
            for (let frame = 0; frame < 25; frame++) await onFrame();
            phase = "spawn";
            const spawn = await request({ operation: "spawn", count });
            if (spawn.dynamic !== count) throw new Error("Lote incompleto.");
            for (let step = 0; step < 150; step++) {
              if (arena && step === 24) await request({ operation: "push" });
              await onFrame();
              const sent = performance.now();
              const sample = await request(transforms, [transforms.buffer]);
              transforms = sample.transforms;
              const applyStart = performance.now();
              for (let index = 0; index < count; index++) {
                const offset = index * 7;
                position.set(transforms[offset], transforms[offset + 1], transforms[offset + 2] - (arena ? 0 : 17));
                rotation.fromArray(transforms, offset + 3);
                mesh.setMatrixAt(index, matrix.compose(position, rotation, scale));
                if (arena) {
                  contact.minY = Math.min(contact.minY, position.y);
                  const axes = matrix.elements;
                  const wallGap = position.z - 0.5 * (Math.abs(axes[2]) + Math.abs(axes[6]) + Math.abs(axes[10]));
                  contact.minWallGap = Math.min(contact.minWallGap, wallGap);
                  contact.maxPenetration = Math.max(contact.maxPenetration, -wallGap);
                  if (step >= 24 && wallGap < 0.06 && contact.wallStep === null) contact.wallStep = step;
                  if (step === 149 && position.y < 0.3) contact.fallen++;
                }
              }
              mesh.instanceMatrix.needsUpdate = true;
              steps.push([sample.stepMs, sample.readMs, applyStart - sent, performance.now() - applyStart]);
              if (step === 0) (arena ? scene.object3D : camera).add(mesh);
              if (arena && step === 35) {
                mesh.updateMatrixWorld(true);
                for (let index = 0; index < count; index++) {
                  position.fromArray(transforms, index * 7).applyMatrix4(mesh.matrixWorld).project(view);
                  if (Math.abs(position.x) <= 1 && Math.abs(position.y) <= 1 && Math.abs(position.z) <= 1) contact.visible++;
                }
              }
              phase = "motion";
            }
            phase = "remove";
            const remove = await request({ operation: "remove" });
            mesh.removeFromParent();
            await onFrame();
            phase = "after";
            for (let frame = 0; frame < 25; frame++) await onFrame();
            if (!rendered || remove.dynamic !== 0 || !transforms.every(Number.isFinite)) throw new Error("Falha de renderização ou descarte.");
            if (arena && contact.visible < count * 0.8) {
              throw new Error(`A bancada ficou fora do enquadramento: ${JSON.stringify(contact)}`);
            }
            const gl = renderer.getContext();
            return {
              frames, steps, rendered, ...(arena && { contact }),
              buffer: [gl.drawingBufferWidth, gl.drawingBufferHeight],
              spawnMs: spawn.elapsedMs, removeMs: remove.elapsedMs
            };
          } finally {
            cancelAnimationFrame(raf);
            worker.terminate();
            mesh.removeFromParent();
            mesh.dispose?.();
            geometry.dispose();
            material.dispose();
            renderer.render = originalRender;
          }
        }, { engine, count, arena });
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
