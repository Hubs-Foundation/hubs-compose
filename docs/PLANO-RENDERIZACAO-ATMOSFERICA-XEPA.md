# Roadmap de renderização atmosférica da Xepa

Fonte: [Comparar estilos cromáticos](https://chatgpt.com/c/6b0b354a-a73c-83e8-8ae2-66abfd8e6385). A direção de arte usa violeta e índigo no degradê em direção ao preto. Fog controla a transição visual. Culling reduz a renderização de decoração distante. LOD troca a geometria. Streaming controla a presença dos pacotes na memória.

## Estado inicial e ordem de execução

1. **Fog cromático e skybox.** O cliente já aceita fog linear e exponencial de cor uniforme, fundo e skybox. O piloto usa uma faixa índigo no meio do fog e céu procedural com horizonte quase preto.
2. **Distance culling.** O carregador já controla a visibilidade de proxies, subzonas e residentes. Para a cena fixa, acrescentar culling por distância somente nas malhas decorativas marcadas pelo autor.
3. **LOD.** O carregador do Hubs já integra `MSFT_lod`. O piloto da Cidade X também troca silhueta por detalhe via streaming. Reutilizar esses caminhos e conferir os níveis em um GLB piloto com o mesmo enquadramento.
4. **Perfis.** O Hubs já usa preferência de qualidade de materiais. Testar distâncias manualmente com perfis básico, avançado e desktop antes de sugerir valores padrão para cada sala.
5. **Qualidade adaptativa.** Calibrar depois do A/B em celular. Medir tempo de quadro com janela, histerese e intervalo entre mudanças. Começar pelas distâncias e conservar visibilidade das rotas.
6. **Streaming.** O [piloto publicado do Data Center](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v5.md) já separa três GLBs. O [plano da Cidade X](PLANO-CIDADE-POR-ZONAS.md) documenta descarregamento, silhuetas e recuperação de falhas. Medir memória e ampliar por zona conforme os resultados.
7. **Pré-carregamento.** O manifesto já permite solicitar o detalhe ao se aproximar, usando distância ou `loadBounds`. Ajustar os limites com rede lenta e um percurso real. Agendamento preditivo e orçamentos de downloads ficam para depois da medição.

## Comparação na Xepa Gallery

Usar a mesma revisão do GLB, câmera, resolução, percurso e participantes. Rodar controle, atmosfera, culling e combinação. Medir três repetições por condição em desktop e celular, com cache frio para bytes/tempo até jogar e com a cena aquecida para FPS, P95 de quadro, draw calls, triângulos, memória e tempo de GPU quando disponível. Registrar versão do cliente e do GLB. Conferir leitura das obras e sinalização, acesso, colisão, teleporte e retorno após atravessar os limites. Os números anteriores são [referência histórica](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v1.md).

## Piloto no cliente local

A evolução aprovada está no commit `6127103f4` do cliente Hubs em `services/hubs` e é a atmosfera ativa da sala. Ela tinha ficado atrás de `?xepaFog`, então a sala sem esse parâmetro voltava ao fundo da cena publicada.

- Sala sem parâmetros: céu procedural e fog do perfil `advanced`.
- Controle da cena original com `?xepaFog=0`.
- Culling com `?xepaCull`. O culling continua opcional.
- Perfil explícito com `?xepaProfile=basic`, `advanced` ou `desktop`.

Os perfis fornecem início e fim do fog em metros. `basic` usa 120/700, `advanced` usa 165/800 e `desktop` usa 210/915. O perfil padrão do piloto é `advanced`. O culling usa a distância da câmera à caixa envolvente da malha. A malha sai da renderização a partir do fim do fog mais 8 m e volta no limiar do fog. A troca preserva o valor original das camadas de renderização.

A chegada em frente à OmniCloud está em `(344, 134)` no plano XZ e a chegada da Xepa Gallery está em `(0, 85)`. A distância horizontal é `√(344² + 49²) = 347,47 m`. Com a câmera voltada para a galeria, a curva `smoothstep` deixa cerca de 66%, 80% e 90% da contribuição da cor do material a essa profundidade nos perfis básico, avançado e desktop, respectivamente. A contribuição restante é a da atmosfera. Isso dá margem para ler a fachada e as cores existentes no corredor, inclusive quando o modo adaptativo desce para o perfil básico.

Na recalibração de 29/11/2026, o cliente local compilou e o Chrome confirmou o perfil avançado com 130/630 m. Uma captura com câmera na altura de 1,8 m na chegada da OmniCloud, voltada para a Xepa Gallery, mostrou os acentos ciano e volumes magenta da cena. As coordenadas da câmera foram estimadas a partir dos pontos de chegada do Hubs.

O céu usa um degradê procedural e conserva o mapa de reflexos da cena. A névoa ganha uma faixa ameixa no meio da transição e converge para o horizonte magenta quase preto. O céu tem estrelas fixas com intensidade decrescente perto do horizonte e um disco de pôr do sol baixo e discreto de um lado. A versão atual controla a cor pela distância. O roadmap reserva variação por altura e região para depois da avaliação visual.

O skyline distante é desenhado na mesma textura do céu. São grupos descontínuos de silhuetas baixas com acentos ciano e magenta. Uma faixa ameixa ligeiramente mais clara acima dos telhados separa o contorno do céu. A silhueta de fundo dispensa geometria e downloads adicionais. Os prédios da cena e seus pacotes existentes continuam sujeitos às regras de carregamento da sala. As estrelas têm menos de 1,2 px na textura de 2048 × 1024 e perdem intensidade ao se aproximar do horizonte.

Acrescente `&xepaAdaptive` para testar mudanças de perfil durante a visita. Com o avatar na sala, o piloto diminui um nível após uma janela de 5 s acima de 27 ms por quadro em média. A subida requer duas janelas abaixo de 19 ms e respeita o perfil inicial como teto. Medir primeiro com perfis fixos para manter comparáveis as condições do A/B.

O script abaixo prepara uma cópia do GLB local da entrada reconstruída para uma sala experimental. Informe o caminho da sua cópia desse GLB e use o mesmo arquivo gerado em todas as variantes. Ele marca as copas e troncos de seis árvores fora da zona que já usa streaming. Em outros cenários, use o extra glTF booleano `xepaDistanceCull` somente em malhas decorativas estáticas, sem filhos, interações ou dependência de navegação.

```powershell
python bin/preparar-atmosfera-gallery.py docs/insumos/xepa-gallery-entrada-reconstruida.glb xepa-gallery-atmosfera.glb
```

## Execução em 28/11/2026

- Webpack recompilou o cliente do Hubs local e `npm run check` passou no contêiner.
- O verificador do GLB encontrou exatamente 12 marcações novas. O JSON fora dessas marcações e o conteúdo dos chunks binários são idênticos aos da entrada reconstruída.
- O Chrome headless abriu a sala local da Xepa Gallery nas variantes controle e piloto, com a navmesh disponível. O piloto expôs o fundo procedural, o shader cromático e os limites 40/120 m. Seis copas da cena foram marcadas na sessão do navegador. O controle manteve as seis na camada original. O piloto retirou as seis das camadas de renderização à distância, restaurou a primeira ao aproximar a câmera e recuperou todas ao desvincular a cena. A lógica adaptativa passou com séries controladas de quadros lentos e rápidos.
- O benchmark completo ainda precisa de três repetições por variante, um celular real e uma versão de galeria com níveis `MSFT_lod` produzidos para o ensaio. O smoke test usa renderização por software e serve para verificar funcionamento. A aprovação visual, o ganho de FPS, a memória e o tempo de GPU continuam em aberto.
