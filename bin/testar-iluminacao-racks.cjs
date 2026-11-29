const assert = require("node:assert/strict");
const { createHash } = require("node:crypto");
const fs = require("node:fs");
const https = require("node:https");
const path = require("node:path");
const { chromium } = require("../../assets/data_center/preview/node_modules/playwright-core");

const room = "https://hubs.local:4000/nmSKpn8/xepa-piloto-data-center-v4";
const rackPackage = process.env.XEPA_TEST_RACK_FILE || "5b6bd97a-6199-44b2-817c-7d3f2788e4d2.glb";
const basePackage = process.env.XEPA_TEST_BASE_FILE || "61a6c29a-20b6-45d8-90f8-b8e7070c86bb.glb";

async function sample(browser, candidate, lightmapUrl, output, label, run, isolatedMap, materialPair) {
  const context = await browser.newContext({
    ignoreHTTPSErrors: true,
    viewport: { width: 1472, height: 769 }
  });
  try {
    const page = await context.newPage();
    let packageResponse;
    page.on("response", response => {
      if (new URL(response.url()).pathname.endsWith("/files/" + rackPackage)) packageResponse = response;
    });
    if (candidate) {
      await page.route("**/files/" + rackPackage,
        route => route.fulfill({ path: candidate, contentType: "model/gltf-binary" }));
    }
    if (lightmapUrl) {
      // Stream the base to Chrome. A CDP fulfill exceeds the pipe limit after base64 encoding.
      await page.route("**/files/" + basePackage,
        route => route.fulfill({ status: 307, headers: { location: lightmapUrl } }));
    }
    console.error(`Abrindo ${label}`);
    await page.goto(room, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.waitForFunction(() => document.querySelector("a-scene")?.systems.nav?.mesh, {}, { timeout: 120000 });
    const enter = page.getByRole("button", { name: /^(Entrar|Join Room|Enter Room)$/i });
    await enter.click();
    const accept = page.getByRole("button", { name: /^(Aceitar|Accept)$/i });
    if (await accept.isVisible()) {
      await accept.click();
      await enter.click();
    }
    await page.waitForFunction(() => document.querySelector("a-scene").is("entered"), {}, { timeout: 45000 });
    const skipTour = page.getByRole("button", { name: /salta il tour|pular.*tour|skip.*tour/i });
    if (await skipTour.isVisible()) await skipTour.click();
    await page.evaluate(() => {
      const { characterController } = document.querySelector("a-scene").systems["hubs-systems"];
      characterController.enqueueWaypointTravelTo(new THREE.Matrix4().setPosition(344, 0.57, 127), true, {
        snapToNavMesh: true,
        willMaintainInitialOrientation: false,
        willDisableTeleporting: false,
        willDisableMotion: false
      });
    });
    await page.waitForFunction(() => {
      const { characterController } = document.querySelector("a-scene").systems["hubs-systems"];
      return Math.abs(characterController.avatarPOV.object3D.getWorldPosition(new THREE.Vector3()).z - 127) < 0.5;
    });
    const runKey = run ? "Shift" : null;
    if (runKey) await page.keyboard.down(runKey);
    const result = page.evaluate(() => new Promise(resolve => {
      const scene = document.querySelector("a-scene");
      const { avatarPOV } = scene.systems["hubs-systems"].characterController;
      const zones = scene.object3D.getObjectByName("xepa-zone-holder");
      const position = new THREE.Vector3();
      const samples = { threshold: [], interior: [], reveal: null };
      let previous;
      function collect(now) {
        const { z } = avatarPOV.object3D.getWorldPosition(position);
        if (!samples.reveal &&
            zones?.children.find(object => object.name === "xepa-zone-dc-sala-racks")?.visible) {
          samples.reveal = { z, atMs: now };
        }
        const interval = now - previous;
        if (previous !== undefined && z >= 155) {
          samples[z < 160 ? "threshold" : "interior"].push(interval);
        }
        previous = now;
        if (z >= 166.4) resolve(samples);
        else requestAnimationFrame(collect);
      }
      requestAnimationFrame(collect);
    }));
    await page.keyboard.down("w");
    let timeout;
    let traversal;
    try {
      traversal = await Promise.race([result, new Promise((_, reject) => {
        timeout = setTimeout(() => {
          page.evaluate(() => {
            const scene = document.querySelector("a-scene");
            return scene.systems["hubs-systems"].characterController.avatarPOV.object3D
              .getWorldPosition(new THREE.Vector3()).toArray();
          }).then(position => reject(new Error(`Travessia parou em ${position.join(", ")}.`)), reject);
        }, 25000);
      })]);
    } finally {
      clearTimeout(timeout);
      await page.keyboard.up("w");
      if (runKey) await page.keyboard.up(runKey);
    }
    await page.waitForFunction(() => {
      let visible = false;
      document.querySelector("a-scene").object3D.traverseVisible(object => {
        if (object.isMesh && object.name.includes("V3_XEPA_DC_NUCLEO_A")) visible = true;
      });
      return visible;
    }, {}, { timeout: 15000 });
    assert(packageResponse, "O pacote dos racks precisa ser solicitado na travessia.");
    assert.equal(packageResponse.status(), 200);
    if (materialPair) {
      await compareResidentMaterials(page, materialPair);
      return;
    }
    if (isolatedMap === "reflection") {
      await compareCabinetReflection(page, output);
      return;
    }
    const map = isolatedMap || "lightMap";
    const suffix = map === "aoMap" ? " | contato dos racks" : " | luz dos racks";
    if (lightmapUrl) {
      assert(await page.evaluate(({ map, suffix }) => {
        const scene = document.querySelector("a-scene");
        let loaded = false;
        scene.object3D.traverseVisible(object => {
          if (object.material?.name?.endsWith(suffix) &&
              object.material[map] && object.geometry?.getAttribute("uv2")) loaded = true;
        });
        return loaded;
      }, { map, suffix }), "O Hubs precisa carregar a textura e o segundo conjunto de UVs no piso.");
    }
    if (isolatedMap) {
      await compareResidentMap(page, output, map, suffix);
      return;
    }
    await page.screenshot({ path: path.join(output, label + ".png") });
    const resident = await page.evaluate(() => new Promise(resolve => {
      const frames = [];
      let previous;
      let start;
      const scene = document.querySelector("a-scene");
      const gl = scene.renderer.getContext();
      const debug = gl.getExtension("WEBGL_debug_renderer_info");
      function collect(now) {
        start ??= now;
        if (previous !== undefined) frames.push(now - previous);
        previous = now;
        if (now - start >= 4500) {
          resolve({
            frames,
            renderer: debug && gl.getParameter(debug.UNMASKED_RENDERER_WEBGL),
            ...scene.renderer.info.render
          });
        } else requestAnimationFrame(collect);
      }
      requestAnimationFrame(collect);
    }));
    const summarize = frames => {
      assert(frames.length);
      const sorted = frames.slice().sort((a, b) => a - b);
      const elapsed = frames.reduce((total, frame) => total + frame, 0);
      return {
        fps: 1000 * frames.length / elapsed,
        frames: frames.length,
        p95: sorted[Math.ceil(sorted.length * 0.95) - 1],
        p99: sorted[Math.ceil(sorted.length * 0.99) - 1]
      };
    };
    const { frames, ...renderer } = resident;
    const body = await packageResponse.body();
    console.log(JSON.stringify({
      label,
      bytes: body.length,
      sha256: createHash("sha256").update(body).digest("hex"),
      threshold: summarize(traversal.threshold),
      interior: summarize(traversal.interior),
      reveal: traversal.reveal,
      resident: summarize(frames),
      bundle: await page.evaluate(() => Array.from(document.scripts, script => script.src).find(src => /\/hub-[a-f0-9]+\.js$/i.test(src))),
      renderer
    }));
  } finally {
    await context.close();
  }
}

async function compareResidentMap(page, output, map, suffix) {
  const floor = await page.evaluateHandle(({ map, suffix }) => {
    const scene = document.querySelector("a-scene");
    let material;
    scene.object3D.traverseVisible(object => {
      if (object.material?.name?.endsWith(suffix) && object.material[map]) material = object.material;
    });
    const { characterController } = scene.systems["hubs-systems"];
    if (map === "aoMap") {
      characterController.enqueueWaypointTravelTo(new THREE.Matrix4().makeRotationY(-Math.PI / 2).setPosition(339, 0.57, 166), true, {
        snapToNavMesh: true,
        willMaintainInitialOrientation: false,
        willDisableTeleporting: false,
        willDisableMotion: false
      });
    } else {
      characterController.enqueueInPlaceRotationAroundWorldUp(-Math.PI / 3);
    }
    return material;
  }, { map, suffix });
  const texture = await floor.evaluateHandle((material, map) => material[map], map);
  const setMap = enabled => floor.evaluate((material, { enabled, map, texture }) => {
    material[map] = enabled ? texture : null;
    material.needsUpdate = true;
  }, { enabled, map, texture });
  const label = map === "aoMap" ? "ao" : "lightmap";
  try {
    await page.waitForTimeout(500);
    const floorHits = await floor.evaluate(material => {
      const scene = document.querySelector("a-scene");
      const meshes = [];
      scene.object3D.traverseVisible(object => {
        if (object.isMesh && object.material?.visible !== false) meshes.push(object);
      });
      const ray = new THREE.Raycaster();
      return [[0.5, -0.45], [0.15, -0.45], [-0.15, -0.25]].map(([x, y]) => {
        ray.setFromCamera(new THREE.Vector2(x, y), scene.camera);
        const hits = ray.intersectObjects(meshes, false);
        return {
          screen: [x, y],
          visible: hits.find(hit => hit.face?.normal.y > 0.5)?.object.name,
          baked: hits.find(hit => hit.object.material === material)?.object.name
        };
      });
    });
    console.log(JSON.stringify({ floorHits }));
    // Warm both shader variants before timing the resident scene.
    for (const enabled of [false, true]) {
      await setMap(enabled);
      await page.waitForTimeout(900);
      await page.screenshot({ path: path.join(output, (enabled ? "com-" : "sem-") + label + ".png") });
    }
    for (const enabled of [false, true, true, false, false, true]) {
      await setMap(enabled);
      await page.waitForTimeout(700);
      const result = await measureResident(page);
      console.log(JSON.stringify({ map, enabled, ...result }));
    }
  } finally {
    await setMap(true);
    await texture.dispose();
    await floor.dispose();
  }
}

function measureResident(page) {
  return page.evaluate(() => new Promise(resolve => {
    const renderer = document.querySelector("a-scene").renderer;
    const intervals = [];
    let start;
    let previous;
    function collect(now) {
      start ??= now;
      if (previous !== undefined) intervals.push(now - previous);
      previous = now;
      if (now - start < 4500) {
        requestAnimationFrame(collect);
        return;
      }
      intervals.sort((a, b) => a - b);
      const percentile = fraction => intervals[Math.ceil(intervals.length * fraction) - 1];
      resolve({
        fps: 1000 * intervals.length / (now - start),
        p95: percentile(0.95), p99: percentile(0.99), samples: intervals.length,
        calls: renderer.info.render.calls, triangles: renderer.info.render.triangles
      });
    }
    requestAnimationFrame(collect);
  }));
}

function readMaterialValues(file) {
  const data = fs.readFileSync(file);
  const model = JSON.parse(data.toString("utf8", 20, 20 + data.readUInt32LE(12)));
  return Object.fromEntries(model.materials.map(material => [material.name, {
    color: material.pbrMetallicRoughness.baseColorFactor?.slice(0, 3),
    emissive: material.emissiveFactor
  }]));
}

async function compareResidentMaterials(page, { reference, candidate }) {
  const names = Object.keys(candidate).filter(name => JSON.stringify(reference[name]) !== JSON.stringify(candidate[name]));
  assert.equal(names.length, 9);
  const materials = await page.evaluateHandle(names => {
    const scene = document.querySelector("a-scene");
    const racks = scene.object3D.getObjectByName("xepa-zone-dc-sala-racks");
    const found = new Set();
    racks.traverse(object => {
      const materials = Array.isArray(object.material) ? object.material : [object.material];
      for (const material of materials) {
        if (names.includes(material?.name)) found.add(material);
      }
    });
    if (new Set(Array.from(found, material => material.name)).size !== names.length) {
      throw new Error("O pacote residente não contém os nove materiais da comparação.");
    }
    return Array.from(found);
  }, names);
  const apply = values => materials.evaluate((elements, values) => {
    for (const material of elements) {
      const { color, emissive } = values[material.name];
      material.color.fromArray(color);
      if (emissive) material.emissive.fromArray(emissive);
    }
  }, values);
  try {
    for (const variant of ["reference", "candidate", "candidate", "reference", "reference", "candidate"]) {
      await apply(variant === "reference" ? reference : candidate);
      await page.waitForTimeout(700);
      console.log(JSON.stringify({ variant, ...await measureResident(page) }));
    }
  } finally {
    await apply(candidate);
    await materials.dispose();
  }
}

async function compareCabinetReflection(page, output) {
  const cabinet = await page.evaluateHandle(() => {
    const scene = document.querySelector("a-scene");
    const cabinetParts = [];
    scene.object3D.traverseVisible(object => {
      if (object.isMesh && object.name.includes("V3_building_cdn-cabinet")) cabinetParts.push(object);
    });
    const mesh = cabinetParts.find(object => object.material?.name === "V323_Aluminio");
    if (!mesh?.material.isMeshStandardMaterial) {
      throw new Error(`Alumínio PBR do gabinete CDN indisponível: ${mesh?.material.type ?? "malha ausente"}.`);
    }
    const { characterController } = scene.systems["hubs-systems"];
    characterController.enqueueWaypointTravelTo(new THREE.Matrix4().makeRotationY(Math.PI).setPosition(370, 0.57, 166), true, {
      snapToNavMesh: true,
      willMaintainInitialOrientation: false,
      willDisableTeleporting: false,
      willDisableMotion: false
    });
    const original = mesh.material;
    const roughness = original.clone();
    roughness.roughness = 0.38;
    const reflected = roughness.clone();
    const cube = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType });
    const probe = new THREE.CubeCamera(0.15, 90, cube);
    probe.position.set(370, 1.5, 163.4);
    const started = performance.now();
    cabinetParts.forEach(object => { object.visible = false; });
    try {
      probe.update(scene.renderer, scene.object3D);
    } finally {
      cabinetParts.forEach(object => { object.visible = true; });
    }
    reflected.envMap = cube.texture;
    reflected.envMapIntensity = 0.8;
    return {
      mesh, original, roughness, reflected, cube,
      captureCpuMs: performance.now() - started
    };
  });
  const setMaterial = variant => cabinet.evaluate((state, variant) => {
    state.mesh.material = state[variant];
  }, variant);
  try {
    await page.waitForTimeout(900);
    const info = await cabinet.evaluate(({ mesh, original, captureCpuMs }) => {
      const scene = document.querySelector("a-scene");
      const camera = scene.camera.getWorldPosition(new THREE.Vector3());
      const center = new THREE.Box3().setFromObject(mesh).getCenter(new THREE.Vector3());
      return {
        mesh: mesh.name, type: original.type, originalRoughness: original.roughness,
        sceneEnvironment: Boolean(scene.object3D.environment), camera: camera.toArray(),
        cabinetProjection: center.project(scene.camera).toArray(), captureCpuMs
      };
    });
    console.log(JSON.stringify(info));
    for (const variant of ["original", "roughness", "reflected"]) {
      await setMaterial(variant);
      await page.waitForTimeout(900);
      await page.screenshot({ path: path.join(output, variant + ".png") });
    }
    for (const variant of ["original", "roughness", "reflected", "reflected", "roughness", "original", "roughness", "original", "reflected"]) {
      await setMaterial(variant);
      await page.waitForTimeout(700);
      console.log(JSON.stringify({ variant, ...await measureResident(page) }));
    }
  } finally {
    await cabinet.evaluate(({ mesh, original, roughness, reflected, cube }) => {
      mesh.material = original;
      roughness.dispose();
      reflected.dispose();
      cube.dispose();
    });
    await cabinet.dispose();
  }
}

async function main() {
  const [candidate, output, repetitions = "3", lightmapBase, mode] = process.argv.slice(2);
  assert(candidate && output && (/^[1-9]\d*$/.test(repetitions) ||
    ["--reflexo", "--fps-fixo", "--publicado"].includes(repetitions)),
    "Uso: node bin/testar-iluminacao-racks.cjs RACKS.glb DIRETORIO [--reflexo | --fps-fixo | --publicado | REPETICOES [BASE_COM_MAPA.glb] [--isolar|--isolar-ao]]");
  assert(mode === undefined || (["--isolar", "--isolar-ao"].includes(mode) && lightmapBase),
    "O isolamento requer uma base com o mapa do piso.");
  const reference = process.env.XEPA_TEST_RACK_REFERENCE;
  const speeds = process.env.XEPA_TEST_RUN_ONLY === "1" ? [true] : [false, true];
  assert(repetitions !== "--fps-fixo" || reference, "--fps-fixo requer XEPA_TEST_RACK_REFERENCE.");
  const browser = await chromium.launch({
    executablePath: process.env.XEPA_TEST_CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    args: ["--use-angle=d3d11", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"]
  });
  let server;
  try {
    let lightmapUrl;
    if (lightmapBase) {
      const size = fs.statSync(lightmapBase).size;
      server = https.createServer({
        cert: fs.readFileSync(path.join(__dirname, "../files/xepa-local.cert.pem")),
        key: fs.readFileSync(path.join(__dirname, "../files/xepa-local.key.pem"))
      }, (request, response) => {
        if (request.url !== "/base.glb") {
          response.writeHead(404).end();
          return;
        }
        response.writeHead(200, {
          "Access-Control-Allow-Origin": "*",
          "Content-Type": "model/gltf-binary",
          "Content-Length": size
        });
        fs.createReadStream(lightmapBase).on("error", error => response.destroy(error)).pipe(response);
      });
      await new Promise((resolve, reject) => {
        server.once("error", reject);
        // This loopback origin is already allowed by the local Hubs CSP.
        server.listen(3000, "127.0.0.1", resolve);
      });
      lightmapUrl = "https://hubs.local:3000/base.glb";
    }
    if (repetitions === "--publicado") {
      await sample(browser, null, null, output, "publicado", false);
      return;
    }
    if (repetitions === "--reflexo") {
      await sample(browser, path.resolve(candidate), null, output, "reflexo-cdn", false, "reflection");
      return;
    }
    if (repetitions === "--fps-fixo") {
      const materialPair = { reference: readMaterialValues(reference), candidate: readMaterialValues(candidate) };
      await sample(browser, path.resolve(candidate), null, output, "fps-fixo", false, null, materialPair);
      return;
    }
    if (mode) {
      const map = mode === "--isolar-ao" ? "aoMap" : "lightMap";
      await sample(browser, path.resolve(candidate), lightmapUrl, output, "mapa-isolado", false, map);
      return;
    }
    for (let round = 0; round < Number(repetitions); round++) {
      for (const run of speeds) {
        for (const variant of round % 2 ? ["B", "A"] : ["A", "B"]) {
          const label = [round + 1, run ? "corrida" : "caminhada", variant].join("-");
          const useCandidate = variant === "B";
          const rackFile = useCandidate ? candidate : reference;
          await sample(browser, rackFile ? path.resolve(rackFile) : null,
            useCandidate ? lightmapUrl : null, output, label, run);
        }
      }
    }
  } finally {
    server?.close();
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
