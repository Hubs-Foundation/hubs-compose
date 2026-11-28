# Xepa World — Data Center por espaços internos

**2026-11-22 · v2 · Horário de São Paulo**

Complementa o [relatório v1](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v1.md). Este ensaio trata de três espaços do mesmo edifício e mantém o percurso na mesma sala Hubs. A versão publicada permaneceu `S2XJHr3`.

## Identificação

- **Composição** em `ambientes/hubs`, branch `experiment/graphics-hybrid-rendering`, HEAD `a745f82d7a56cdfc79336f60a6d7b270d81e0e74`.
- **Cliente** em `ambientes/hubs/services/hubs`, `hubs@0.0.1`, branch `experiment/graphics-hybrid-rendering`, HEAD `12406884e587cf246d25c132ef43a9407363d3a0`. A lógica testada inclui alterações locais em [zone-streaming.js](../services/hubs/src/utils/zone-streaming.js), injetadas no bundle da sessão de teste.
- **Cena de origem** `S2XJHr3`, sala `jppNfDz`, GLB `0a70dbb7-0bf8-41a6-8f3e-d5ad36c06270.glb`, SHA-256 `851bb2f2aceb97186b7a8d5c590f79d733cbe23cbceceab91d35f5e013b17c8d`.
- **Bancada** Windows, Chrome, GeForce GTX 650 com ANGLE/D3D11, buffer 1472 × 769, um participante. Teste com `W` ou `Shift+W` para entrar e `S` para retornar, a partir de `(344; 0,15; 127)` até `z≥165,7` e de volta a `z≤128,4`. FPS e P95 foram medidos com `requestAnimationFrame`, e os triângulos com `renderer.info`. As portas eram painéis inseridos apenas na sessão de teste.

## Alterações

O [exportador](../../assets/integracao_omnicloud_3_2_7/exportar_piloto_porta_dc.py) usa `--progressive` para separar 45 nós estáticos em três GLBs. A portaria tem 3 nós e 23.568 bytes, o segundo espaço tem 2 nós e 21.872 bytes e os racks têm 40 nós e 5.879.812 bytes. A base caiu de **90.212.816 para 84.295.208 bytes**, cerca de **6,6%** a menos no arquivo inicial. Com os três pacotes, o total é 90.220.460 bytes. Foram verificados os buffers de geometria em 1.728 nós, incluindo a navmesh e as malhas transferidas.

Os novos campos `afterReveal` e `keepVisible` ligam o início da carga à revelação do espaço anterior e mantêm um espaço revelado visível durante a visita. O protótipo dispara a portaria em `z≥130`, revela a portaria em `z≥138`, revela o segundo espaço em `z≥147` e os racks em `z≥155`. Os três pacotes usam o mesmo limite de retenção frontal em `z=129`. É um limite provisório do trajeto central, ainda sem ligação com a malha ou o plano físico da grade. O exportador conserva o modo anterior de um pacote de racks.

SHA-256 dos arquivos medidos:

- Base `d0a93a3f64edc312d8874d113853462eba995e7a0d076ce54c67b0792dcdd310`
- Controle `6d51546a87ef9a47a11b2c2448fff43eb7c08b442ce8730dd818bf1d491a930d`
- Portaria `f78194fb359d135d1902efb26b73bbb9a18aee709538b8e953f8c8e0393ae581`
- Segundo espaço `3e4c7ae64c93363b55d80bae74f8052f7ac225819da0938b617dd89b36395952`
- Racks `4425676f88d5cfc465a19d262445e398f3c3194fcec7df38c02345d6a6272504`

## Resultados

Quatro passagens no controle, duas por velocidade. Quatro no piloto, uma por velocidade com resposta local e uma com 900 ms adicionais **por pacote**. Os FPS abaixo são médias das janelas de percurso de cada passagem. A amostra sem atraso no piloto tem uma passagem por velocidade.

- **Sequência e retorno.** As quatro passagens do piloto solicitaram portaria → segundo espaço → racks, com zero solicitações no lobby. As portas simuladas permaneceram abertas e os três pacotes visíveis na volta até o limite frontal. Depois de sair, o Hubs descarregou os três pacotes. Um teste isolado do carregador confirmou que a reentrada reinicia pela portaria.
- **Aproximação e vestíbulo.** A faixa de triângulos por quadro caiu de 684 mil para 338 mil antes da portaria (**−51%**) e de 606 mil para 260 mil entre portaria e racks (**−57%**). Com resposta local, a aproximação registrou 44,4 FPS caminhando e 52,8 correndo. O controle ficou em 39,0–43,3 e 39,6–42,1 FPS, respectivamente.
- **Atraso de rede e consistência.** Com 900 ms adicionais por pacote e o avatar correndo, a aproximação ficou em 36,1 FPS e P95 de 100 ms. No vestíbulo, 29,0 FPS e P95 de 116,8 ms. O controle local correu no vestíbulo a 39,1–41,0 FPS e P95 de 83,4–83,5 ms. O ganho de geometria se manteve. O FPS da travessia caiu nessa condição, que adicionou atraso apenas ao piloto. O tempo entre atingir o gatilho de cada porta e abri-la no piloto variou de 0 a 334 ms nas 12 aberturas observadas, com e sem atraso.
- **Dentro dos racks.** Com os três espaços revelados, os triângulos ficaram na mesma ordem do controle, em torno de 506–509 mil no piloto. Isso corresponde ao requisito de manter os espaços visíveis durante a visita. O teste não incluiu o filtro da rua do v1, para isolar o efeito da sequência interna.

## Decisão de publicação

O protótipo validou a ordem, a permanência e a descarga. A publicação depende de uma travessia estável com as portas e a grade do modelo. Os painéis usados no ensaio eram simulados. A portaria e o segundo espaço contêm apenas cinco malhas selecionadas nos pacotes. Estruturas, alguns móveis agrupados, luzes, pulsos e elementos interativos continuam na base. Portanto, sair descarrega os três pacotes, mas ainda não desliga o interior inteiro. A corrida com atraso também mostrou uma regressão no P95. A sala publicada ficou na revisão `S2XJHr3`.

## Aplicação nas próximas galerias

- Exportar cada ambiente com um grupo de geometria por espaço, preservando na base a fachada, as passagens e os recursos necessários à navegação. Revisar as malhas que cruzam dois espaços antes de separá-las.
- Identificar portas e grade por nós do modelo e validar as rotas físicas, inclusive retornos, acessos alternativos e dois avatares. Vincular a retenção ao limite do edifício e o desenho do exterior ao que realmente aparece pelos vãos.
- Priorizar o espaço atual e baixar apenas o próximo pacote elegível. Medir caminhada, corrida, retorno e rede limitada. Registrar P95 por trecho, tempo de abertura, bytes e picos de RAM/VRAM. Repetir com a configuração de isolamento da rua quando a travessia isolada estiver estável.
