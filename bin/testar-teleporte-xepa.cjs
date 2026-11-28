const assert = require("node:assert/strict");
const { chromium } = require("../../assets/data_center/preview/node_modules/playwright-core");

const room = process.env.XEPA_TEST_ROOM || "https://hubs.local:4000/jppNfDz/teste-cidade";
const routes = [
  ["OmniCloud", 344, 134],
  ["Festival", 371, 96],
  ["Rainha da Paz", 160, -41],
  ["Galeria Objectos", -108, 74],
  ["Xepa Gallery", 0, 85]
];
const sceneReady = () => Boolean(document.querySelector("a-scene")?.systems.nav?.mesh);
const moveTo = (page, coordinates) =>
  page.evaluate(([x, y, z]) => {
    const controller = document.querySelector("a-scene").systems["hubs-systems"].characterController;
    controller.enqueueWaypointTravelTo(new THREE.Matrix4().makeRotationY(Math.PI).setPosition(x, y, z), true, {
      snapToNavMesh: true,
      willMaintainInitialOrientation: false,
      willDisableTeleporting: false,
      willDisableMotion: false
    });
  }, coordinates);

async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.XEPA_TEST_CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    args: ["--enable-unsafe-swiftshader", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"]
  });
  try {
    const page = await browser.newPage({ ignoreHTTPSErrors: true });
    page.on("pageerror", error => console.error(error.message));
    page.on("console", message => {
      if (message.text().startsWith("[Xepa]")) console.log(message.text());
    });
    await page.goto(room, { waitUntil: "domcontentloaded", timeout: 60000 });
    await page.waitForFunction(sceneReady, {}, { timeout: 120000 });
    await page.locator(".xepa-teleport").waitFor({ state: "attached", timeout: 30000 });
    assert.equal(await page.evaluate(() => {
      const group = document.querySelector("a-scene").object3D.getObjectByName("Estações de teletransporte Xepa");
      return group.children.length;
    }), 5);

    const enter = page.getByRole("button", { name: "Entrar", exact: true });
    await enter.click();
    await page.getByRole("button", { name: "Aceitar", exact: true }).click();
    await enter.click();
    await page.waitForFunction(() => document.querySelector("a-scene").is("entered"), {}, { timeout: 45000 });

    const skipTour = page.getByRole("button", { name: /salta il tour|pular.*tour|skip.*tour/i });
    if (await skipTour.isVisible()) await skipTour.click();

    // Seed the first location through Hubs. All subsequent travels use the menu.
    if (process.env.XEPA_TEST_STATION_SCREENSHOT) {
      await moveTo(page, [-2.5, 0.5, 87.8]);
      await page.getByRole("button", { name: "Teletransporte · Xepa Gallery", exact: true }).waitFor();
      await page.screenshot({ path: process.env.XEPA_TEST_STATION_SCREENSHOT });
    }
    await moveTo(page, [0, 0.57, 85]);
    const dialog = page.getByRole("dialog", { name: "Para onde você quer ir?" });
    let origin = "Xepa Gallery";
    for (const [destination, x, z] of routes) {
      const trigger = page.getByRole("button", { name: "Teletransporte · " + origin, exact: true });
      await trigger.click();
      assert.equal(await dialog.getByRole("button").count(), 5);
      assert.equal(await dialog.getByRole("button", { name: origin, exact: true }).count(), 0);
      if (origin === "Xepa Gallery") {
        await page.keyboard.press("Escape");
        await dialog.waitFor({ state: "hidden" });
        await trigger.click();
        if (process.env.XEPA_TEST_SCREENSHOT) await page.screenshot({ path: process.env.XEPA_TEST_SCREENSHOT });
      }
      await dialog.getByRole("button", { name: destination, exact: true }).click();
      await page.waitForFunction(([x, z]) => {
        const controller = document.querySelector("a-scene").systems["hubs-systems"].characterController;
        const pos = controller.avatarPOV.object3D.getWorldPosition(new THREE.Vector3());
        return Math.hypot(pos.x - x, pos.z - z) < 0.5;
      }, [x, z], { timeout: 15000 });
      console.log(origin + " → " + destination);
      origin = destination;
    }

    await moveTo(page, [0, 0.25, 102]);
    await page.getByRole("button", { name: /Teletransporte ·/ }).waitFor({ state: "hidden" });
    console.log("Cinco totens, menu, Escape e proximidade verificados.");
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
