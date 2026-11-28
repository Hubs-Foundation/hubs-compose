# Xepa World — FPS e carregamento por zonas

**2026-11-22 · v1 · Horário de São Paulo**

Registro cumulativo dos ensaios de desktop. Para atualizar, criar uma nova versão datada com o build e a cena efetivamente testados. Os números indicam a mediana entre as repetições, salvo quando há uma faixa explícita. P95 e P99 são percentis do intervalo entre quadros apresentados. Para 60 FPS, o orçamento é 16,7 ms por quadro.

## Identificação do ambiente

- **Composição** em `ambientes/hubs`, branch `experiment/graphics-hybrid-rendering`, HEAD `a745f82d7a56cdfc79336f60a6d7b270d81e0e74` (quatro commits à frente de `xepa/experiment/graphics-hybrid-rendering` no momento do registro).
- **Cliente Hubs** em `ambientes/hubs/services/hubs`, pacote `hubs@0.0.1`, branch `experiment/graphics-hybrid-rendering`, HEAD `12406884e587cf246d25c132ef43a9407363d3a0`. O checkout já tinha alterações locais em `src/hub.js`, `src/utils/wall-blockers.js` e `src/utils/zone-streaming.js`. Os HEADs identificam a base Git. Os testes com limites de zona usaram a alteração local do carregador injetada no bundle apenas no navegador de teste.
- **Sala** `jppNfDz`, nomes usados nas URLs `xepa-world` e `teste-cidade`, revisão publicada `S2XJHr3`. GLB `0a70dbb7-0bf8-41a6-8f3e-d5ad36c06270.glb`, 160.351.064 bytes, SHA-256 `851bb2f2aceb97186b7a8d5c590f79d733cbe23cbceab91d35f5e013b17c8d`. Os candidatos foram redirecionados apenas na sessão de teste.
- **Desktop** Windows, GeForce GTX 650 com ANGLE/D3D11 e aceleração ativa. Chrome nas medições por local e movimento. Edge na linha de base inicial e no A/B/C da galeria. As resoluções abaixo são do buffer WebGL. As sessões automatizadas tinham um participante. A observação manual de 26 FPS tinha dois participantes e o diagnóstico RTC aberto.
- **Leitura das métricas** por `requestAnimationFrame` e `renderer.info`. Tempos de GPU por amostragem WebGL com `EXT_disjoint_timer_query_webgl2`. CPU é a fração de tempo em tarefas na thread principal via CDP, sem representar a utilização total do processador. RAM e VRAM em MB ainda não foram medidas.

## Linha de base

- Próximo ao spawn, em movimento a 1280 × 624 no Edge, foram 58,0 FPS. Com 640 × 312, foram 60,0 FPS. A abertura até o lobby disponível levou aproximadamente 26–29 s em sessões novas. Esse intervalo inclui carga e inicialização do cliente.
- **Xepa Gallery**, 1472 × 769 no Chrome, câmera fixa e RTC desligado. 53,1 FPS, P95 de 33,3 ms, 1.010 draw calls e 149 mil triângulos por quadro. GPU de 10,6 ms de mediana e thread principal ocupada em cerca de 93% da janela.
- **Objectos do Olhar**, mesmas condições. 55,9 FPS, P95 de 33,3 ms, 821 draw calls e 138 mil triângulos. GPU de 8,9 ms e thread principal em cerca de 89%.
- **Soleira do Data Center**, olhando para os racks. 42,5 FPS de mediana, faixa de 37,2–44,3 FPS, P95 de 66,6 ms, 980 draw calls e 587 mil triângulos. GPU de 13,0 ms e thread principal em cerca de 66%. Com um quarto dos pixels e RTC desligado, a GPU caiu a 8,9 ms, com quadros ainda acima de 100 ms. Uma execução a 736 × 384 com RTC ligado atingiu 25,9 FPS. Alternar o painel não produziu perda consistente em resolução normal.
- **Corredor dos racks**. 56,6 FPS, P95 de 17,2 ms, 876 draw calls e 389 mil triângulos. GPU de 11,9 ms e thread principal em cerca de 76%. A execução mais lenta ficou em 37,8 FPS. O Chrome registrou 169 texturas nas quatro vistas.
- **A/B/C gráfico**, três repetições por variante com câmera fixa na galeria a 1280 × 624. Mediana de GPU de 9,2 ms em A, 13,3 ms em B (material PBR e luz) e 10,8 ms em C (com shader procedural). As três ficaram perto de 59 FPS e 920 draw calls.

## Caminhada e corrida pela entrada dos racks

24 passagens a 1472 × 769, três por velocidade e condição, com `W` e `Shift+W`. O trecho de cerca de 14 m levou 4,45 s caminhando e 2,27 s correndo. O percurso principal terminou antes do ponto em que a primeira caminhada parou de avançar em linha reta.

- **Referência.** 51/50 FPS na entrada e 59/59 FPS no corredor, caminhada/corrida. P95 na porta de 50/50 ms e 579–585 mil triângulos. GPU no percurso de 12,5–12,7 ms e thread principal em 62–66%.
- **Racks oeste ocultos.** 413–414 mil triângulos na porta e P95 de 34/66 ms.
- **Racks leste ocultos.** 408–409 mil triângulos na porta e P95 de 34/33 ms. A caminhada caiu de 51 para 46 FPS nessa condição. Houve variação entre repetições.
- **Pulsos ocultos, atualização da animação ativa.** 546–547 mil triângulos e P95 de 50/50 ms. Ocultar um lado completo dos racks remove também detalhes visíveis, então o resultado serve como diagnóstico.

## Piloto de carregamento por porta

O [exportador](../../assets/integracao_omnicloud_3_2_7/exportar_piloto_porta_dc.py) separou 40 nós estáticos de equipamento. O controle compacto tinha 90.212.816 bytes. A base do primeiro piloto tinha 84.337.192 bytes e o pacote de racks 5.879.812 bytes. A geometria da navmesh e das demais malhas foi conferida por hash dos buffers. Os pulsos e a casca do edifício ficaram na base.

- **Gatilho junto à porta.** Em 12 passagens, antes da porta, a caminhada passou de 40 para 43 FPS e a corrida de 38 para 44 FPS. O P95 ficou perto de 67 ms caminhando e caiu de 100 para 67 ms correndo. A contagem caiu de aproximadamente 604 para 259 mil triângulos e de 1.012 para 836 draw calls. A abertura levou 0,25–0,38 s no teste local. Com 900 ms de atraso simulado, levou 1,12 s. Uma falha HTTP 503 seguida de retry levou 4,93 s. A porta simulada segurou o avatar e as travessias foram concluídas.
- **Pré-carga no vestíbulo e renderização na passagem.** O [carregador](../services/hubs/src/utils/zone-streaming.js) usa volumes distintos para carregar, mostrar e reter o pacote. Com 900 ms de atraso simulado, o gatilho tardio levou 1,15–1,62 s e a pré-carga levou 0–0,17 s em quatro passagens. Em todas, os bytes chegaram antes da porta. A aproximação continuou em cerca de 260 mil triângulos. Os racks ficaram carregados em `z=190`, ocultos e residentes de volta ao vestíbulo em `z=142`, e foram removidos da cena após retornar a `z=138`. No mesmo lote, a aproximação variou entre 17 e 30 FPS e o P95 da transição ficou entre 117 e 150 ms. As variações entre lotes impedem atribuir os picos apenas ao streaming.

## Isolamento visual da rua dentro do Data Center

No mesmo piloto de pré-carga, foi testada uma segunda intervenção exclusivamente visual no Chrome, buffer de 1472 × 769. Em uma sessão de teste, 889 malhas com caixas totalmente fora da projeção horizontal do Data Center foram candidatas à ocultação. Malhas sobrepostas à projeção, luzes, instâncias, navegação e o pacote dos racks ficaram fora desse filtro. A rua ficou residente e a troca não alterou a navmesh.

- **Método.** 12 idas e voltas entre o vestíbulo e o corredor dos racks, três por velocidade e condição. O teste ocultou a rua em `z≥163`, restaurou em `z<162` e mediu o interior entre `z=163,4` e `z=166`. A diferença entre os dois limites evita alternância rápida na soleira.
- **Caminhando no interior.** 39,0 → 44,0 FPS de mediana, P95 de 66,7 ms em ambas as condições. A faixa isolada foi 31,4–44,1 FPS.
- **Correndo no interior.** 36,2 → 41,2 FPS, P95 de 66,7 ms em ambas. A faixa isolada foi 30,6–47,0 FPS.
- **Olhando para dentro.** Em movimento, 906 → 874 draw calls e aproximadamente 441 mil → 440 mil triângulos. Em câmera fixa, 904 → 872 draw calls e 438.039 → 436.715 triângulos. A redução foi predominantemente de chamadas de desenho.
- **Olhando para a saída.** Na mesma posição interna com a câmera voltada para o vestíbulo, 1.115 → 781 draw calls e 519.033 → 319.943 triângulos, reduções de 30% e 38%. As capturas da vista central ainda mostram o vestíbulo e parte da cidade enquadrada pela abertura. O filtro foi conservador e não apaga toda a rua visível.
- **Retorno ao vestíbulo.** As seis passagens isoladas restauraram a visibilidade antes do fim do percurso de retorno. O intervalo do primeiro quadro observado após a troca variou de 16,6 a 66,5 ms. Esse intervalo inclui o quadro inteiro e não é uma medição do custo exclusivo da troca. O ensaio alternou objetos já residentes, sem descarregar ou baixar novamente os assets da rua.
- **Medição adicional olhando para a saída.** Três janelas de 3,4 s por condição, câmera fixa em `z=165,5` olhando em direção à rua. 37,6 → 47,6 FPS, P95 de 33,5 → 33,4 ms, 1.115 → 781 draw calls e 520.377 → 323.015 triângulos. Os números ligeiramente diferentes da captura acima vêm de uma sessão separada e da mediana das janelas.
- **Corrida até a rua.** Em uma passagem voltada para a saída, a rua foi restaurada em `z=161,91`, antes da saída física. O primeiro quadro observado após a mudança teve intervalo de 16,7 ms. O avatar chegou a `z=136,37` e o Hubs descarregou o pacote dos racks. O registro contou apenas a carga inicial da base e uma solicitação dos racks.

### Próxima configuração a comparar

Manter na entrada a casca, os acessos e a navegação. Da rua, ativar o interior só quando houver linha de visão por uma abertura ou quando o visitante cruzar o limite de entrada. Dentro, preservar a área de saída e a vista necessária pelas aberturas, ocultando o restante da rua. Restaurar a rua residente ao chegar de volta ao vestíbulo. O resultado atual justifica testar por porta e por orientação de câmera. Ainda não demonstrou redução consistente dos picos no movimento.

Para carregamento progressivo, usar a sala atual como prioridade. Depois que estiver utilizável, pré-carregar uma sala vizinha por vez, seguindo as conexões acessíveis a partir da posição do avatar. Salas já baixadas podem ficar invisíveis até a aproximação. O ensaio precisará comparar tempo até a primeira sala jogável, P95 durante os downloads e o pico de RAM e VRAM com uma fila progressiva e com todos os pacotes iniciados juntos. Os testes desta versão usam um pacote de racks. A ordem de múltiplas salas e o efeito de transição ficam para uma etapa própria.
