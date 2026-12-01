# Caixas contra uma superfície da sala

**1 de dezembro de 2026 · Ensaio exploratório**

Sala `mGXpv4X`, cena `xEqvQ4C`, Chrome headless no Windows. O runner sondou a malha navegável e uma superfície plana visível. Encontrou a malha `ORIG__Vidro` perto da Galeria Objectos, em `(-109,30; 1,02; 0)`. Usou sondas laterais e em duas alturas para ajustar um colisor plano e aproximar o piso. Os motores receberam a mesma geometria de contato simplificada. As caixas foram instanciadas em coordenadas da cena, com teste de profundidade, e o renderizador do Hubs usou uma câmera de ensaio voltada à parede. O cenário e o lobby continuaram renderizando.

Cada rodada criou 50 caixas em dez pilhas de cinco. Ao passo 24, o Worker aplicou o mesmo impulso de 12 unidades à caixa de baixo de cada pilha na direção da parede. O runner acompanhou as 150 poses, conferiu o enquadramento, mediu a distância da superfície da caixa à parede, observou eventuais quedas abaixo do piso e removeu o lote. Três repetições por motor, com ordem alternada. O orçamento a 60 FPS é 16,67 ms. Ammo e Jolt foram executados em Workers locais. O empurrão foi comandado pelo runner e a bancada não incluía participação do avatar na física ou replicação em rede.

Uma tentativa de calibração com impulso 7, descartada da série medida, aproximou o Ammo da parede, enquanto o Jolt ainda ficou a cerca de 1,8 unidade local. Uma tentativa com impulso 16 aumentou a penetração transitória no Ammo. O protocolo final conserva os resultados de contato como métricas comparáveis por motor.

## Resultados

Build `hub-0c363b0b8fb6ce478a37`, Chrome headless no Windows, GTX 650 via ANGLE/D3D11 e render direto em 1280 × 624. Câmera de teste em aproximadamente `(-114,30; 3,32; 0)`, olhando para `(-109,30; 1,72; 0)`. A sala indicava um participante no lobby. O navegador iniciou com perfil novo e a mesma sala permaneceu aberta nas seis rodadas.

- **Contato.** As 50 caixas ficaram no enquadramento em todas as rodadas. As caixas chegaram ao limiar de contato no passo 37 no Ammo e 39 no Jolt. A penetração máxima estimada pelo volume orientado, convertida à escala de exibição, foi 3,5 cm no Ammo e 2,3 cm no Jolt. Nenhum ciclo terminou com caixas abaixo do limiar de queda.
- **Quadro durante movimento.** O Ammo registrou 60,0 / 60,0 / 59,7 FPS e P95 de 16,8 / 16,8 / 16,8 ms. O Jolt registrou 58,4 / 59,7 / 60,0 FPS e P95 de 16,8 / 16,8 / 16,7 ms. O P99 do Ammo foi 16,8 ms nas três rodadas. O Jolt teve 33,3 / 16,9 / 16,8 ms.
- **Remoção.** Ammo 0,8 / 0,5 / 0,5 ms e Jolt 0,3 / 0,3 / 0,4 ms. A diferença de descarte é menor que na bancada de 500 caixas. [Ensaio anterior](objetos-renderizados-2026-12-01.md)

O ensaio suporta contato com a parede aproximada sob o impulso do protocolo. A calibração de impulso menor evidencia uma diferença de resposta que precisa ser examinada antes de declarar paridade com um empurrão de avatar. O pico da primeira rodada Jolt também exige mais repetições antes de atribuí-lo ao motor. A física da sala continua no Hubs. A sincronização multiplayer, o empurrão por controle do avatar e a malha completa de colisão da cena ficaram fora do recorte.

As seis séries de intervalo de quadro foram importadas e conferidas no Admin, no perfil desktop, direto, 1280 × 624, entre 17:55:22 e 17:55:25. As linhas têm 209 a 238 intervalos válidos. O Admin agrega a janela completa. Os P95 e P99 acima usam somente a fase de movimento, e as métricas de contato permanecem no JSON. [Histórico da sala](https://hubs.local:4000/admin#/performance?room=mGXpv4X) · [Série bruta](objetos-no-cenario-2026-12-01.json)
