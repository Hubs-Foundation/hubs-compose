# Cidade X por zonas

O piloto mede quanto a Xepa pode reduzir o download inicial mantendo a leitura da cidade à distância e a jogabilidade perto dos prédios. A área acima do Data Center pertence à cena fixa, junto com seus acessos, spawn, caminhos e navegação.

## Inventário inicial

- O GLB de referência `data_center/hubs/city-reference/cidade_publicada.glb` tem 92.329.596 bytes. O `xepa_cidade_omnicloud_v18_hubs.glb` tem 138.710.756 bytes. São referências locais de versões diferentes. A URL e o tamanho da cena efetivamente servida precisam ser registrados antes do benchmark.
- A v18 contém duas candidatas para recuperação da área superior, `V15_DC_V2_Cobertura.001` e `V3_building_roof_V2_Cobertura`. A primeira tem posição `(344, 0,08, 169)` e a malha tem cerca de 64,6 × 60,6 m, a 12 m de altura no espaço local. Conferir encaixe, acesso e entorno na versão atual antes de escolher a geometria final.
- A v18 contém `V14_B16_ciano.001`, `V14_B16_magenta.001` e `V14_B16_ciano`. Suas extensões se sobrepõem à região do Data Center. O arquivo separado `estrutura_b16_v18.glb` tem 187.132 bytes e contém `V14_B16_ciano`. Classificar cada volume pela posição e função antes de mover qualquer parte dessa região para um pacote.

## Execução

1. **Restaurar a área fixa.** Usar a v18 para conferir a cobertura, bordas, circulação e acessos. Exportar um candidato separado da publicação atual e testar a ligação com a navmesh e as colisões. Usar essa mesma restauração nas duas variantes da comparação.
2. **Selecionar uma zona piloto fora da área fixa.** Identificar o primeiro conjunto ciano/magenta decorativo e terrenos adequados para árvores. Criar silhuetas low poly na base, preservando implantação e cor. Separar o detalhe dos prédios em um GLB visual. Gerar a vegetação com seed fixa e agrupar instâncias por geometria e material.
3. **Ligar o carregamento ao manifesto do Hubs.** O primeiro passo do cliente foi implementado no `zone-streaming.js`. Zonas com `visualOnly: true` só pedem detalhe após a entrada com avatar. O nó nomeado por `proxy` fica visível enquanto a carga estiver pendente ou falhar e reaparece ao sair da zona. O cliente exclui o detalhe decorativo do cálculo de bloqueio das paredes. O GLB visual deve conter apenas decoração, sem componentes interativos nem colisores. Usar 64 m para pré-carregar e 96 m para descarregar como hipótese inicial, calibrando pela velocidade do avatar e pela extensão da zona.
4. **Comparar com cache frio.** Na mesma sala de teste e no mesmo percurso, comparar a cena base monolítica com a versão por zonas. Registrar bytes transferidos da navegação até o primeiro movimento do avatar, tempo até esse movimento, p95 de quadros durante a aproximação e draw calls antes e depois. Repetir em desktop e celular. Testar também rede lenta, falha do GLB, retorno à zona e travessia das áreas com colisão.

## Critério para ampliar

Adotar a divisão se a versão por zonas reduzir de forma repetível os bytes e o tempo até jogar, mantiver visíveis as silhuetas durante atrasos e preservar spawn, passagens, colisões e a área superior do Data Center. A medição do ganho depende da exportação da zona piloto e de sua execução em uma sala experimental. O tamanho combinado dos arquivos pode aumentar mesmo com um download inicial menor.

O teste isolado do carregador confirmou a espera pela entrada com avatar, o carregamento por distância, a permanência da silhueta durante uma falha simulada, a troca após uma nova tentativa e a restauração ao sair da zona ou trocar de cena.

## Primeira exportação da v21

O exportador `ambientes/assets/integracao_omnicloud_3_2_7/exportar_piloto_zonas.py` usa `cidade_v21_hubs_nav_rainha_acessos.glb` como fonte local. As três árvores a oeste, em torno de `(-71, 0, 115)`, são a primeira zona. O GLB inicial contém três silhuetas compartilhando uma malha de copa. O pacote visual contém as seis malhas originais, com copas e troncos nas posições existentes. A troca usa 96 m para pré-carregar e 132 m para descarregar porque os exemplares se distribuem por mais de 100 m. Essa versão reutiliza geometria. O agrupamento em instâncias de GPU ainda está pendente.

- **Fonte v21 local** — 160.351.876 bytes.
- **Controle compacto monolítico** — 107.197.724 bytes. A compactação removeu 53.154.152 bytes de dados sem referência, cerca de 33% da fonte.
- **Base por zonas** — 107.188.496 bytes iniciais, 9.228 bytes a menos que o controle compacto. O pacote de detalhe tem 13.516 bytes. Uma visita que baixe o pacote completo transfere 4.288 bytes a mais que o controle compacto, antes de considerar cache ou compressão HTTP.

Os três arquivos gerados estão em `ambientes/assets/piloto_cidade_zonas`. O teste binário confirmou que os buffers de geometria das 1.722 malhas fora da zona ficaram idênticos aos da v21, incluindo a navmesh e a cobertura `V3_building_roof_V2_Cobertura`. O Three.js carregou as seis malhas do pacote de detalhe. A área superior que desapareceu ainda precisa ser diferenciada da cobertura já presente na v21. Os edifícios ciano e magenta da v18 permanecem candidatos para análise, pois parte deles se sobrepõe à área fixa. A fonte é uma cópia local da evolução da v21. A comparação acima não mede o tamanho da cena atualmente publicada nem o tempo de entrada no Hubs.

O Edge carregou os arquivos locais e confirmou as três silhuetas, o manifesto, as seis malhas de detalhe, a cobertura e `navMesh_V15`. O download HTTP da base apresentou uma falha intermitente durante a repetição, então a confirmação final usou o acesso a arquivos da sessão automatizada. O manifesto aponta para o servidor local na porta 8764. Para testar em outro dispositivo, gerar o candidato com `--detail-url` apontando para um endereço alcançável pelo cliente, de preferência na mesma origem da sala experimental.

## Recuperação do piso superior B16

A descrição da navegação na v18 identifica o piso superior B16 e três salas a aproximadamente 31,15 m. A cobertura que continuou na v21 fica muito abaixo e é outro elemento. A v21 conserva a navegação da escada e do piso superior. Amostras do térreo, topo, piso e três salas caem no mesmo componente conectado da `navMesh_V15`.

O exportador agora aceita `--restore-b16-from` com o GLB histórico v18. A pasta `ambientes/assets/piloto_cidade_b16` contém uma base por zonas de 108.085.780 bytes, um controle compacto de 108.095.008 bytes e o pacote de árvores de 13.516 bytes. Ambos os candidatos incluem, na cena fixa, o volume ciano, o volume magenta e as três malhas da escada. O piso térreo histórico ficou fora da restauração para preservar o piso atual até a conferência visual. A verificação binária confirmou as cinco geometrias e as duas texturas históricas, além da navmesh e de seus metadados originais da v21.

O restante do skyline merece um teste distinto. Na v21, os dois maiores conjuntos ciano e magenta já estão agrupados em duas malhas. Juntas, têm 4.716 triângulos e cerca de 287 KB de geometria, além de duas imagens de aproximadamente 185 KB que também servem ao B16 restaurado. O custo já é baixo comparado ao GLB completo. Para reduzir o download inicial, vale medir primeiro quais imagens e conjuntos de geometria têm maior peso na cena fixa. Se o skyline for usado para acrescentar detalhes perto do avatar, manter as malhas atuais como silhuetas é a primeira hipótese.

Uma segunda passagem de compactação passou a seguir as referências de materiais, texturas, imagens e samplers. A imagem `Trees` ocupava 16.806.642 bytes e só era ligada a um material que nenhuma malha utilizava. O [candidato compacto](../../assets/piloto_cidade_b16_compacto/cidade-base-piloto.glb) caiu para 91.136.456 bytes e o controle monolítico para 91.145.680 bytes. A verificação comparou geometria, parâmetros dos materiais, samplers e hashes das imagens em todas as 1.730 malhas do candidato e confirmou que os recursos usados foram preservados. O pacote de detalhe continua com 13.516 bytes.

No Hubs local, o Webpack recompilou o carregador e uma sessão de teste recebeu o candidato B16 anterior à segunda compactação por redirecionamento temporário. A cena publicada da sala permaneceu a mesma. Antes da entrada, o cliente encontrou o B16, a escada, as silhuetas e a zona de navegação `character`, com zero solicitações do GLB de detalhe. O teste de aproximação atingiu o limite de espera sem observar o detalhe. A troca em sala, a subida da escada com avatar e a medição de tempo até jogar continuam pendentes.

## Candidato integrado

O candidato em `ambientes/assets/piloto_cidade_integrado` parte da revisão `S2XJHr3`, com paredes opacas, teto translúcido sem refração e os recortes de obras da galeria conferidos. A base combina os novos materiais, o B16 fixo e a zona oeste com as três árvores. Ocupa 90.916.040 bytes, contra 90.925.264 bytes do controle compacto equivalente. Duas imagens neon idênticas às originais do skyline passaram a compartilhar os mesmos bytes no GLB. As texturas e os materiais mantêm suas referências próprias.

O pacote de árvores caiu de 13.516 para 5.828 bytes ao reutilizar uma malha por tipo. O cliente agrupa as três copas e os três troncos marcados pelo exportador em dois lotes instanciados, preservando posições e escalas. O teste isolado com o GLB gerado confirmou dois lotes de três instâncias, restauração da silhueta ao sair e recuperação de uma falha após o visitante se afastar. O carregador aguarda três segundos antes de repetir um download que falhou.

A URL de detalhe desta exportação vale para a bancada local. Na publicação de teste, o GLB de detalhe precisa de uma URL alcançável pelo cliente Hubs, inclusive no celular. O teste final deve usar a base reexportada com essa URL, a versão recompilada do carregador e o controle compacto. Medir bytes e tempo até jogar com cache frio. Aproximar e afastar o avatar da zona e percorrer a escada B16. O skyline existente permanece como geometria inicial de baixo custo. Nenhum lote de novos prédios detalhados foi introduzido nessa exportação.

## Composição de espaços maiores com GLBs independentes — 2026-11-22

O piloto publicado do Data Center já compõe um único espaço navegável a partir de um GLB base e três pacotes independentes: portaria, segundo espaço e racks. O manifesto associa cada pacote ao seu URL e aos limites de carregamento, visibilidade e retenção. Cada visitante solicita os pacotes conforme seu próprio percurso. Consulte o [registro da publicação](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v5.md) e a [comparação de desempenho](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v6.md).

Para ampliar a Xepa, a proposta é dividir o conteúdo em três escalas:

- **Cidade:** base leve com ruas, acessos e silhuetas dos prédios.
- **Edifício:** fachada, vestíbulo e elementos visíveis pela entrada.
- **Interior:** um GLB por espaço relevante. Priorizar o espaço atual e preparar o próximo conforme o visitante se aproxima.

Exportar os arquivos no mesmo sistema de coordenadas ou declarar as transformações de posicionamento no manifesto. Conferir o alinhamento das portas, dos pisos e da navegação nos pontos de encaixe. No piloto, a navmesh ficou na base.

Medir separadamente os bytes iniciais, o FPS e o P95 durante cada travessia, e a RAM e VRAM antes e depois da saída. Dividir o download reduz o peso inicial. O ganho de renderização depende de quais objetos ficam visíveis, e a redução de memória depende dos recursos efetivamente liberados. Usar portas e corredores para antecipar cargas e restaurar a área de saída antes de o visitante enxergá-la.

## Padrão para as próximas exportações

Para novos prédios complexos, siga o [guia de carregamento progressivo de edifícios da Xepa](GUIA-CARREGAMENTO-PROGRESSIVO-EDIFICIOS-XEPA.md).

Na [revisão publicada K6FXxSu](insumos/xepa-planta-revisada-publicacao.json), a Gallery e a pista estão no GLB base. O inventário do arquivo não encontrou manifesto `xepa_zones`, marcas `xepaDistanceCull` ou níveis `MSFT_lod`. As etiquetas `v3_zone` deste GLB não ativam o carregador. A contagem dos quatro lotes visuais da pista é de 1.608 triângulos, dos quais 152 estão no lote de rampas e obstáculos. A contagem da cena inteira não representa o custo da pista, nem a geometria submetida por quadro.

- **Cidade.** Manter ruas, acessos, fachadas legíveis e silhuetas na base. Preservar o frustum culling e exportar malhas e lotes com caixas que acompanhem seu prédio, terreno ou fileira. Agrupamentos de objetos repetidos precisam demonstrar ganho de tempo de quadro com o culling ativo.
- **Edifícios.** Separar fachada e conteúdo visível da rua dos detalhes internos. Pré-carregar o interior na aproximação e revelar antes de ele aparecer por portas ou vidro. Ocultar por zona onde paredes e acessos permitirem. Definir limites de retenção e saída para evitar recarga na soleira. Na Gallery, preservar a vista a partir da OmniCloud e da calçada.
- **Pista de Objectos do Olhar.** Manter uma representação visual única por vez. Quando a contagem e o perfil justificarem dois níveis, deixar piso e silhueta na base e preparar o detalhe ao se aproximar do terreno. Trocar antes de a diferença ficar perceptível, com limiares distintos de ida e volta. Manter colisão, navmesh, contato do skate e lógica de interação independentes da troca visual. Conferir a detecção do terreno, a montagem e o contato nas rampas nos dois níveis.
- **Validação.** Começar com a vista da OmniCloud para a Gallery, o trajeto calçada–entrada–interior da Gallery com retorno, e a aproximação–entrada–saída da pista. Para cada candidato, seguir o [contrato de medições](CONTRATO-MEDICOES-PROFILER-XEPA.md), manter resolução e percurso comparáveis, alternar referência e candidato e salvar a evidência no Admin. Avaliar P95/P99 de quadro, submissão de CPU, GPU, draw calls e triângulos. Para streaming, medir também bytes iniciais e o efeito da carga durante a travessia.
