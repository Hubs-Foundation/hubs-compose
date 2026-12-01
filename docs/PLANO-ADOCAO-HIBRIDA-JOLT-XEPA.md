# Adoção híbrida de física na Xepa

**1 de dezembro de 2026**

O Hubs usa Ammo para os corpos rígidos gerais e a malha de navegação para a locomoção a pé. A Xepa pode usar Jolt localmente em experiências com um benefício verificável. A escolha é feita pela experiência, com referência reproduzível e reversão disponível.

[Arquitetura vigente e casos validados](FISICA-HIBRIDA-XEPA.md)

## 1. Skate

- Usar Jolt por padrão nos contatos de piso, rodas, rampas e muros enquanto o jogador estiver montado. As regras de aceleração, gravidade e manobras continuam sob o controle do skate. O cliente inicia o carregamento do WASM ao preparar a sessão perto da pista e libera os colisores ao desmontar.
- Preservar o caminho Three.js para a referência com `?xepaSkate=three`. Se o WASM falhar ou demorar mais de 1,5 s após o clique, montar com Three.js. O tempo de espera cobre o runtime, e a montagem do colisor é medida separadamente na validação.
- Verificar a montagem padrão e a recuperação com WASM bloqueado, além de impulso, ré, curvas, ollie, shove-it, pouso e remonte. Capturar a primeira montaria e o regime estável separadamente. Antes de ampliar o rollout, executar o protocolo em rampas e no pico, repetir o A/B com três rodadas e revisar o P99 inicial. O skate existente está limitado ao modo desktop. Mobile precisa de habilitação e checagem próprias. [Ensaio anterior](resultados/skate-jolt-2026-12-01.md)

## 2. OmniCloud

A referência na sala real manteve cinco corpos do Hubs enquanto portaria, segundo espaço e racks entravam e saíam. O streaming observado muda recursos visuais. O ensaio de laboratório mostrou que um mundo compartilhado evita a maior parte da alocação, mas preparar grupos menores na passagem só compensa se a zona tiver carga física relevante. [Travessias da OmniCloud](resultados/transicoes-fisica-2026-12-01.md) · [Colisores em lotes](resultados/colisores-em-lotes-2026-12-01.md)

O primeiro levantamento já separa três custos concretos:

- **Rampa, casca e navegação.** A exportação mantém esses elementos na cena base. Revisar degraus, inclinações e divisas somente se o problema for locomoção ou contato observado no percurso.
- **Portaria, segundo espaço e racks.** O carregador traz os módulos visuais conforme o avatar avança. Monitores, pulsos e outros residentes ficam associados à base e alternam visibilidade por estágio. Se a regressão aparecer ao revelar uma zona, começar por atualização, render e alocação dos assets.
- **Telas R02.** A repintura automática a 1 Hz é a condição de referência. Clique e retorno à vista atualizam imediatamente. Investigar uma interação física de objetos temporários separadamente dessa cadência. [Carregamento progressivo](resultados/omnicloud-progressiva-cidade-2026-11-30.md) · [Decisão das telas](resultados/decisao-desempenho-monitores-r02.md)

1. Inventariar interações reais da portaria, do segundo espaço e dos racks. Para cada uma, anotar se depende de navegação, collider estático, objeto temporário, mecanismo, ou objeto em rede. Revisar os custos de atualização e render antes de criar um candidato.
2. Escolher a primeira interação temporária que cria e remove corpos em lote. A hipótese é reduzir o pico de descarte, onde o Jolt apresentou ganho mais consistente. Medir resposta ao impulso e contato com piso e parede, pois o teste de calibração mostrou diferenças com cargas menores. [Ensaio de descarte](resultados/objetos-renderizados-2026-12-01.md) · [Ensaio de contato](resultados/objetos-no-cenario-2026-12-01.md)
3. Se uma interação por zona exigir colisores novos, testar um mundo Jolt compartilhado com grupos preparados em lotes. Conferir disponibilidade do contato na ida, na volta e durante interrupção de carregamento. Comparar com a implementação atual na mesma revisão de sala e só promover se houver benefício repetível.
4. Salvar três repetições por condição no Admin, levando em conta primeiro carregamento, transição e regime estável. Acompanhar P95/P99 de quadro, tempo do Worker, custo de sincronização e cobertura. Adicionar um segundo jogador se a interação for compartilhada. [Serviço de ensaios](SERVICO-ENSAIOS-FISICA-XEPA.md) · [Contrato do profiler](CONTRATO-MEDICOES-PROFILER-XEPA.md)
