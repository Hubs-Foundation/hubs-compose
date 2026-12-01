# Física híbrida da Xepa

## Onde cada implementação atua

- **Física geral do Hubs.** Ammo.js, baseado no Bullet, continua no Worker de `three-ammo` para corpos rígidos, eventos de contato e restrições das salas.
- **Locomoção a pé.** O avatar usa a malha de navegação e os bloqueadores da cena do Hubs.
- **Skate desktop.** Jolt Physics.js 1.1.2 calcula os contatos de piso, rodas, rampas e muros durante a montaria. As regras de impulso, gravidade, manobras e pontuação continuam no skate. O cliente carrega o WASM local perto da pista e descarta o mundo de contato ao desmontar. Se o WASM falhar ou exceder a espera de 1,5 s após o clique, a montaria usa as consultas de contato do Three.js. Use `?xepaSkate=three` para reproduzir essa referência. [Validação da adoção](resultados/skate-jolt-padrao-2026-12-01.md)
- **OmniCloud.** A cena usa a física geral do Hubs. A portaria pode reaproveitar por seis segundos o pacote visual já decodificado após uma saída curta. A otimização está no carregador visual. Use `?xepaOmniReuse=0` para reproduzir o descarte imediato. [Ensaio da portaria](resultados/omni-reentrada-2026-12-01.md)

## Casos validados para futuras integrações

- **Descarte de objetos temporários em lote.** Em sala renderizando 500 caixas locais, o Jolt descartou o lote em 0,6–1,5 ms e o Ammo em 1,8–7,6 ms, com ambos perto de 60 FPS. É um bom candidato para efeitos, peças descartáveis e estações locais com muita criação e remoção. A resposta a impulsos menores diferiu no ensaio de 50 caixas junto à parede. Interação com avatar, autoridade e sincronização multiplayer exigem validação para objetos compartilhados. [Objetos renderizados](resultados/objetos-renderizados-2026-12-01.md) · [Contato no cenário](resultados/objetos-no-cenario-2026-12-01.md)
- **Consultas de contato de uma experiência independente.** O skate mostrou que um mundo local de colisores pode fornecer contatos sem mudar o Worker principal. Ollie, shove-it e retorno ao Three.js foram verificados. Manobras no pico da rampa e dispositivos móveis seguem como recortes próprios. [Skate](resultados/skate-jolt-padrao-2026-12-01.md)
- **Colisores estáticos carregados por grupos.** Em bancada, um mundo Jolt compartilhado reduziu o pico observado do alocador WASM de cerca de 58 para 19,5 MiB, frente a três mundos separados. Preparar os colisores em lotes preservou o contato em ambos os lados da transição. Esses resultados embasam um protótipo quando houver grupos físicos reais para ativar por zona. O streaming visual atual da OmniCloud manteve a contagem de corpos do Hubs estável nas travessias. [Mundo compartilhado](resultados/colisores-por-zona-2026-12-01.md) · [Preparação em lotes](resultados/colisores-em-lotes-2026-12-01.md)

Para aprovar um novo uso, compare na mesma cena o comportamento dos contatos, o custo de integração e P95/P99 de quadro. O catálogo mantém referência, comandos e evidências de cada ensaio. [Plano de adoção](PLANO-ADOCAO-HIBRIDA-JOLT-XEPA.md) · [Serviço de ensaios](SERVICO-ENSAIOS-FISICA-XEPA.md)
