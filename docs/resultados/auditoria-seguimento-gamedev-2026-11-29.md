# Auditoria de seguimento e plano de execução da Xepa

29 de novembro de 2026 · composição `2117f2f` · cliente Hubs `48778d779`

**Decisão proposta.** Primeiro, entregar um profiler de sessões de teste com visualização no admin. Em seguida, testar KTX2 em um pacote estático usado pela sala piloto. Manter o trabalho nas telas dinâmicas como uma linha própria, com o ensaio já feito na GTX 650 como referência histórica.

## O que a revisão do Cursor confirmou

- A estratégia de preservar o fork r141 e o carregador do Hubs está correta. `gltf-model-plus.js` já liga Draco e KTX2 e chama `detectSupport` no renderer do A-Frame. Há uma ressalva explícita no código para modelos que chegam antes do renderer. Não encontrei registro de Meshopt nesse carregador. Os exemplos r187 da skill e o comando genérico `optimize` exigem adaptação. O primeiro piloto deve alterar só as imagens.
- Os quatro testes de `bin/testar-skills-xepa.py` passaram. Eles não substituem a passagem pela sala, celular ou headset. As mudanças de skate e visual do Cursor precisam de um smoke test com montagem, ollie, aterrissagem, névoa e pulso.
- A auditoria original é um inventário estático. As colunas rotuladas MB usam MiB. Triângulos e primitivas são contados nas definições das malhas, sem ponderar instâncias, visibilidade ou passes. “Sem imagens órfãs” significa que todas as imagens dos arquivos examinados têm uma textura apontando para elas via `texture.source`. Para candidatos KTX2, a auditoria deve percorrer também `KHR_texture_basisu.source`, os materiais e a cena alcançável. Vale registrar dimensões, mipmaps, papéis, alpha, imagens externas e cobertura do manifesto realmente servido.
- O [perfil anterior dos racks](../PERFIL-RACKS-DATA-CENTER-2026-11-27.md) já separa intervalos de quadro, CPU e GPU. Em câmera fixa, limitar as marcações de atualização de quatro telas de cerca de 5 Hz para 1 Hz baixou o p95 GPU de 74,2 para 17,7 ms, com cerca de 933 draw calls nas duas condições. O piloto de repintura a 1 Hz já foi implementado e retomou a atualização imediata por clique e ao voltar à vista. A travessia posterior usou builds diferentes e uma janela de corrida pegou parte da soleira antes da revelação. Reproduzir de modo intercalado com uma só build.

[Plano original](../PLANO-SKILLS-GAMEDEV-XEPA.md) · [Auditoria original](auditoria-gltf-2026-11-29.md)

## Leitura adicional dos GLBs locais

Inspecionei o JSON dos GLBs, somei o tamanho dos bufferViews das imagens e comparei seus bytes por SHA-256.

- **Pista revisada** — 162.733.300 bytes totais, 140 imagens, com 34.905.592 bytes JPEG e 47.109.461 bytes PNG. As imagens somam 82.015.053 bytes (78,22 MiB), ou 50,4% do arquivo. Entre os materiais há 133 referências de cor de base, 81 de emissão e 13 de normal. Essas contagens incluem reutilização. Há 1.772 nós e `KHR_texture_transform` é obrigatório.
- **Passarela unificada com navmesh** — 162.661.328 bytes, mesmas contagem e distribuição de bytes de imagens. Em cada um dos dois GLBs, as entradas com conteúdo idêntico representam 944.484 bytes redundantes no nível de imagens. É um teto bruto para deduplicação por bytes, condicionado à preservação de metadados e vínculos.
- **Rack de iluminação v1** — 6.676.004 bytes e zero imagens embutidas. As telas do piloto usam texturas de canvas que mudam durante a sessão. Começar por imagens estáticas de pista ou passarela evita confundir compressão de asset com a cadência de atualização dos monitores.

## Onde KTX2 pode ajudar

KTX2 é um contêiner. Com Basis Universal via `KHR_texture_basisu`, o loader pode transcodificar as imagens para um formato que a GPU do dispositivo consuma comprimido. Isso pode reduzir bytes transferidos, memória de textura e custo de upload. O trabalho do transcoder também entra no carregamento a frio. O resultado depende das imagens e do formato selecionado pelo fork em cada dispositivo. Geometria, draw calls e repinturas de canvas têm intervenções próprias. [Especificação Khronos](https://github.com/KhronosGroup/glTF/tree/main/extensions/2.0/Khronos/KHR_texture_basisu)

Como estimativa ilustrativa, uma textura 2048² RGBA8 com mipmaps completos ocupa cerca de 21,3 MiB. Se o formato utilizado no dispositivo usar 8 bits por texel, a mesma cadeia ocupa cerca de 5,3 MiB. Os 78,22 MiB medidos na pista são os JPEG/PNG armazenados. A memória da cena depende das dimensões, mipmaps e formatos de GPU efetivos.

## Ordem de execução e critérios de saída

### 1. Profiler do cliente e leitura no admin

- Usar o loop em `services/hubs/src/systems/hubs-systems.ts`, que já reseta `renderer.info` antes do renderer direto ou do composer. Ler os contadores ao final do bloco de render. Reaproveitar as métricas que `stats-plus.js` já expõe e os cenários de `bin/medir-travessia-racks.cjs`. Marcar o perfil de render para interpretar os contadores em cada modo.
- Capturar intervalos entre quadros, p50/p95/p99, amostras acima do orçamento e tamanho da amostra. Medir separadamente os tempos decorridos no thread principal para atualização, física e submissão de render, com atenção a esperas síncronas. Registrar draw calls, triângulos, geometrias e texturas. Contagem de recursos e bytes estimados de textura são métricas distintas.
- Amostrar tempo de GPU com `EXT_disjoint_timer_query_webgl2` quando disponível. Limitar consultas pendentes, colher resultados em quadros posteriores, descartar amostras inválidas ou perdidas e mostrar cobertura. Exibir “indisponível” quando necessário. Registrar carregamento por fase quando observável (transferência, parse/transcode, montagem e primeiro quadro utilizável). Manter cache, visibilidade da aba e transições de XR como contexto. [Especificação Khronos de consultas de tempo](https://registry.khronos.org/webgl/extensions/EXT_disjoint_timer_query_webgl2/)
- Para o primeiro incremento, escolher captura explícita de 30–60 s em sala piloto, buffer prealocado e exportação de JSON versionado. Criar a página **Desempenho** nas rotas de `services/hubs/admin/src/admin.js` e no `AdminMenu`, com importação local e comparação de duas capturas. Exibir linha do tempo, percentis, número de amostras, GPU disponível, e os filtros build, versão do asset, dispositivo, cache, perfil gráfico e trecho. Esse desenho funciona com capturas vindas do celular e do headset. Para histórico compartilhado posterior, integrar ingestão e leitura autorizadas no servidor, com tamanho e frequência limitados e retenção definida. Coletar versão e classe de dispositivo sem identificadores pessoais ou URLs com tokens.
- Aceitar o MVP após demonstrar o fluxo de captura e comparação no admin, GPU indisponível, descarte de consulta inválida e pausa quando a aba fica oculta em sessões sem XR. Comparar o coletor ligado e desligado em três pares na GTX 650. Usar como alvo inicial de instrumentação diferença de p95 de até 1 ms, confirmada por tempo de CPU e variabilidade da bancada.

### 2. Linha de base e piloto KTX2

1. Confirmar o URL e o SHA-256 do pacote estático servido pela sala piloto. Selecionar um recorte com material opaco, emissivo e normal. Fazer um smoke com uma textura convertida usando o mesmo loader, worker/WASM e build do Hubs. Validar a disponibilidade desses recursos no servidor de teste e o formato final de GPU em desktop, celular e, se a sala suportar, headset. Python e Node estão disponíveis nesta estação. `ktx` e `toktx` não foram encontrados no PATH. Fixar a versão da ferramenta antes de produzir candidatos.
2. Gerar variante versionada só de textura. Testar ETC1S primeiro para cor de base comum, UASTC para normais e para emissivos, alpha ou detalhes onde ETC1S criar artefatos. Preservar sRGB para cor/emissão, linear para dados e gerar cadeia de mipmaps. Validar o GLB e comparar hierarquia, nomes, transforms, animações, extensões e componentes do Hubs, spawn, colisões e navmesh. Usar URL de variante separada e reversão do manifesto ao original. Duplicar PNG/JPEG e KTX2 dentro do mesmo GLB aumentaria o payload do piloto.
3. Comparar A/B intercalado, três repetições por condição, mesma build, percurso, câmera, resolução/DPR, modo de render, ocupação e dispositivo. Medir frio e quente, aproximação, revelação, interior e retorno. Separar custo do primeiro uso do regime estável. Começar na GTX 650 existente e repetir em celular físico, incluindo sessão prolongada para aquecimento. Registrar headset no perfil XR de release quando aplicável. Guardar os JSONs e capturas em `docs/resultados`.
4. Como metas iniciais propostas, promover se houver pelo menos 15% de redução no pacote servido **ou** 25% na estimativa dos bytes de textura na GPU, com tempo de entrada a frio e p95 estável dentro de 5% da referência, sem regressão repetível no p99, sem falha de carregamento e com aprovação visual. Fixar esses limites antes de rodar e tratar resultados dentro do ruído como inconclusivos. Usar 16,7 ms a 60 Hz e 33,3 ms a 30 Hz como referências de quadro. Para XR, usar a cadência do dispositivo.
5. Conferir imagens nas mesmas câmeras e níveis de zoom. Procurar texto borrado, halos e bordas de alpha, banding em emissivos e brilho instável à distância. Conferir normal maps sob luz rasante, cores com névoa e tone mapping, e transições no percurso do skate. Abrir com renderer direto e HDR onde disponíveis.

### 3. Ganhos seguintes orientados pelo profiler

- **GPU na soleira ou no interior** — repetir o ensaio de telas a 1 Hz. Isolar resolução da textura de canvas, quantidade de telas visíveis, transparência e HDR em variantes independentes. Preservar atualização em clique e retorno à vista.
- **Submissão no thread principal** — testar instancing de malhas estáticas repetidas por zona, preservando o culling e os grupos de interação. Se o custo estiver na densidade de malhas, começar pelas borrachas e peças turquesa dos racks apontadas no perfil anterior, com LOD ou simplificação isolada e comparação de silhueta.
- **Entrada ou troca de zona** — medir bytes de cada pacote e tempo entre requisição, montagem e render visível. Usar esse dado para ajustar pré-carregamento ou tamanho do pacote. Avaliar Draco para geometria em ensaio próprio, incluindo decode. Meshopt fica condicionado a integração e prova no fork.
- **Prevenção de regressões** — colocar validação glTF, integridade de componentes e limites de tamanho em CI. Executar comparações de quadro em bancada com GPU e captura de referência por dispositivo. Usar a skill `threejs-gltf-loading` para inspeção, compatibilidade e integridade, e `performance-optimization` para orçamento, isolamento e repetição das medições.

Esta rodada verificou código, arquivos locais, números históricos e os quatro testes existentes. A auditoria inicial não converteu texturas nem produziu novas medições de navegador. A primeira implementação do profiler está descrita abaixo.

## Profiler no admin

Em **Admin → Desempenho**, escolha uma sala da lista e selecione **Nova captura**. O experimento recebe o nome da sala automaticamente. Na sala, selecione **Iniciar perfil** e percorra o trecho de teste. Clique em **Encerrar perfil** para salvar automaticamente ou aguarde o limite de 60 segundos. Em XR, use o link **Capturar em XR**, que arma a captura para o primeiro quadro da sessão.

O histórico compartilhado fica no PostgreSQL da instância e usa a permissão de administrador global do Hubs no Reticulum. Use **Ver resultados da sala** após o salvamento. O painel mostra evolução e histórico por perfil de render, com versão, data, média, mediana, p50, p95, p99 e cobertura. Abra uma captura para detalhar as métricas ou escolha uma segunda para comparar. A seção recolhida **Importar JSON de outro teste** permite adicionar arquivos do profiler v1 ao mesmo histórico. Reenviar uma captura após falha de rede usa a mesma chave para evitar duplicatas.

O tempo de atualização inclui o bloco de física. O tempo de física mede o trabalho no thread principal, incluindo a submissão ao worker. Os percentis de GPU usam as consultas válidas disponíveis durante a captura. Instale a migração `20261129190000` no Reticulum ao atualizar os serviços.

O cartão **Getting Started** foi desativado na Home. Para reativar, altere `showGettingStarted` em `services/hubs/admin/src/react-components/pages/system-editor.tsx`.


### Histórico recuperado

Foram carregados 24 registros da sala piloto no PostgreSQL local. São 18 resumos da travessia de 29 de novembro (seis passagens em três trechos) e seis condições de câmera fixa de 27 de novembro. Os registros apontam para os documentos de origem e preservam os percentis publicados, o FPS médio disponível e a cobertura registrada. O painel separa os protocolos. Os resumos históricos não contêm quadros reconstruídos.

A importação é repetível com `bin/importar-historico-profiler-xepa.py`, que gera SQL idempotente para o banco local. A API autenticada retornou os 24 registros, incluindo o P95 de GPU de 74,2 ms e 17,7 ms no ensaio das telas R02.

[Perfil de 27 de novembro](../PERFIL-RACKS-DATA-CENTER-2026-11-27.md) · [Dados da travessia](travessia-racks-2026-11-29.json)
