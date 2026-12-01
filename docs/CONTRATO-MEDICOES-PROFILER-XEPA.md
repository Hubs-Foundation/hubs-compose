# Contrato de medições do profiler da Xepa

## Antes de medir

1. Registre a sala e seu ID, o objetivo do ensaio, a build do cliente, a versão ou hash do asset relevante e a condição de referência. Informe data, dispositivo e GPU, navegador, resolução do buffer, modo direto/HDR/XR, cache e ocupação. Registre como reproduzir o percurso ou a posição da câmera.
2. Defina o orçamento de quadro e a métrica que decide o resultado. Em A/B, fixe as outras condições e alterne a ordem entre referência e candidato. Para uma decisão de promoção, faça pelo menos três repetições por condição ou declare por que a evidência é exploratória.
3. Registre entrada a frio, travessia e regime estável como ensaios distintos. Se o teste ficar no lobby ou usar somente câmeras paradas, descreva essa condição explicitamente.

## Onde e como salvar

1. No **Admin → Desempenho**, escolha a sala e abra **Nova captura** ou **Capturar em XR**. Colete o trecho planejado, encerre e aguarde a indicação **Captura salva no admin**. Reabra **Ver resultados da sala** e confirme que a versão, os valores e a cobertura os diferenciam das capturas anteriores. Em caso de falha de rede, mantenha a aba aberta e use a opção de reenvio.
2. Em `docs/resultados/<tema>-AAAA-MM-DD.md`, anote objetivo, protocolo, tabela ou lista de resultados por repetição, limitações e decisão. Inclua URL do painel por sala e IDs das capturas, ou data/hora com versão se o ID não estiver visível. Vincule artefatos brutos existentes e a referência comparável. O painel guarda a série de quadro. O relatório preserva o contexto e explica o que a medição sustenta.
3. Use **Importar JSON de outro teste** para capturas v1. Quando só houver um resumo histórico, registre a fonte e os agregados exatamente como publicados, identificando a redução utilizada (por exemplo, mediana de três P95). Deixe ausentes os dados que a fonte não registrou. O formato histórico carregado por `bin/importar-historico-profiler-xepa.py` usa chaves idempotentes.
4. Se faltar acesso ao admin ou a captura não reaparecer, guarde a evidência disponível e registre a falha no relatório. Marque a persistência como pendente.

## Como interpretar

- Cite média, mediana, P95, P99 e cobertura quando disponíveis. Para CPU e GPU, descreva o trecho instrumentado e a unidade. O tempo de física é o trabalho no thread principal. A GPU cobre o bloco de render e pode ter amostragem parcial.
- Use draw calls e triângulos como sinais do trabalho submetido. Geometrias e texturas são contagens de recursos. Informe separadamente bytes de download, estimativa de memória e tempo até a cena utilizável quando o ensaio capturar essas métricas.
- Use protocolos equivalentes para concluir evolução. O filtro atual de perfil não distingue duas novas capturas feitas em percursos diferentes que usem o mesmo dispositivo, modo e resolução. Até existir um identificador de protocolo no profiler, registre a correspondência no relatório e compare explicitamente as capturas.
- Separe verificações de fluxo de benchmarks. Uma captura curta confirma que o coletor salva e que o painel reabre os valores. Para sustentar ganhos em mobile ou XR, teste o dispositivo de destino.

[Auditoria e operação do profiler](resultados/auditoria-seguimento-gamedev-2026-11-29.md) · [Decisão sobre as telas R02](resultados/decisao-desempenho-monitores-r02.md)
