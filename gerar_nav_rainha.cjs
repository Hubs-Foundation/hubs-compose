const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

async function main() {
  const [moduleDir, input, output] = process.argv.slice(2);
  const code = fs.readFileSync(path.join(moduleDir, "recast.js"), "utf8")
    .replace("export default Module;", "module.exports = Module;");
  const mod = { exports: {} };
  vm.runInNewContext(code, {
    module: mod, require, __dirname: moduleDir, process, console, WebAssembly,
    TextDecoder, TextEncoder, Uint8Array, Uint16Array, Uint32Array, Int8Array,
    Int16Array, Int32Array, Float32Array, Float64Array, ArrayBuffer, Math,
    Promise, setTimeout, clearTimeout,
  });
  const recast = mod.exports({ wasmBinary: fs.readFileSync(path.join(moduleDir, "recast.wasm")) });
  await recast.ready;
  const { verts, faces } = JSON.parse(fs.readFileSync(input, "utf8"));
  if (!recast.loadArray(new Float32Array(verts), new Int32Array(faces))) {
    throw new Error("Recast could not load the Rainha da Paz surfaces");
  }
  const settings = {
    cellSize: 0.25, cellHeight: 0.05, agentHeight: 1.7, agentRadius: 0.3,
    agentMaxClimb: 0.28, agentMaxSlope: 45, regionMinSize: 1, regionMergeSize: 20,
    edgeMaxLen: 12, edgeMaxError: 0.5, vertsPerPoly: 3, detailSampleDist: 2,
    detailSampleMaxError: 0.2,
  };
  const status = recast.build(...Object.values(settings));
  if (status !== 0) throw new Error("Recast build failed with status " + status);
  const meshes = recast.getMeshes();
  const positions = Array.from(recast.getVerts());
  const triangles = recast.getTris();
  const indices = [];
  for (let i = 0; i < meshes.length; i += 4) {
    for (let j = 0; j < meshes[i + 3]; j++) {
      const offset = (meshes[i + 2] + j) * 4;
      for (let vertex = 0; vertex < 3; vertex++) {
        indices.push(meshes[i] + triangles[offset + vertex]);
      }
    }
  }
  fs.writeFileSync(output, JSON.stringify({ verts: positions, indices }));
  recast.freeNavMesh();
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
