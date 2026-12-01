import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const suites = {
  "skate-contatos": { script: "services/hubs/scripts/test-xepa-skate-jolt.mjs", description: "Valida o WASM local, piso, rampa, muro e remontagem." },
  "skate-na-sala": { script: "bin/medir-skate-jolt.mjs", description: "Compara montagem e comandos do skate em uma sala da Xepa." },
  "colisores-por-zona": { script: "services/hubs/scripts/measure-xepa-zone-colliders.mjs", description: "Compara colisores residentes e ativação por zona no Jolt." },
  "colisores-em-lotes": {
    script: "services/hubs/scripts/measure-xepa-zone-colliders.mjs",
    env: { XEPA_ZONE_STAGING: "1" },
    description: "Compara ativação imediata e antecipação em lotes no mesmo mundo Jolt."
  },
  "transicoes-reais": { script: "bin/medir-transicoes-fisica-xepa.mjs", description: "Mede o streaming atual em passagens na OmniCloud e Gallery." },
  "omni-reentrada": {
    script: "bin/medir-transicoes-fisica-xepa.mjs",
    env: { XEPA_OMNI_REENTRY: "1" },
    description: "Compara reutilização temporária e recarga da portaria da OmniCloud."
  },
  "corpos-rigidos": { script: "services/hubs/scripts/jolt-lab/serve.mjs", description: "Abre o comparador Ammo e Jolt no navegador." },
  "objetos-renderizados": { script: "bin/medir-objetos-renderizados-xepa.mjs", description: "Compara criação, simulação e remoção de caixas visíveis em uma sala." },
  "objetos-no-cenario": {
    script: "bin/medir-objetos-renderizados-xepa.mjs",
    env: { XEPA_OBJECT_ARENA: "1" },
    description: "Compara empurrão e contato de 50 caixas junto a uma parede da cena."
  },
  "carga-na-sala": {
    script: "bin/medir-carga-jolt-lobby.mjs",
    env: { XEPA_JOLT_ROUTES: "1" },
    description: "Mede carga concorrente na OmniCloud, Gallery e pista."
  }
};

const [name, ...args] = process.argv.slice(2);
const suite = Object.hasOwn(suites, name) ? suites[name] : undefined;
if (!suite) {
  console.log("Uso: node bin/testar-fisica-xepa.mjs <cenário> [argumentos do cenário]");
  for (const [id, scenario] of Object.entries(suites)) console.log(`  ${id}  ${scenario.description}`);
  process.exitCode = name ? 1 : 0;
} else {
  const child = spawn(process.execPath, [suite.script, ...args], {
    cwd: root,
    env: { ...process.env, ...suite.env },
    stdio: "inherit"
  });
  child.on("error", error => {
    console.error(error.message);
    process.exitCode = 1;
  });
  child.on("exit", code => { process.exitCode = code ?? 1; });
}
