# Xepa World — comparação da sala principal com o piloto publicado

**2026-11-22 · v6 do registro · piloto v4 · Horário de São Paulo**

Comparação entre a sala principal `jppNfDz`, cena `S2XJHr3`, e o piloto `nmSKpn8`, cena `XQLMReZ`. Ambas serviram o bundle `hub-a0267fb7c7b5b2d323ef.js`. Branch `experiment/graphics-hybrid-rendering`. Consulte o [v1](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v1.md) para a linha de base histórica e o [v5](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v5.md) para a identificação dos builds e arquivos publicados.

Chrome, Windows, GTX 650, buffer 1472 × 769, uma pessoa por sala. Doze passagens, três caminhadas e três corridas em cada sala, pelo mesmo trajeto em `x=344` até `z=166,5`. A sessão original rodou primeiro e a do piloto depois. FPS e P95 são medianas entre as três passagens por velocidade, no formato caminhada/corrida. P95 refere-se ao intervalo entre quadros. Não houve uma nova medição de RAM, VRAM, CPU ou GPU nesta rodada.

- **Portaria, z=130–138.** FPS 25,8/33,9 → 60,0/60,0. P95 133,4/100,1 → 16,8/16,8 ms. Aproximadamente 684 mil → 253 mil triângulos por quadro e 1.035 → 804 draw calls.
- **Segundo espaço, z=138–155.** FPS 28,5/35,5 → 59,6/57,4. P95 133,3/100,0 → 16,8/17,3 ms. Cerca de 606 mil → 185–213 mil triângulos e 1.026 → 800 draw calls.
- **Porta dos racks, z=155–160.** FPS 34,3/31,9 → 47,7/53,6. P95 117,0/100,0 → 50,1/33,4 ms. Aproximadamente 576–578 mil → 581–597 mil triângulos. A ativação devolveu a maior parte da carga visual.
- **Dentro dos racks, z=160–166,5.** FPS 38,4/36,8 → 49,8/57,1. P95 66,7/66,6 → 50,0/33,2 ms. Aproximadamente 490–491 mil → 518 mil triângulos. A corrida mais lenta do piloto ficou em 32,9 FPS no trecho, com um intervalo de 383 ms no P99 da sua janela. O ganho de FPS ali não pode ser atribuído a menos triângulos. As sessões e as visualizações variaram.
- **Download inicial da cena.** 160,35 MB no GLB original e 81,49 MB no piloto, redução de 49,2%. O controle monolítico compacto tinha 90,21 MB. Frente a esse controle, a separação por zonas adiou aproximadamente 8,73 MB, ou 9,7%. Visitando os três espaços, a soma dos GLBs do piloto fica em 90,23 MB.

Na medição histórica com câmera fixa, a soleira tinha 42,5 FPS e P95 de 66,6 ms, e os racks tinham 56,6 FPS e P95 de 17,2 ms. As janelas históricas fixas e as atuais em movimento têm condições diferentes. A comparação direta é a do percurso repetido acima. O ganho mais claro é antes da abertura dos racks, quando a geometria pesada ainda está oculta. A estabilidade após sua revelação continua sendo o principal ponto em aberto.
