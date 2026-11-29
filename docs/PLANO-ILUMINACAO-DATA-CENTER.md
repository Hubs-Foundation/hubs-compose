# Iluminação da sala dos servidores

**27 de novembro de 2026 · Piloto v4**

1. **Controlar a referência.** Usar a sala local `nmSKpn8`, o GLB dos racks da publicação v5 e a build com a atualização automática dos monitores a 1 Hz. O [perfil dos racks](PERFIL-RACKS-DATA-CENTER-2026-11-27.md) encontrou picos de GPU ligados às telas, então a frequência deve ser a mesma nos dois lados da comparação.
2. **Melhorar a leitura dos racks.** Clarear as partes de grafite, recuperar o contraste com a borracha, reduzir o azulado do alumínio e reforçar a emissão de duas fibras e do material de tela estática que já existe no pacote. O LED turquesa já tem emissão própria. Alterar apenas constantes em materiais existentes e preservar a geometria, o número de primitivas e o arquivo de origem.
3. **Comparar no Hubs.** Substituir a resposta do pacote dos racks somente no navegador de teste. Comparar caminhadas e corridas a partir de `x=344, z=127`, observar soleira, interior e cena residente, e conferir a composição visual nas capturas. A interceptação desativa o cache HTTP do Playwright. O GLB B é servido pelo próprio teste, então a comparação durante a entrada inclui caminhos de entrega diferentes. Comparar preferencialmente a janela residente para avaliar o custo contínuo. A publicação deve aguardar uma rodada equivalente no dispositivo móvel alvo.
4. **Testar a luz do corredor em outra variante.** Usar o arquivo Blender da versão 3.2.7 para assar a contribuição quente das luminárias no piso e avaliar as sombras de contato. Preparar um segundo conjunto de UVs na malha publicada, empacotar a textura em um formato que o carregador aceite e verificar `MOZ_lightmap` no Hubs. Medir separadamente o peso e o custo do lightmap. Estender às paredes se a composição do piso justificar.
5. **Avaliar animação depois do visual estático.** Se for necessário animar LEDs novos, testar um uniforme de tempo no material emissivo e medir a primeira compilação. Os pulsos existentes já são animados e instanciados.

## Variante de materiais

O GLB de controle tem 6.676.392 bytes, 20 materiais e zero imagens. O candidato tem 6.676.004 bytes e altera nove materiais. A diferença de 388 bytes vem da serialização do JSON. A comparação estrutural confirmou que todo o conteúdo fora da lista de materiais é igual e que o bloco binário é idêntico byte a byte.

SHA-256 do candidato: `58fc66481f704f0e57f953ac30bf335ebeb950bad7d806aa9efcda9d3fb8b798`.

```powershell
python bin/gerar-iluminacao-racks.py rack-publicado.glb rack-iluminacao-v1.glb
New-Item -ItemType Directory -Force resultados
node bin/testar-iluminacao-racks.cjs rack-iluminacao-v1.glb resultados 3
```

A referência é o arquivo `5b6bd97a-6199-44b2-817c-7d3f2788e4d2.glb` da [publicação v5](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v5.md). O gerador verifica o SHA-256 da entrada e recusa sobrescrever a saída.

### Resultado na GTX 650

Chrome headless, ANGLE/D3D11 e viewport de 1472 × 769. Três caminhadas e três corridas por variante, alternando a ordem entre rodadas. As capturas mostram grafite mais quente e recortes mais legíveis. A superfície do piso continua com o mesmo material nesta comparação.

- **Caminhada, medianas de p95/p99 em ms.** Soleira 33,4/116,7 → 33,5/149,9. Interior 33,4/66,7 → 33,5/50,0. Sala residente 33,4/50,1 → 50,0/66,7.
- **Corrida, medianas de p95/p99 em ms.** Soleira 50,0/100,1 → 33,4/100,0. Interior 33,5/66,7 → 33,4/50,0. Sala residente 33,4/66,7 → 33,4/50,1.

O p95 no interior ficou em torno de 33,4 ms nas duas versões. Os resultados da soleira e da sala residente variaram conforme a passagem. A amostra da soleira é curta e a forma de servir o pacote é diferente entre A e B. O teste sustenta a comparação visual. A confirmação de estabilidade em mais dispositivos continua pendente.

## Bake do piso

Na cópia local da base exportada do piloto, o piso `V2_Piso_interior.001` está na base da cidade, com apenas `TEXCOORD_0`. Os oito nós das luminárias dos racks têm transformação e metadados, mas não declaram luzes glTF. Na fonte Blender, os oito objetos são luzes.

O bake foi executado em Cycles no Blender 5.2.3 sobre a malha `V2_Piso_interior` da fonte 3.2.7. O script criou UV planar em memória, isolou as oito luzes, aqueceu a contribuição, reativou as sombras e calculou luz difusa direta e indireta sem gravar a cor do piso na textura. O EXR intermediário de 512 × 512 ficou em 3.154.338 bytes, com pico de 2,3843 no canal vermelho.

O empacotador confirmou a correspondência dos limites da malha Blender com o piso publicado, recriou a UV em `TEXCOORD_1` e gerou um PNG linear de 157.826 bytes. A base candidata cresceu 159.256 bytes, cerca de 0,20%, e tem SHA-256 `42a2d868c33c49cff39d96ddb8a7cbf49f2ad6483595e721ccf5815ab06ed49a`.

### Teste da variante combinada

O piloto abriu com a build `hub-15e997ade8ede8e967f0.js`. Com os dois GLBs candidatos, o teste encontrou `material.lightMap` e `uv2` no piso visível durante a caminhada e a corrida. A base foi servida por HTTPS local na porta 3000, permitida pela política da sala. A publicação continuou servindo os ativos de referência para as demais sessões.

- **Uma caminhada.** P95 de referência → candidato de 16,9 → 16,8 ms na soleira, 33,3 → 16,8 ms no interior e 16,8 → 16,8 ms após a travessia.
- **Uma corrida.** P95 de referência → candidato de 33,3 → 16,7 ms na soleira, 33,3 → 16,8 ms no interior e 16,8 → 16,8 ms após a travessia.

A contribuição do piso ficou sutil na vista central. A mudança visível mais clara foi no acabamento dos racks. Com uma passagem por condição e os arquivos entregues por caminhos diferentes, o ensaio confirma compatibilidade e funcionamento da variante combinada. Os tempos não isolam o custo do lightmap. Antes de promover, comparar o mesmo candidato de racks com e sem o lightmap, fixar enquadramentos nos corredores laterais e repetir no dispositivo móvel alvo.

```powershell
blender -b ../assets/data_center/versions/omnicloud-3.2.7/omnicloud_3_2_7.blend --python-exit-code 1 --python bin/assar-luz-piso-racks.py -- luz-piso-racks.exr
blender -b ../assets/data_center/versions/omnicloud-3.2.7/omnicloud_3_2_7.blend --python-exit-code 1 --python bin/empacotar-lightmap-racks.py -- base-publicada.glb luz-piso-racks.exr base-lightmap.glb
node bin/testar-iluminacao-racks.cjs rack-iluminacao-v1.glb resultados-lightmap 1 base-lightmap.glb
```

### Lightmap isolado na vista lateral

Mantive os materiais candidatos dos racks e a câmera fixa, com a sala já carregada. Alternei somente `material.lightMap` do piso após aquecer as duas variantes do shader. Duas sessões na GTX 650, com três janelas de 4,5 s por condição em cada sessão.

- O p95 mediano foi **50,0 ms com e sem o mapa** nas duas sessões. O p99 mediano foi 66,5 → 83,3 ms na primeira sessão e 66,6 → 50,4 ms na segunda. A contagem de draw calls foi igual dentro de cada sessão. Esse ensaio mede a cena residente no desktop.
- Os três raios lançados sobre o piso atingiram a malha com o bake. Na segunda sessão, a diferença máxima por canal foi de 2 em 255 em uma região de 30.003 pixels do piso, com média de 0,83 para o maior desvio entre canais em cada pixel.
- O ganho visual atual é pequeno para carregar o mapa na base da cidade. Manter a base com lightmap como candidata de bancada. Para o próximo ensaio, testar oclusão de contato assada em torno das bases dos racks, preservando a cor do piso e comparando com os mesmos materiais. Avaliar rugosidade diferenciada e reflexo estático no alumínio em outra rodada.

```powershell
node bin/testar-iluminacao-racks.cjs rack-iluminacao-v1.glb resultados-isolado 1 base-lightmap.glb --isolar
```

## Oclusão de contato no grupo B

O Cycles assou a oclusão na face superior do piso, com alcance de 0,85 m. O recorte na região do grupo B deixa o restante do mapa branco, com transição suave nas bordas. O material preserva a textura de cor e usa `occlusionTexture` em `TEXCOORD_1`, com intensidade de 0,75. A variante foi gerada a partir da base publicada, sem o lightmap do teste anterior.

O mapa de 1.024 × 1.024 tem 8.399 texels abaixo de 0,85 e ocupa 31.137 bytes em PNG. O GLB cresceu 32.552 bytes. Validação no Three.js do Hubs com o mapa ligado e desligado no mesmo material, preservando a geometria e a vista.

Na vista próxima do grupo B, com os racks residentes, a GTX 650 apresentou p95 mediano de 33,4 ms nos dois casos e p99 de 33,5 → 50,0 ms. Foram três janelas de 4,5 s por condição em uma sessão e 1.575 draw calls em ambas. A diferença de p99 precisa de repetição para atribuir custo ao mapa.

Na região inferior das capturas (x 4–1260, y 514–650), o maior desvio por canal foi 9 em 255. A média do maior desvio por pixel ficou em 0,35. O contraste de contato ficou discreto. Manter como variante de bancada e usar enquadramento próximo antes de decidir qualquer expansão. A medição ainda não cobre celular.

```powershell
blender -b ../assets/data_center/versions/omnicloud-3.2.7/omnicloud_3_2_7.blend --python-exit-code 1 --python bin/assar-luz-piso-racks.py -- ao-racks-b.exr --ao
blender -b ../assets/data_center/versions/omnicloud-3.2.7/omnicloud_3_2_7.blend --python-exit-code 1 --python bin/empacotar-lightmap-racks.py -- base-publicada.glb ao-racks-b.exr base-ao-b.glb --ao
node bin/testar-iluminacao-racks.cjs rack-iluminacao-v1.glb resultados-ao 1 base-ao-b.glb --isolar-ao
```

## Rugosidade e reflexo no gabinete CDN

O teste fixou a câmera na frente do gabinete CDN e alternou três materiais apenas na peça de alumínio. A referência usa rugosidade de 0,70. O segundo tratamento reduz para 0,38. O terceiro mantém 0,38 e recebe um mapa de ambiente de 128 pixels por face, capturado uma vez no interior da sala com o próprio gabinete oculto. A intensidade do reflexo é 0,8 no `MeshStandardMaterial`. A captura e os materiais foram descartados ao encerrar a sessão.

- A rugosidade sozinha mudou até 3 níveis por canal em uma região de 438.151 pixels no painel. Com o reflexo, o desvio chegou a 14 níveis. O reflexo aparece sobretudo nas faixas de alumínio e o ganho no conjunto continua discreto.
- Na GTX 650, três janelas de 4,5 s por tratamento deram medianas de p95/p99 de 50,0/50,5 ms na referência, 50,0/50,2 ms com rugosidade e 33,9/50,0 ms com reflexo. A contagem foi de 1.137 draw calls nas três condições. A amostra é insuficiente para atribuir a oscilação de p95 ao material. As janelas começaram após o aquecimento e excluem a captura do mapa.
- A chamada de captura do cubemap demorou cerca de 3,0 s na CPU, incluindo espera síncrona do renderer. Caso o reflexo avance, preparar o mapa fora do jogo e medir a entrega, o primeiro uso e o efeito visual no enquadramento normal de jogo. O ensaio usou a qualidade alta do desktop e não incluiu celular.

```powershell
node bin/testar-iluminacao-racks.cjs rack-iluminacao-v1.glb resultados-reflexo --reflexo
```

## Versão estabilizada para validação

A versão [rack-iluminacao-v1](insumos/rack-iluminacao-v1.glb) fixa os nove materiais da primeira variante. SHA-256 `58fc66481f704f0e57f953ac30bf335ebeb950bad7d806aa9efcda9d3fb8b798`. O A/B anterior à promoção usou a base de SHA-256 `ee9607efc64a3eb214bca74cfdbce56acd54e861c75f488082826451c13cf500`. Os protótipos de lightmap, AO e reflexo ficam na bancada.

Para comparar, servir os dois GLBs dos racks pelo mesmo interceptor, em contextos novos do Chrome. A bancada percorre soleira e interior caminhando e correndo e mede mais 4,5 s com a cena residente. FPS é a quantidade de intervalos de `requestAnimationFrame` dividida pelo tempo observado em segundos. P95 e p99 são percentis do tempo entre quadros em milissegundos. As rodadas intercalam A e B na mesma máquina e build. A comparação mede a cena no desktop e o primeiro uso dos materiais. A entrega em rede de cada GLB e dispositivos móveis requerem medições próprias.

```powershell
$env:XEPA_TEST_RACK_REFERENCE = (Resolve-Path ./rack-publicado.glb).Path
$env:XEPA_TEST_RACK_FILE = '5996ed44-580d-4153-a385-caa2b95cf9d2.glb'
New-Item -ItemType Directory -Force resultados-fps
node bin/testar-iluminacao-racks.cjs docs/insumos/rack-iluminacao-v1.glb resultados-fps 3
node bin/testar-iluminacao-racks.cjs docs/insumos/rack-iluminacao-v1.glb resultados-fps --fps-fixo
```

### Contagem de FPS na GTX 650

Chrome headless, ANGLE/D3D11, 1472 × 769, build `hub-15e997ade8ede8e967f0.js`. Doze travessias válidas. Abaixo, cada par mostra a mediana de três passagens, referência → candidata.

- **Caminhada.** Soleira 54,2 → 53,6 FPS, interior 57,5 → 58,0 FPS e cena residente 57,3 → 55,3 FPS. P95 de quadro de 33,3 → 33,3 ms, 17,0 → 16,8 ms e 16,9 → 33,3 ms, respectivamente.
- **Corrida.** Soleira 52,2 → 47,2 FPS, interior 52,1 → 55,1 FPS e cena residente 53,8 → 55,1 FPS. P95 de quadro de 33,2 → 33,4 ms, 33,4 → 33,3 ms e 33,3 → 33,3 ms, respectivamente.

O p99 na soleira subiu de 66,7 para 83,5 ms caminhando e de 83,3 para 100,5 ms correndo. O trecho tem janelas curtas, sensíveis ao instante da revelação. O teste de câmera fixa separa o custo dos materiais residentes da travessia.

Na mesma sessão, com a câmera fixa e somente os nove valores de material alternados, a mediana foi **57,8 → 57,6 FPS**. O p95 ficou em **16,8 ms**, o p99 em **33,4 ms** e o renderer registrou **937 draw calls** nos dois estados. Foram três janelas de 4,5 s por estado. Isso sustenta a estabilidade dos materiais residentes na GTX 650. A queda de FPS medida na soleira durante a corrida permanece em aberto, assim como a validação em celular.

## Publicação no piloto local

Em 27 de novembro de 2026, a [sala piloto `nmSKpn8`](https://hubs.local:4000/nmSKpn8/xepa-piloto-data-center-v4) passou da cena `XQLMReZ` para a revisão `964kMxm`. O [publicador](../bin/publicar-iluminacao-racks.exs) promoveu o pacote validado e registrou a revisão anterior no Reticulum para reversão.

- [GLB dos racks publicado](https://hubs.local:4000/files/5996ed44-580d-4153-a385-caa2b95cf9d2.glb), 6.676.004 bytes, SHA-256 `58fc66481f704f0e57f953ac30bf335ebeb950bad7d806aa9efcda9d3fb8b798`.
- [Base da cena publicada](https://hubs.local:4000/files/279362db-9726-4aa2-82cf-ab2a76427bc5.glb), SHA-256 `49af018b098b7462361fb5921662f952ad6a2c7601dd4caf24c5738aa72e861e`.

Os dois endereços retornaram HTTP 200 e os hashes conferiram. A comparação byte a byte identificou uma única diferença na base em relação à publicação anterior, a URL de `dc-sala-racks`. A revisão anterior aponta para a base `61a6c29a-20b6-45d8-90f8-b8e7070c86bb`.

Em uma travessia de verificação sem interceptação, o Chrome entrou na sala, carregou os racks e recebeu 6.676.004 bytes com o SHA-256 esperado. Essa passagem confirma a entrega em jogo. O A/B da seção anterior permanece a referência de desempenho.

As práticas que podem ser reaplicadas em outras cenas estão no [Guia de iluminação e desempenho no Hubs](GUIA-ILUMINACAO-E-DESEMPENHO-HUBS.md).

## Revisão da soleira após a publicação

Em 28 de novembro de 2026, a bancada repetiu três corridas por GLB na GTX 650, com a build `hub-bbe67256f24a0cc40a2d.js` e a mesma entrega interceptada nos dois estados. Os hashes dos dois pacotes conferiram. A visibilidade do grupo dos racks foi registrada no primeiro quadro em que o grupo apareceu como visível.

- **Soleira.** A mediana passou de 57,4 para 58,7 FPS. O p95 permaneceu em 16,8 ms e o p99 passou de 50,1 para 33,4 ms.
- **Interior e cena residente.** A mediana passou de 59,0 para 60,0 FPS no interior e ficou em 59,3 FPS após a travessia nas duas versões.
- **Revelação.** O grupo ficou visível entre `z=155,01–157,05` na referência e `z=155,97–157,37` na publicada.

A queda anterior na soleira não se repetiu nessa build. Como a build mudou e a amostra é curta, o resultado vale para o piloto atual e não identifica a causa da queda original. Manter a versão publicada e concluir a validação em celular físico antes de reutilizar a configuração como padrão para outras salas. O teste em celular deve incluir a entrada nos racks, a cena residente, a leitura de painéis e LEDs, e os controles das telas.

```powershell
$env:XEPA_TEST_RACK_REFERENCE = (Resolve-Path ./rack-publicado.glb).Path
$env:XEPA_TEST_RACK_FILE = '5996ed44-580d-4153-a385-caa2b95cf9d2.glb'
$env:XEPA_TEST_RUN_ONLY = '1'
New-Item -ItemType Directory -Force resultados-soleira
node bin/testar-iluminacao-racks.cjs docs/insumos/rack-iluminacao-v1.glb resultados-soleira 3
Remove-Item Env:XEPA_TEST_RUN_ONLY
```
