# Jolt como padrão dos contatos do skate

**1 de dezembro de 2026**

Na branch `codex/experimento-jolt-fps`, a sessão de skate tenta carregar o runtime Jolt servido pelo cliente ao preparar a pista. A montagem cria os colisores locais, e o desmonte os libera. O caminho Three.js é acionado por `?xepaSkate=three` ou quando a preparação do runtime falha ou supera o limite de espera. Este ciclo mantém o controlador e as regras do skate, além da física geral do Hubs.

O teste isolado de piso, rampa, muro, face traseira e descarte do mundo passou. A suíte unitária do cliente passou no contêiner local.

## Ensaio na sala

Sala `mGXpv4X`, cena `xEqvQ4C`, build `hub-bc67c1d2e3a3982d8380`. Chrome headless 158.0.8127.37 em Windows, GTX 650 via ANGLE/D3D11, render direto em 1280 × 720. Dois contextos descartáveis permaneceram na sala durante o A/B. Primeiro clique por variante com perfil novo e montagens seguintes após sair e voltar à área da pista. O protocolo usou a mesma posição inicial `(-116; 0,57; 28)` e a sequência de impulso curto e sustentado, curva, ré, ollie, shove-it, pouso e desmonte já usada no [ensaio anterior](skate-jolt-2026-12-01.md). As janelas de quadro começam após montar, com orçamento de 16,67 ms a 60 FPS.

- **Jolt padrão, sem parâmetro.** Montagem em 720 / 247 / 259 ms. P95 de quadro 33,4 ms nas três janelas. P99 50,0 / 33,5 / 50,1 ms. Ollie 63 / 64 / 63 e shove-it 97 / 96 / 96.
- **Three.js forçado pela URL.** Montagem em 325 / 252 / 267 ms. P95 16,8 / 33,4 / 33,4 ms. P99 33,4 / 33,5 / 33,4 ms. Ollie 63 / 64 / 63 e shove-it 97 / 97 / 97.
- **WASM bloqueado com a URL padrão.** A montagem usou Three.js em 279 ms e concluiu ollie 62 e shove-it 96. O runner verificou a requisição bloqueada. Essa rodada serve para validação funcional do retorno automático.

As notas permaneceram próximas. A primeira montagem com Jolt foi de 720 ms nesta série, frente a 1,2 s no ensaio anterior com outra build. A comparação entre sessões é indicativa. O tempo de quadro no Jolt ainda teve duas janelas com P99 próximo de 50 ms. A adoção ocorre na branch e no ambiente local desktop. Rampas, pico e mobile seguem como verificações para ampliar o rollout.

As seis janelas A/B foram importadas e conferidas no Admin, perfil desktop, direto, 1280 × 720, entre 18:04:04 e 18:04:25. As séries têm de 198 a 248 intervalos. CPU e GPU exclusivas não foram coletadas. [Histórico no Admin](https://hubs.local:4000/admin#/performance?room=mGXpv4X) · [Amostras do A/B](skate-jolt-padrao-2026-12-01.json) · [Teste de retorno](skate-jolt-fallback-2026-12-01.json)
