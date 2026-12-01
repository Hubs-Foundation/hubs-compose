# Criação e remoção repetida de corpos rígidos

**1 de dezembro de 2026 · Ensaio sintético no navegador**

Chrome headless 158.0.8127.37 no Windows, Core i7-4790K, perfil novo e servidor de loopback. Usamos o Ammo da revisão `a38109e87e300c820da14c9615be379caf03d77a` e o Jolt Physics.js 1.1.2 single-thread da branch. O navegador carregou os assets do servidor local, sem requisições externas observadas. O ensaio isolado não renderiza a simulação. Sala, viewport 3D, GPU e ocupação não se aplicam.

Em cada condição, o mesmo Worker e o mesmo piso permaneceram por oito ciclos. Cada ciclo criou 50 ou 500 caixas em pilhas de cinco, avançou 240 passos de 1/60 s com adormecimento habilitado e removeu os corpos. A forma da caixa foi reutilizada. As primeiras criações entram na amostra da criação. O carregamento do módulo e a inicialização do Worker ficam fora. Foram três rodadas por motor e quantidade, em ordem alternada, totalizando 96 ciclos e 23.040 passos. Medimos duração de criação e remoção do lote, passos individuais, contagem ativa e memória exposta pelo runtime. Para referência, um quadro a 60 FPS tem 16,67 ms. Estes tempos correspondem ao Worker, sem medição de FPS da sala.

## 500 caixas

Valores em ms, por rodada de 1 a 3. O P95 de lote coincide com o máximo de oito amostras por rodada pelo método de posto mais próximo.

- **Criação, P95.** Ammo 4,6 / 3,9 / 4,7. Jolt 3,5 / 3,9 / 3,9.
- **Remoção, P95.** Ammo 3,8 / 2,9 / 3,1. Jolt 0,5 / 1,2 / 0,6. As medianas de remoção foram 1,6 / 1,5 / 1,5 no Ammo e 0,2 / 0,2 / 0,2 no Jolt.
- **Passo, P95.** Ammo 3,0 / 2,3 / 2,9. Jolt 2,2 / 2,2 / 2,4. O P99 foi 4,0 / 2,8 / 4,7 e 2,9 / 3,1 / 3,5, respectivamente. As distribuições incluem a fase de repouso, e as políticas de adormecimento podem dar durações diferentes às fases.

Com 50 caixas, os P95 ficaram entre 0,6 e 1,1 ms na criação, 0,2 e 0,6 ms na remoção e 0,3 e 0,4 ms no passo. Ambos os motores terminaram todos os ciclos com zero corpos ativos antes da remoção e zero corpos dinâmicos registrados pelo adaptador após ela. O contador nativo do Jolt também confirmou o piso como único corpo remanescente. Todas as transformações foram finitas, com as alturas entre 0,35 e 8 m. O topo final observado foi cerca de 4,50 m no Ammo e 4,47 m no Jolt.

O heap reservado do WASM permaneceu em 64 MiB no Ammo e 128 MiB no Jolt durante os ciclos. Isso mede capacidade reservada. No Jolt, a diferença de espaço livre após remover 500 caixas se estabilizou em 180.248 bytes do segundo ao oitavo ciclo. O build do Ammo disponibilizou a capacidade do heap, sem contador de bytes livres comparável. Um ensaio de oito ciclos serve como verificação curta de retenção e não sustenta uma conclusão de ausência de vazamento.

## Decisão

O descarte de 500 corpos foi o ganho mais consistente do Jolt neste recorte. Vale testar uma estação de objetos temporários na sala para avaliar o pico de quadro de criação e remoção, incluindo a sincronização de instâncias e o render. O ensaio anterior de passo e transferência foi reexecutado após a mudança do Worker e concluiu 54 execuções e 9.720 amostras. Os 96 ciclos foram arquivados abaixo. A captura no Admin fica pendente para o ensaio integrado, que produz intervalos reais de quadro. [Série bruta](ciclos-corpos-2026-12-01.json) · [Protocolo anterior](jolt-worker-2026-12-01.md)
