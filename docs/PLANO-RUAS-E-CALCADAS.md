# Ruas e calçadas da Cidade X

## Sequência de trabalho

1. **Diagnosticar a cena publicada.** Fixar o GLB e o SHA da revisão. Inventariar pista, calçada, terreno, travessias, guias e acessos com alturas e limites. Usar o print como evidência visual de emendas no pavimento e localizar a ocorrência no mapa antes de atribuí-la a uma malha.
2. **Desenhar a seção da rua.** Traçar eixos sobre o mapa em X. Definir por trecho largura, cota, inclinação, rebaixo, faixa de pedestres, guia e continuidade com a soleira do edifício. Nos encontros em T, Y ou oblíquos, desenhar primeiro a área comum do cruzamento e conectar as bordas das vias a ela.
3. **Produzir um trecho piloto.** Começar no passeio cultural perto da Xepa Gallery. Usar a união e diferença geométrica já testadas na v12 para obter pista, calçada e terreno sem faces sobrepostas. Verificar volumes legados separadamente. Aplicar asfalto grafite e calçada mineral fosca com UVs em escala consistente. Reservar o ciano para sinalização e pontos de identidade, com as faixas integradas às superfícies onde possível.
4. **Revisar o caminho com avatar.** Comparar a malha visível e a navmesh em planta e perfil. Testar sentidos opostos na esquina, rebaixos, a passagem para a Gallery e o retorno à rua. Preservar os acessos da Praça Tropical, do Festival, do Data Center e do B16 ao expandir o trabalho.
5. **Medir e expandir.** Comparar imagens e percurso com cache frio em desktop e celular. Registrar bytes antes de jogar, p95 do tempo de quadro, draw calls e travadas durante a passagem. Expandir por conjuntos de cruzamentos depois de validar o sistema no piloto.
6. **Revisar a entrega.** O analista independente verifica o trecho, as conexões, a navegação e os dados de desempenho. Cada defeito confirmado vem com local, evidência e correção solicitada. Reexecutar os testes afetados antes de preparar a publicação.

## Geometria e desempenho

A infraestrutura em que o avatar pisa ou encontra uma barreira entra na cena inicial. Gerar a malha em tempo de exportação, a partir de eixos e seções, ajuda a manter as juntas consistentes e torna a revisão reproduzível. Usar LOD por proximidade para decoração, mobiliário, vegetação e detalhes de fachada. Os limites viários, rebaixos e acessos continuam presentes quando o pacote visual atrasa. Avaliar o custo incremental de cada lote com o mesmo percurso e a mesma aparência à distância.

## Referências

A revisão v12 já substituiu 604 peças de pavimentação por três superfícies trianguladas sem interseção de área no export. O mapa v21 combina essa base com intervenções posteriores, inclusive peças de chegada e travessias do Passeio Cultural. A auditoria deve medir essas combinações no GLB efetivamente publicado antes de recortar ou substituir geometria.

## Primeiro trecho piloto

A base é a revisão local publicada `S2XJHr3`, com as correções da galeria. O Passeio Cultural tem 8 m de largura e a chegada da Gallery também tem 8 m. As duas travessias piloto estavam modeladas como placas de 12 × 9 m, por cima de toda a faixa do passeio. A primeira fica perto de `x=-50, z=102` e a segunda perto de `x=68, z=102`. Esses números vêm do GLB, em coordenadas do Hubs.

O desenho proposto para este corredor mantém a calçada mineral contínua e dá prioridade visual ao pedestre na travessia. O asfalto grafite chega às duas bordas da faixa, e a guia se interrompe nos rebaixos. As diagonais fazem a concordância dentro do contorno do cruzamento. O ciano identifica a aproximação e os acessos, sem linhas atravessando a faixa de caminhada. A altura de cada soleira deve ser conferida antes de fechar a seção executiva.

O primeiro candidato em `ambientes/assets/piloto_passeio_cultural` recorta o piso superior do passeio contra as duas travessias vizinhas e a chegada da Gallery. A conferência no GLB reaberto encontrou 0 m² de sobreposição nos três encontros, contra 96 m² em cada travessia e 32 m² na chegada. O recorte reutiliza a textura e interpola UV e normais dos triângulos originais. As cotas das peças permanecem as existentes, com diferenças de 5 mm nas travessias e 10 mm na chegada. A navmesh foi preservada. O relatório geométrico não verifica sobreposições com todas as outras camadas, desenho final das juntas ou o passo do avatar.

Para reproduzir o primeiro piloto no Windows, configurar `PYTHONPATH` para `.tools/geometry` na pasta pai e executar `piloto_passeio_cultural.py` com o GLB de referência e o caminho de saída. A biblioteca Shapely existente no workspace faz a diferença geométrica e a triangulação. O script grava os três resultados de interseção ao lado do GLB.

O Edge abriu o GLB e renderizou o cruzamento oeste em altura de rua. A [captura de diagnóstico](../../assets/piloto_passeio_cultural/cruzamento-oeste.png) mostra a faixa existente e os encontros do passeio com o entorno. A verificação binária confirmou que somente a malha do passeio mudou.

## Revisão independente do primeiro piloto

O analista confirmou a eliminação das áreas duplicadas nos tampos. As faces laterais e inferiores das peças ainda interpenetram nos encontros. Para fechar o piloto, o analista pediu a geração das laterais apenas no contorno da junção, com a transição explícita das diferenças de altura de 5 e 10 mm. Pediu também capturas rasantes dos três encontros e travessia em ambos os sentidos com avatar. A mudança passou de 12 para 24 triângulos em uma primitiva do passeio. A análise do filtro de paredes indicou que, pelas cotas baixas, as faces não devem bloquear o avatar. Confirmar isso no Hubs antes da publicação.

## Candidato MacQUPS

A referência desta revisão é o GLB local de Objectos do Olhar publicado como `MacQUPS`. O exportador verifica o SHA-256 antes de abrir a cena. Artefatos do candidato ficam em `docs/insumos/xepa-via-urbana-candidata.glb` e `docs/insumos/xepa-via-urbana-candidata.mapa.json`.

### Seção, cruzamentos e acessos

- **Rua.** Pista em asfalto grafite, separada por área do passeio e do terreno. O traçado V12 da Cidade X foi reaproveitado. A exportação recorta o piso de base sob as intervenções do corredor.
- **Passeio.** O corredor cultural é mineral, com cinco travessias identificáveis pela mudança de material e por rampas nas aproximações. Os tampos usam bordas comuns e a mesma altura em cada encontro interno. As laterais do corredor ficam no seu contorno externo.
- **Terreno.** As reservas históricas R01–R34 entram no cadastro como polígonos individuais. Uma linha de cadastro não representa uma restrição de movimento. Para fechar uma divisa em uma revisão futura, alinhar o limite navegável ao muro, guia ou ressalto visível. O filtro de paredes do Hubs ignora guias baixas em condições normais e não deve ser usado como prova de bloqueio.
- **Acessos.** O passeio termina na borda comum das chegadas de Objectos, Gallery, Praça Tropical e Festival. A boca de Objectos foi trazida para z=98 m, em vez de avançar 4 m para dentro do passeio. As guias de neon que cruzavam o corredor foram retiradas nesse trecho. A rampa da Praça parte da transição existente em y=1,87 m.

### Mapa e implantação

O GLB carrega o cadastro X/Z em metadados versionados. No cliente desktop, M abre o Menu Xepa. A opção Mapa da Xepa abre a planta, mostra a posição do avatar e permite consultar as 34 reservas e cinco marcos XY 01–XY 05. Os IDs de terreno são independentes dos IDs dos marcos. Cada reserva começa com posse e conteúdo a definir. Os terrenos cadastrados são as reservas nomeadas da implantação, além das áreas de terreno desenhadas na camada de fundo.

A base viária usa cores de material sem novas texturas. O candidato mantém a navegação residente. O carregador por zonas do Hubs permite colocar detalhes de pavimentação em pacotes visuais futuros, mantendo a base cartográfica e a circulação durante descarga ou falha. Os pacotes viários por proximidade ainda não foram exportados. Qualquer comparação com o controle segue o contrato de medições e exige registro no Admin.

### Validação e liberação

A validação automatizada cobre interseções XZ, identidade da navmesh, nove trajetos a cada 10 cm e a ligação dos 34 centros de reserva à mesma componente do corredor. Para aprovar a publicação, percorrer as rotas nos dois sentidos com o avatar em uma sala experimental e conferir que os bloqueios encontrados têm uma leitura física coerente. Incluir tentativas de aproximação lateral nas divisas e a verificação visual das soleiras em altura de rua.

PowerShell para reproduzir na bancada local, a partir da raiz de hubs

```powershell
$env:PYTHONPATH = (Resolve-Path ../../../.tools/geometry).Path
$fonte = 'docs/insumos/xepa-objectos-pista-uv0.glb'
$candidato = 'docs/insumos/xepa-via-urbana-candidata.glb'
python bin/reprojetar-via-xepa.py $fonte $candidato
python bin/testar-via-xepa.py $fonte $candidato
python bin/testar-cartografia-xepa.py
python bin/testar-menu-m-xepa.py docs/insumos/xepa-via-urbana-candidata.mapa.json
```
