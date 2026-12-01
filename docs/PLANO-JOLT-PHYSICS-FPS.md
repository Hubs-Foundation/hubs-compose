# Experimento de FPS com Jolt Physics

A decisão atual está no [plano de adoção híbrida](PLANO-ADOCAO-HIBRIDA-JOLT-XEPA.md).

**1 de dezembro de 2026**

O chat “Comparar Jolt Physics FPS” propõe comparar motores com uma carga controlada. O Hubs da Xepa já usa Ammo/Bullet via `three-ammo` em Worker. A primeira comparação será entre Ammo e Jolt single-thread, ambos em Workers, para medir o motor e o custo de sincronizar os corpos em condições equivalentes.

1. Versionar o módulo e o WASM junto do cliente. Validar a inicialização a partir dos arquivos locais. No protótipo de navegador, carregar o módulo e o WASM da mesma origem somente quando a opção explícita de laboratório estiver ativa. Conferir as requisições com acesso a CDN bloqueado e com cache frio.
2. Montar um ensaio de corpos rígidos com a mesma cena, colisores, gravidade, passo de simulação e transferência de transformações. Comparar 0, 50, 100, 250 e 500 corpos em repouso e em movimento, registrando falhas de colisão e estabilidade. Medir o passo dentro do Worker e a sincronização no thread principal separadamente. O profiler do Hubs já mede o trabalho de física no thread principal.
3. Repetir o A/B na sala piloto de Data Center `nmSKpn8`, a partir da release local 1.1.0-rc.1. Fixar a revisão da cena, câmera ou percurso, máquina, navegador, buffer, modo gráfico, cache e ocupação. Alternar a ordem e fazer pelo menos três repetições por condição. Registrar separadamente entrada a frio, travessia e regime estável.
4. Usar P95 do tempo de quadro como critério principal com orçamento inicial de 16,67 ms para 60 FPS. Investigar uma piora de P95 que exceda 5% da referência, observando a dispersão entre repetições, P99 e FPS médio. Para sustentar um ganho, exigir melhora repetida no custo de física ou no tempo de quadro sem perda de estabilidade. Registrar bytes, tempo até interação e cobertura da GPU quando disponíveis.
5. Salvar e reabrir as capturas em **Admin → Desempenho**. Vincular os IDs e o resultado de cada repetição em `docs/resultados/`, conforme o [contrato da Xepa](CONTRATO-MEDICOES-PROFILER-XEPA.md). O A/B começa com uma nova referência Ammo coletada pelo mesmo protocolo.

## Início

A branch `codex/experimento-jolt-fps` parte do candidato 1.1.0-rc.1 na composição e no cliente. O cliente inclui Jolt Physics.js 1.1.2, com o WASM separado e a licença MIT, em `services/hubs/public/__xepa-jolt/`. O teste `node scripts/test-xepa-jolt-local.mjs`, executado no cliente, valida a inicialização sem servidor ou CDN. A medição de FPS depende do protótipo de navegador e das capturas A/B.

O laboratório isolado de navegador já executa os dois motores. No cliente, rode `node scripts/jolt-lab/serve.mjs`, abra a URL de loopback exibida e clique em **Executar Ammo × Jolt**. O servidor usa o Ammo instalado pelo lockfile. Se a instalação do cliente estiver incompleta, passe como argumento o diretório com `ammo.wasm.js` e `ammo.wasm.wasm` da revisão de Ammo indicada no lockfile. O laboratório permite baixar as amostras ao terminar. [Resultado do primeiro ensaio](resultados/jolt-worker-2026-12-01.md)

A segunda rodada validou a leitura direta das poses e acrescentou um ensaio de carga concorrente no lobby `mGXpv4X`. A sala prevista `nmSKpn8` retornou `closed`. A validação da troca do motor, com travessia e coleta no Admin, permanece pendente. [Resultado da segunda rodada](resultados/jolt-poses-e-verificacao-sala-2026-12-01.md)

A sala Laboratório Jolt FPS `SqDQEUc` usa a revisão de cena `964kMxm`. Com `XEPA_JOLT_ROUTES=1`, o runner `bin/medir-carga-jolt-lobby.mjs` alterna Workers de Ammo e Jolt enquanto o navegador executa comandos de movimento em pontos da OmniCloud, Xepa Gallery e pista de skate. Em cada variante, a navegação, os contatos do skate e os corpos nativos continuam a usar a implementação do Hubs. O comparativo mede carga paralela de corpos de teste enquanto a cena renderiza.
