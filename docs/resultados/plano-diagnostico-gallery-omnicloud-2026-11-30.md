# Próxima rodada do profiler da Gallery e OmniCloud

30/11/2026 · Plano de ensaio · [Cidade Xepa jppNfDz](https://hubs.local:4000/jppNfDz/xepa-world) · [Admin → Desempenho](https://hubs.local:4000/admin#/performance?room=jppNfDz)

## Referência e critério

A caminhada inicial serve para localizar hipóteses. Na Gallery, o P95 de render foi 18,0 ms na CPU e 20,55 ms na GPU. Na OmniCloud foi 13,6 e 12,53 ms, com P99 de GPU de 88,8 ms em 151 amostras válidas. Umas poucas amostras podem dominar esse P99. A rua registrou 11,1 e 9,9 ms. [Capturas iniciais](perfil-por-local-xepa-2026-11-30.md).

Confirmar build e hash do GLB servido, hardware/GPU, navegador, taxa efetiva da tela, buffer e modo. Começar em direto, com buffer de 1093 × 901 se reproduzível, ocupação e mídia fixas e cache aquecido. Manter velocidade de caminhada, pontos de partida, direção e enquadramentos fixos. Usar teletransporte antes de começar o trecho. Medir uma passagem de rua no início e outra no fim de cada bloco para detectar deriva. Registrar entrada fria e carga de detalhes em ensaios próprios.

Decidir pelo P95 de intervalo de quadro e pela proporção de quadros acima de um intervalo de atualização da tela, com tolerância declarada para o jitter. Reportar P99, média, mediana e cobertura. Usar CPU de atualização/render, física, GPU e draw calls/triângulos para explicar a mudança. Registrar também máximos e horários dos picos quando a amostra de GPU for pequena. Meta inicial 60 Hz, orçamento de 16,67 ms. Teste de 90 Hz em dispositivo compatível, orçamento de 11,11 ms. Fixar a cadência em cada bloco.

## Gallery

1. **Localizar o custo.** Capturar separadamente a vista da OmniCloud em direção à Gallery, a aproximação à escultura, o contorno e a soleira, a área Pedro Leobons e os interiores Cechk, Illustrash, Mädchen Vivi e Raaf. Em cada interior, caminhar olhando para as obras e repetir voltando para o corredor. Fotografar o enquadramento de partida e registrar os pontos da rota. Comparar o trecho de maior custo com uma câmera parada no mesmo ponto.
2. **Visibilidade dos fundos.** Fazer A/B com o mesmo GLB e recursos residentes. Ocultar temporariamente apenas o conteúdo de uma sala atrás de barreiras opacas, começando pela que agrega mais chamadas no trecho crítico. Repetir com a câmera na rua, soleira e corredor. Preservar fachada, portas, vidro, obras visíveis da entrada e colisão. Se as chamadas caírem junto com o tempo de render, preparar visibilidade por sala com revelação antes da soleira. Se o custo se mantiver, examinar os passes e materiais.
3. **Custo por pixel e passes.** Repetir o pior enquadramento com escala fixa de 100% e 75% em ambas as dimensões, mesmo modo e qualidade. Registrar tamanho efetivo do buffer. Uma queda forte na GPU com chamadas e triângulos semelhantes aponta para custo por pixel. Depois desativar, um grupo de cada vez, transparências ou efeitos da escultura e superfícies da cobertura em bancada. Inventariar os materiais ativos e confirmar se existe transmissão na revisão servida antes de testá-la. Comparar direto e HDR em ensaio próprio quando disponível. Revalidar legibilidade, vidro e silhuetas.
4. **Atlas.** Se a travessia fria ou a entrada apresentar custo de carga, comparar original com prévia e detalhe sob demanda usando o mesmo percurso e geometria. Medir bytes, tempo até entrar, picos na troca e legibilidade de perto. O piloto de 512 px mostrou perda visual; ele serve para triagem. [Bancada de texturas](texturas-e-visibilidade-galerias-2026-11-30.md).

## OmniCloud

1. **Reproduzir o pico.** Partir de (344, 134) olhando para o Data Center. Capturar acesso até a porta, cruzamento da soleira do Data Center, corredor longitudinal e giro transversal para os racks em janelas identificadas. Confirmar os limites no mapa da revisão atual. Fazer a volta e uma reentrada aquecida. Medir também câmera fixa para os racks por 30 s, em captura separada, para detectar picos periódicos.
2. **Separar desenho, carga e telas.** Anotar horários de passagem e usar uma captura diagnóstica separada, com eventos temporizados de montagem/revelação de objetos, primeira aparição de materiais e marcação de upload de telas se acessível na bancada. Cruzar eventos com o intervalo de quadro e a GPU. Picos concentrados na primeira entrada apontam para investigar carga, compilação ou upload inicial. Picos repetidos com câmera parada apontam para investigar mídia e atualizações. Verificar primeiro se a cidade usa a mesma cadência de 1 Hz do piloto R02. Se aplicável, comparar upload normal e pausado com o último quadro da tela visível, mantendo todos os outros elementos. [Referência R02](decisao-desempenho-monitores-r02.md).
3. **Custo contínuo dos racks.** Com a frequência de telas fixa, comparar a base com instancing por fileira e descarte fora do campo da câmera. Validar que os limites dos lotes correspondem à revisão e que colisão e interações continuam funcionando. Medir pela soleira, ao longo e através do corredor. Se as chamadas caírem mas o giro transversal continuar caro, testar visibilidade das fileiras em A/B próprio.

## Execução e publicação

Começar pelos dois mapas de custo e rodar somente o primeiro A/B que cada mapa justificar. Usar uma variável por ensaio. Para uma decisão de promoção, alternar A/B em pelo menos três repetições por condição e exigir queda repetível do custo de quadro no trecho-alvo, sem piora relevante de P99 nos acessos nem regressão visual. Se a variação da rua for da mesma ordem do ganho, repetir antes de decidir. Uma queda isolada de draw calls orienta diagnóstico.

Usar uma captura nativa por trecho ou condição, de até 60 s. Confirmar o salvamento e reabrir no Admin. Associar cada captura a local, fase, referência/candidato, repetição, horário/ID e build no relatório de resultados. O agrupamento atual do painel usa características do dispositivo e do render. Comparar explicitamente as capturas do mesmo protocolo. Registrar cobertura da GPU e recorrer ao traço diagnóstico em execução separada se a amostragem perder os eventos. [Contrato do profiler](../CONTRATO-MEDICOES-PROFILER-XEPA.md).

Este documento é o desenho da rodada. A conclusão sobre causas depende das novas capturas.
