# Jolt nos contatos do skate

**1 de dezembro de 2026**

O candidato `?xepaSkate=jolt` monta um mundo estático local a partir das malhas da pista, rampas, muros e navegação. Durante a montaria, as consultas de contato do skate usam o Jolt. O integrador existente aplica aceleração, controle de direção, gravidade e regras de manobra aos contatos retornados. Ao desmontar, a sessão libera os colisores locais e o avatar retorna à locomoção normal do Hubs. A build local compilou com webpack.

O teste de contato por WASM local passou para piso, rampa, muro, face traseira e três ciclos de construção e descarte. Na sala `SqDQEUc`, cena `964kMxm`, o runner chegou ao ponto de montar e encontrou a malha de navegação. As malhas nomeadas de pista e rampas estavam ausentes. As salas `mGXpv4X` e `jppNfDz` tinham pista, rampas e muros. Em ambas, o navegador recebeu o WASM do cliente local, montou com Jolt, registrou o início do ollie e desmontou com Escape.

O cenário `skate-na-sala` do [serviço de ensaios](../SERVICO-ENSAIOS-FISICA-XEPA.md) usa o controle de montaria e os atalhos normais na pista, com ordem intercalada entre contato Three.js e Jolt. As capturas desse runner usam intervalos de quadros e poses do navegador, separadas das capturas do profiler autenticado.

## Três repetições por condição

Sala `mGXpv4X`, cena `xEqvQ4C`, build `hub-0c363b0b8fb6ce478a37`, Windows, Chrome headless 158.0.8127.37, GTX 650 via ANGLE/D3D11, buffer 1280 × 720, direto. Dois navegadores de teste com perfis descartáveis, um por condição, permaneceram conectados durante o A/B. A primeira montagem de cada variante é fria no perfil. As seguintes foram precedidas por desmonte, saída da zona e volta ao ponto inicial `(-116; 0,57; 28)`. As janelas de quadro começaram após a montagem. O alvo exploratório é 16,67 ms a 60 FPS.

O protocolo usou impulso curto, impulso sustentado com W+Shift, ré, curva, ollie e shove-it, seguido de Escape. O skate acelera com W sustentado e não tem multiplicador próprio para Shift. Nas seis janelas, o runner percorreu de 17,4 a 19,6 m acumulados no plano e observou dois eventos de salto e dois resultados de manobra.

- **Referência Three.js.** Montagem em 249 / 308 / 299 ms. P95 de quadro 16,8 / 33,4 / 33,4 ms. P99 33,4 / 33,6 / 50,0 ms. Ollie 63 / 62 / 62 e shove-it 96 / 97 / 97.
- **Jolt com malha recortada.** Montagem em 1.205 / 285 / 255 ms. P95 33,4 / 33,4 / 33,4 ms. P99 116,6 / 33,5 / 49,9 ms. Ollie 63 / 63 / 64 e shove-it 96 / 97 / 97.

A primeira montagem com Jolt caiu de 7,8 s para 1,2 s entre o ensaio inicial e o que recortou a malha de navegação à área da pista. A diferença inclui a variabilidade de inicialização do navegador. As duas montagens seguintes ficaram próximas da referência. A primeira janela com Jolt teve P99 maior e as seguintes ficaram próximas da referência. A evidência sustenta o modo experimental com paridade inicial das duas manobras. Sustentar promoção exige investigar a primeira janela, cadastrar o trajeto de rampa e pico, repetir em mobile e salvar as capturas autenticadas. O runner não tinha sessão no Admin, portanto a persistência dessa rodada no painel está pendente. [Série recortada](skate-jolt-2026-12-01.json) · [Série inicial](skate-jolt-sem-recorte-2026-12-01.json) · [Admin da sala](https://hubs.local:4000/admin#/performance?room=mGXpv4X)
