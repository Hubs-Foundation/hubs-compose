# Uso das skills de gamedev na Xepa

**29 de novembro de 2026**

`awesome-gamedev-agent-skills-main/` é um snapshot íntegro do catálogo upstream (Apache-2.0). A Xepa não adota os motores desse catálogo. A decisão de uso fica neste arquivo, fora da árvore copiada, para sobreviver a uma troca do snapshot.

## Motor do projeto

Cliente Mozilla Hubs, A-Frame e o fork de three.js pinado no lockfile de `services/hubs` (documentado como r141). As skills de three.js do catálogo descrevem a r187. Servem como método e checklist. O código do cliente continua em `gltf-model-plus.js`, `zone-streaming.js` e no fork travado. A bancada Abyssal Garden e um ensaio futuro de atualização são os únicos lugares da r187.

## Skills em uso

- `threejs-gltf-loading`
- `threejs-materials-lighting`
- `threejs-scene-setup` — só na bancada isolada e num ensaio de atualização do Three.js
- `shader-programming`
- `performance-optimization` — o método de medir um gargalo; os profilers de Godot, Unity e Unreal ficam de fora
- `input-systems`, `camera-systems`, `game-feel` — skate e avatar
- `physics-tuning` — contato com rampa, quando essa etapa começar
- `level-design` — distâncias de pré-carga e percurso, quando a tarefa for essa
- `create-game-assets` — paleta e licenças, quando a tarefa for essa
- `game-ui-ux` — menu e placar em celular ou controle, quando a tarefa for essa
- `prototype-fast` — ensaio isolado, sem alterar a sala publicada

## Fora de uso

Godot, Unity, Unreal, Ebitengine, Phaser, PixiJS, Bevy, pygame, LÖVE, Defold e Roblox. Gêneros do catálogo (plataforma, roguelike, RPG, FPS, tower defense, cartas, visual novel, survival, puzzle). Publicação em Steam e itch, game jam, diálogo, save de jogo, IA de NPC e geração procedural de masmorra.

Phaser e PixiJS estão na mesma pasta `skills/web-engines/` que o three.js. Essa pasta permanece inteira.

## Ativação no agente

Se estas skills forem instaladas no Cursor, copiar só as da lista “Skills em uso” para `.cursor/skills/` ou `.agents/skills/`. Instalar o catálogo completo faz o agente listar dezenas de descrições e aumenta a chance de carregar o motor errado. O roteador upstream, sem um `package.json` com `three` na raiz deste repositório, não reconhece o Hubs e pode sugerir outro motor. Neste repositório a lista acima prevalece.

## Atualizar o snapshot

Substituir a pasta `awesome-gamedev-agent-skills-main/` por uma cópia nova. Manter este arquivo. Conferir se os nomes da lista “Skills em uso” ainda existem antes de apontar o agente para eles.
