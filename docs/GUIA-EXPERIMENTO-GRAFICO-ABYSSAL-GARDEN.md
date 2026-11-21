# Experimento gráfico inspirado no Abyssal Garden

A base do ambiente é o commit `aa852c6` do repositório de composição, registrado localmente em `xepa/main`. A branch do experimento é `experiment/graphics-hybrid-rendering`. O cliente em `services/hubs` tem Git próprio e usa uma branch experimental de mesmo nome, criada a partir de `0a77a79f8`.

## Comparação

Usar a galeria registrada em `docs/insumos/relatorio-blender-colisoes-cidade-v12.md` como candidata. Confirmar seu GLB, a câmera inicial e o percurso antes de preparar as variantes.

- **A — Referência.** Carregar a galeria atual e registrar a configuração e as métricas iniciais.
- **B — Materiais e iluminação.** Ajustar propriedades PBR, luzes e pós-processamento com os recursos existentes do cliente. O código já inclui `EffectComposer` e usa forks do A-Frame e do Three.js.
- **C — Efeitos avançados.** Adicionar um efeito procedural de shader à variante B e medir o custo incremental.

Vincular os controles de parede e luz a identificadores estáveis da cena. Verificar permissões, propagação entre dois clientes e restauração ao entrar novamente na sala. Manter os valores compartilhados no estado do mundo, aplicando-os visualmente no cliente.

## Validação

Usar o mesmo GLB de origem, percurso, dispositivo, resolução e navegador para as três variantes. Registrar capturas equivalentes, tempo de carregamento, tempo de quadro mediano e p95 e draw calls. Testar também colisões na galeria e o comportamento dos controles com dois usuários. Registrar as versões e os resultados junto com a configuração de cada variante.

## Primeira execução local

O [visualizador AB/C](abyssal-garden-preview.html) carrega `ambientes/assets/hubs_v12/cena_publicada_v12.glb` com o Three.js 0.180.0 já usado no preview do data center. A câmera fica fixa na entrada da galeria Paste In Place. A mantém os materiais importados e usa uma luz ambiente de referência. B aplica material PBR às paredes e adiciona uma luminária ajustável. C acrescenta a variação procedural à superfície das paredes. Os controles de cor e intensidade atuam no cliente local.

Na raiz `xepa`, execute `python -m http.server 8764 --bind 127.0.0.1` e acesse `http://127.0.0.1:8764/ambientes/hubs/docs/abyssal-garden-preview.html`. Para cada variante, selecione A, B ou C e clique em **Medir 120 quadros**. A medição usa resolução de 960 × 540 e 20 quadros de aquecimento. Cada amostra mede a renderização até o retorno de `gl.finish()`. Essa sincronização inclui a espera pelos comandos WebGL e altera o ritmo normal de apresentação, por isso o tempo medido não equivale ao FPS da sala. O tempo até o primeiro quadro corresponde à abertura do visualizador compartilhado pelas três variantes.

Ao abrir o HTML diretamente pelo Explorador, a página exibe um link para o servidor local e outro para uma captura. O visualizador interativo precisa do endereço HTTP para carregar os módulos e o GLB. O fluxo do arquivo local para HTTP foi verificado no Edge com as três variantes e os controles de parede e luz.

O visualizador usa `GLTFLoader` e iluminação própria. A equivalência visual com a sala Hubs, o percurso com avatar, as colisões, permissões, sincronização e persistência ainda precisam de validação em uma sala experimental. O cliente Hubs estava no commit `0a77a79f8` durante a inspeção.

### Resultados da primeira execução

No Edge headless com SwiftShader, via Playwright, o visualizador abriu o GLB local em 4.347 ms até o primeiro quadro. O carregamento via HTTP local apresentou resets intermitentes, por isso a rodada comparativa usou acesso ao arquivo local pelo navegador de teste.

- [A — Referência](abyssal-garden-capturas/A.png) apresentou mediana de 1,8 ms, p95 de 5,2 ms e 58 draw calls.
- [B — Materiais e iluminação](abyssal-garden-capturas/B.png) apresentou mediana de 1,6 ms, p95 de 7,9 ms e 58 draw calls.
- [C — Shader procedural](abyssal-garden-capturas/C.png) apresentou mediana de 1,3 ms, p95 de 6,7 ms e 58 draw calls.

As três variantes mantiveram o mesmo número de draw calls. Uma rodada com renderização por software é insuficiente para atribuir as diferenças de tempo aos efeitos. O Playwright também alterou a cor de parede para `#ff0000` e a intensidade da luminária para `0` na variante C.

## Integração experimental no cliente Hubs

O commit `12406884e` do cliente adiciona um painel ao abrir uma sala com `?abyssal-garden=1` e encontrar a malha `ORIG__CombinedMesh021` com o material `concreto parede`. A aplica o material original, B habilita material PBR e luz, e C acrescenta a variação procedural. Os controles alteram apenas a renderização da sessão. Ao trocar de cena, o cliente restaura o material e remove a luz e o painel.

O Playwright verificou A/B/C, cor, intensidade, inserção do shader e limpeza em uma cena de teste com Three.js. Também verificou os dois formatos do evento de carregamento do Hubs. O parser Babel do contêiner validou a sintaxe do ponto de integração. Na tentativa de abrir a sala local `jppNfDz`, o cliente exibiu uma falha de conexão e registrou `jwt expired` antes de carregar a cena. Os relógios do host e dos serviços estavam alinhados. A validação com avatar requer uma sala acessível servida pela build experimental. Sincronização e persistência requerem estado compartilhado com autorização no servidor.

### Validação após reiniciar o Hubs

Após o reinício, a sala voltou a carregar. O Mutagen continuava desconectado do volume Docker, então a versão servida ainda era a anterior. Conferimos que o `hub.js` no volume coincidia com a base da branch, carregamos apenas os dois arquivos do commit experimental e confirmamos a recompilação do Webpack sem erros.

Na [sala Teste cidade com o experimento ativo](https://hubs.local:4000/jppNfDz/teste-cidade?abyssal-garden=1), o Playwright encontrou o painel e a parede `ORIG__CombinedMesh021` na cena publicada. A variante B aplicou o material PBR e intensidade 22. A variante C aplicou o gancho do shader. Os controles mudaram o material para vermelho e a intensidade para zero. Ao voltar para A, o cliente restaurou o material original e ocultou a luz experimental.

Também entramos com um avatar temporário. A zona de navegação `character` permaneceu carregada e a referência à malha de navegação foi preservada ao alternar A/B/C. A primeira posição foi coletada durante a inicialização do avatar, então essa rodada não permite separar o deslocamento causado pelo spawn do movimento por teclado. Falta testar a travessia da porta e o bloqueio nas paredes com o avatar já posicionado na galeria.
