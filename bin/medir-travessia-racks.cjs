const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require(process.env.XEPA_PLAYWRIGHT);

const room = "https://hubs.local:4000/nmSKpn8/xepa-piloto-data-center-v4";
const output = path.resolve(process.argv[2] || "docs/resultados/travessia-racks-2026-11-29.json");

function summarize(frames) {
  if (!frames.length) return null;
  const sorted = frames.slice().sort((a, b) => a - b);
  const elapsed = frames.reduce((total, frame) => total + frame, 0);
  return {
    fps: Number((1000 * frames.length / elapsed).toFixed(1)),
    frames: frames.length,
    p95: Number(sorted[Math.ceil(sorted.length * 0.95) - 1].toFixed(1)),
    p99: Number(sorted[Math.ceil(sorted.length * 0.99) - 1].toFixed(1))
  };
}

async function enter(page) {
  await page.goto(room, { waitUntil: "domcontentloaded", timeout: 90000 });
  await page.waitForFunction(() => document.querySelector("a-scene")?.systems.nav?.mesh, {}, { timeout: 180000 });
  const enterButton = page.getByRole("button", { name: /^(Entrar|Join Room|Enter Room)$/i });
  await enterButton.click();
  const accept = page.getByRole("button", { name: /^(Aceitar|Accept)$/i });
  if (await accept.isVisible().catch(() => false)) {
    await accept.click();
    await enterButton.click();
  }
  await page.waitForFunction(() => document.querySelector("a-scene").is("entered"), {}, { timeout: 60000 });
  const skipTour = page.getByRole("button", { name: /salta il tour|pular.*tour|skip.*tour/i });
  if (await skipTour.isVisible().catch(() => false)) await skipTour.click();
}

async function traverse(page, run) {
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
    const position = characterController.avatarPOV.object3D.getWorldPosition(new THREE.Vector3());
    return Math.abs(position.x - 344) < 1.5 && Math.abs(position.z - 127) < 0.8;
  }, {}, { timeout: 30000 });
  if (run) await page.keyboard.down("Shift");
  const pending = page.evaluate(() => new Promise(resolve => {
    const scene = document.querySelector("a-scene");
    const { avatarPOV } = scene.systems["hubs-systems"].characterController;
    const position = new THREE.Vector3();
    const samples = { approach: [], threshold: [], interior: [], revealZ: null, end: null };
    let previous;
    function collect(now) {
      const point = avatarPOV.object3D.getWorldPosition(position);
      const zones = scene.object3D.getObjectByName("xepa-zone-holder");
      if (samples.revealZ === null &&
          zones?.children.find(object => object.name === "xepa-zone-dc-sala-racks")?.visible) {
        samples.revealZ = Number(point.z.toFixed(2));
      }
      if (previous !== undefined && point.z >= 140) {
        const interval = now - previous;
        const zone = point.z < 155 ? "approach" : point.z < 160 ? "threshold" : "interior";
        samples[zone].push(interval);
      }
      previous = now;
      if (point.z >= 166.4) {
        const gl = scene.renderer.getContext();
        const debug = gl.getExtension("WEBGL_debug_renderer_info");
        samples.end = {
          x: Number(point.x.toFixed(2)),
          z: Number(point.z.toFixed(2)),
          calls: scene.renderer.info.render.calls,
          triangles: scene.renderer.info.render.triangles,
          renderer: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : null
        };
        resolve(samples);
      } else requestAnimationFrame(collect);
    }
    requestAnimationFrame(collect);
  }));
  await page.keyboard.down("w");
  try {
    return await Promise.race([
      pending,
      page.waitForTimeout(45000).then(async () => {
        const position = await page.evaluate(() => {
          const scene = document.querySelector("a-scene");
          return scene.systems["hubs-systems"].characterController.avatarPOV.object3D
            .getWorldPosition(new THREE.Vector3()).toArray();
        });
        throw new Error(`Travessia parou em ${position.join(", ")}.`);
      })
    ]);
  } finally {
    await page.keyboard.up("w");
    if (run) await page.keyboard.up("Shift");
  }
}

async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.XEPA_TEST_CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: true,
    args: ["--use-angle=d3d11", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"]
  });
  const runs = [];
  try {
    for (let round = 1; round <= 3; round++) {
      for (const run of [false, true]) {
        const context = await browser.newContext({
          ignoreHTTPSErrors: true,
          viewport: { width: 1472, height: 769 }
        });
        const page = await context.newPage();
        const label = `${round}-${run ? "corrida" : "caminhada"}`;
        console.error(`Abrindo ${label}`);
        try {
          await enter(page);
          const samples = await traverse(page, run);
          const bundle = await page.evaluate(() =>
            Array.from(document.scripts, script => script.src).find(src => /\/hub-[a-f0-9]+\.js$/i.test(src)) || null);
          const row = {
            label,
            approach: summarize(samples.approach),
            threshold: summarize(samples.threshold),
            interior: summarize(samples.interior),
            revealZ: samples.revealZ,
            end: samples.end,
            bundle
          };
          runs.push(row);
          console.log(JSON.stringify(row));
        } finally {
          await context.close();
        }
      }
    }
  } finally {
    await browser.close();
  }
  fs.mkdirSync(path.dirname(output), { recursive: true });
  fs.writeFileSync(output, JSON.stringify({ room, runs }, null, 2));
  console.error(output);
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
