# Serviço de ensaios de física da Xepa

O estudo “Comparar Jolt Physics FPS” convergiu para uma arquitetura híbrida. Ammo continua responsável pela física geral do Hubs. O skate usa Jolt por padrão para contato com o cenário durante a sessão de montaria. O frontend carrega o WASM versionado por demanda. O serviço de ensaios reaproveita o laboratório de corpos, as rotas na sala e o profiler do Admin. [Plano de adoção](PLANO-ADOCAO-HIBRIDA-JOLT-XEPA.md)

## Cenários versionados

- **Corpos rígidos.** O laboratório existente repete o mesmo volume de caixas em repouso e em movimento no Ammo e no Jolt. Serve para verificar passo, leitura de transformações e custo de mensagens. Os dados das rodadas anteriores mostram que diferenças no passo podem desaparecer na ida e volta.
- **Criação e remoção de corpos.** No mesmo laboratório, **Executar ciclos de caixas** mantém um Worker vivo e repete criação, empilhamento, adormecimento e descarte. A comparação exporta os tempos e a memória disponível de cada runtime. [Primeira série](resultados/ciclos-corpos-2026-12-01.md)
- **Objetos renderizados.** `node bin/testar-fisica-xepa.mjs objetos-renderizados <diretório-do-ammo> <arquivo.json>` compara criação e remoção de instâncias visíveis numa sala real. Usa Playwright, as mesmas formas nos dois motores e os Workers locais do laboratório. [Ensaio inicial](resultados/objetos-renderizados-2026-12-01.md)
- **Objetos no cenário.** `node bin/testar-fisica-xepa.mjs objetos-no-cenario <diretório-do-ammo> <arquivo.json>` ajusta colisores simples a uma parede e ao piso da cena e compara a resposta de 50 caixas ao mesmo impulso. [Protocolo](resultados/objetos-no-cenario-2026-12-01.md)
- **Skate.** O Jolt assume as consultas de piso, rodas, rampas e muros durante a montaria. A opção `?xepaSkate=three` força a referência, com as mesmas regras de aceleração, impulso, gravidade, animação e pontuação. Validar montagem, impulso curto e sustentado, ré, curva, ollie, shove-it, aterrissagem, desmonte e remontagem. Fixar a mesma cena, revisão, posição de partida e comandos. Teste unitário de contato com `node scripts/test-xepa-skate-jolt.mjs` no cliente.
- **Carga concorrente por local.** `XEPA_JOLT_ROUTES=1` usa as rotas da OmniCloud, Gallery e pista para comparar custo adicional do Worker enquanto a sala renderiza. Essa série serve como controle de carga e não prova paridade de gameplay.
- **Colisores por zona.** `node bin/testar-fisica-xepa.mjs colisores-por-zona <arquivo.json>` compara zonas residentes e ativação seletiva, com mundos separados e compartilhados. Valida a disponibilidade do contato durante a troca e a remoção dos colisores. [Primeiro ensaio](resultados/colisores-por-zona-2026-12-01.md)
- **Ativação em lotes.** `node bin/testar-fisica-xepa.mjs colisores-em-lotes <arquivo.json>` compara montar uma zona inteira na passagem e preparar cinco lotes de 50 colisores antes dela. Verifica que a zona atual continua consultável durante cada lote.
- **Transições reais.** `node bin/testar-fisica-xepa.mjs transicoes-reais <arquivo.json>` registra posições, intervalos de quadro, visibilidade de zonas, recursos do renderizador e contagem de corpos registrados pelo Hubs nas passagens da OmniCloud e Gallery.
- **Reentrada na portaria.** `node bin/testar-fisica-xepa.mjs omni-reentrada <arquivo.json>` alterna recarga e reutilização do pacote visual em passagens reais. Confere que a zona some na saída, reaparece em retorno rápido e é carregada novamente após expirar. `?xepaOmniReuse=0` seleciona a referência.

## Operação

Na raiz da composição, execute `node bin/testar-fisica-xepa.mjs` para listar o catálogo. O cenário `skate-na-sala` aceita o URL da sala e o caminho do JSON. Ele usa Playwright e requer uma cena com as malhas da pista. O cenário `corpos-rigidos` inicia o servidor local e mostra a URL do laboratório. O cenário `carga-na-sala` aceita diretório de Ammo e caminho do JSON. `XEPA_PLAYWRIGHT` permite apontar para uma instalação existente do Playwright nos ensaios automatizados de sala.

Com `XEPA_SKATE_FALLBACK=1`, o runner de skate bloqueia o WASM e verifica a montagem com Three.js no caminho padrão. [Validação da adoção](resultados/skate-jolt-padrao-2026-12-01.md)

Cada ensaio registra cenário, versão/build, condição, ordem, repetição, cena, resolução, dispositivo, cache e ocupação. A automação salva amostras em JSON. A coleta autenticada de tempo de quadro usa **Admin → Desempenho**. O relatório versionado vincula as amostras, as capturas do Admin quando disponíveis e a decisão. Para promoção, use três repetições por condição com ordem alternada, paridade de gameplay e P95/P99 de quadro no dispositivo-alvo. [Contrato do profiler](CONTRATO-MEDICOES-PROFILER-XEPA.md)

## Próximas hipóteses do estudo

1. **Streaming de física por zona.** Prioridade da próxima rodada, dada a OmniCloud progressiva e as galerias. Medir pico de P99 e memória ao ativar e descarregar colisores, com a mesma travessia e a geometria fixa entre variantes.
2. **Objetos sob carga na sala.** Reaproveitar o Worker de caixas e acrescentar criação e remoção repetida, empilhamento e comparação de sleeping. Conferir a estabilidade do solver e da memória antes de comparar capacidade por FPS.
3. **Controlador de personagem.** Comparar Hubs/NavMesh com candidatos Jolt e Rapier em circuito de degraus, rampas, apertos, quedas e plataformas móveis. A métrica de física precisa incluir custo de integração e qualidade de contato.
4. **Construção e mecanismos.** Exercitar edição de colisores, sincronização e restrições, começando por portas, plataformas e peças empilháveis. Testar multiplayer antes de decisões de persistência.

Para desktop e mobile, separar testes rápidos de aceitação, A/B de promoção e sessões sustentadas com observação térmica. A frequência física, o orçamento de quadro e os níveis de ocupação devem ser fixados por cenário.
