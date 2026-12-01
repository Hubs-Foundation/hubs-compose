# Fluidez da escultura nas duas vistas da Gallery

Ensaio exploratório em 30/11/2026 na [sala mGXpv4X](https://hubs.local:4000/mGXpv4X/xepa-piloto-de-entrada-e-passeio), cena `4uaXfWc`, modelo `e0f9d5c1-9e3d-44f6-9390-6fc1eec197ed`, SHA-256 `c86602f0de224102b9bf402e9b7fdb6c017056569ba25413897c20663824b5c1`. Cliente atual com o código de perfil e pontuação de skate, bundle instrumentado `hub-ea9bf9f62cfd57c3fa8f.js`. Windows, Chrome 158 integrado ao Codex, GTX 650 via ANGLE/D3D11, buffer anunciado de 1332 × 805 em todas as janelas, lobby com um participante indicado, sem XR. Captura em regime residente após a carga. O caminho direto/HDR e os tempos exclusivos de GPU e CPU não foram instrumentados.

Câmeras fixas em (−7,5; 2,15; 64,5) para a vista 1 e (7,7; 2,15; 71,9) para a vista 2, mirando (0,108; 2,25; 68,20). São aproximações dos enquadramentos das capturas. Ordem 1–2–2–1–1–2, com 3 s de estabilização e aproximadamente 6 s por janela. Todos os quadros passaram pelo filtro de posição da câmera. O alvo de 60 FPS corresponde a 16,7 ms por quadro. As contagens de draw calls e triângulos são medianas por janela. Os tempos são intervalos de `requestAnimationFrame`.

1. Vista 1, 132 quadros. P50/P95/P99 de 33,3/66,8/150 ms. 1.445 draw calls e 908.880 triângulos.
2. Vista 2, 155 quadros. P50/P95/P99 de 33,2/50,0/550,1 ms. 1.020 draw calls e 189.635 triângulos.
3. Vista 2, 152 quadros. P50/P95/P99 de 33,2/66,6/500 ms. 1.020 draw calls e 189.639 triângulos.
4. Vista 1, 7 quadros. P50/P95/P99 de 1.000/1.016,7/1.016,7 ms. 1.445 draw calls e 908.976 triângulos. Excluída da comparação de fluidez pela cadência de aproximadamente 1 Hz.
5. Vista 1, 6 quadros. P50/P95/P99 de 1.000/1.000,1/1.000,1 ms. 1.445 draw calls e 908.496 triângulos. Excluída da comparação de fluidez pela cadência de aproximadamente 1 Hz.
6. Vista 2, 166 quadros. P50/P95/P99 de 33,4/50,1/66,7 ms. 1.020 draw calls e 189.639 triângulos.

A vista 1 submeteu cerca de 4,8 vezes mais triângulos e 42% mais chamadas. A diferença de carga persistiu com câmeras paradas. A única janela aproveitável da vista 1 teve P95 de 66,8 ms, contra mediana de 50,1 ms das três janelas da vista 2. A vista 2 também teve picos de P99. A cadência de 1 Hz em duas janelas e a variabilidade dos picos impedem concluir uma diferença repetível de fluidez ou atribuí-la a um edifício. O ensaio não compara builds anteriores com a atual e não aciona manobras nem salvamento de pontos. O ensaio seguinte pode ocultar os grupos do fundo um por vez mantendo a vista 1 e a escultura ativa.

As janelas válidas foram persistidas como resumos documentados no [histórico da sala no Admin](https://hubs.local:4000/admin#/performance?room=mGXpv4X), IDs 83 a 86, confirmados por leitura da tabela de capturas. A instrumentação temporária foi retirada do cliente.
