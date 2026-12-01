# Travessia dos racks em 29 de novembro de 2026

Sala [Xepa - Piloto Data Center v4](https://hubs.local:4000/nmSKpn8/xepa-piloto-data-center-v4), sem `?xepaPulse`. Chrome headless, ANGLE/D3D11, viewport 1472 × 769. O renderer foi a GeForce GTX 650. O bundle foi `hub-54c2113b0c4d0afb4e59.js`. Três caminhadas e três corridas, de `x=344, z=127` até `z≥166,4`. Cada p95 é a mediana das três passagens, no formato caminhada/corrida.

| Trecho | p95 (ms) | p99 (ms) |
| --- | ---: | ---: |
| Aproximação, `z` 140–155 | 33,4 / 16,8 | 50,1 / 33,4 |
| Soleira, `z` 155–160 | 50,1 / 33,3 | 133,3 / 33,4 |
| Interior, `z` 160–166,4 | 50,0 / 17,1 | 100,0 / 33,5 |

No interior havia cerca de 933 draw calls e 452 mil triângulos. Os racks apareceram entre `z=155,01` e `z=157,53`. Uma caminhada e a terceira corrida ficaram em 50 ms de p95 no interior; a segunda caminhada e as duas primeiras corridas ficaram em 16,8–17,1 ms. A oscilação é da mesma ordem das rodadas de 27 de novembro, quando o interior tinha ficado em 33,4/33,4 ms depois da atualização das telas a 1 Hz.

Esta passagem não produz um GLB novo. O p95 não melhorou de forma repetível em relação à referência, e a pista de 923 mil triângulos não está nesta sala. Os números brutos estão em [travessia-racks-2026-11-29.json](travessia-racks-2026-11-29.json).
