# Movimento na sala Laboratório Jolt FPS

**1 de dezembro de 2026 · Capturas exploratórias**

Sala `SqDQEUc`, cena `964kMxm`, build `hub-b944de6eae9ebbd8c7cd`, navegador integrado no Windows, desktop direto e buffer de 1332 × 901. A interface mostrava dois participantes. Os testes começaram após entrar com avatar, com a cena já carregada. A GPU específica e a posição do avatar não foram registradas nesta sessão. Foi usada uma captura por padrão de comandos, com orçamento de 16,67 ms por quadro.

As três capturas foram salvas no experimento 16 e reabertas no histórico da sala. Todas registraram média de 16,67 ms, mediana de 16,7 ms e P95 e P99 de 16,8 ms. Os horários abaixo são os exibidos pelo Admin.

- **13:21:39, caminhada.** W e S por 3,5 s cada. 877 intervalos válidos em 878 amostras.
- **13:21:54, corrida.** Shift+W e Shift+S por 3,4 s cada. 432 intervalos válidos em 433 amostras.
- **13:22:01, mudanças de direção.** W, A, W, D, S, A, S, D por cerca de 0,95 s cada. 491 intervalos válidos em 492 amostras.

As capturas de quadro são a referência do Hubs com Ammo. O caminho percorrido e as colisões do avatar não foram instrumentados. [Histórico confirmado no Admin](https://hubs.local:4000/admin#/performance?room=SqDQEUc)

## Jolt local no navegador

O WASM inicializou a partir dos arquivos locais. O ensaio no navegador integrado, Chrome 158, repetiu as 54 execuções e gerou 9.720 amostras. A matriz cobre 0 a 500 caixas, com corpos ativos ou adormecidos, colisão com o piso e buffers de posição e rotação. O laboratório serve os dois motores pelo loopback.

Com 500 caixas ativas, o P95 do passo físico por rodada foi 2,3 / 2,4 / 2,3 ms no Ammo e 2,7 / 2,4 / 2,3 ms no Jolt. O P95 da ida e volta foi 2,8 / 2,7 / 2,8 ms no Ammo e 3,5 / 2,9 / 2,6 ms no Jolt. Nesta rodada, a latência do Worker variou e o Jolt não apresentou ganho consistente. O A/B que troca o motor da sala segue pendente. [Amostras do laboratório](jolt-worker-iab-2026-12-01.json)
