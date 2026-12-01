# Jolt com leitura direta e verificação da sala piloto

**1 de dezembro de 2026**

Repeti o [protocolo do Worker](jolt-worker-2026-12-01.md) no Chrome headless local, com os mesmos binários e 9.720 amostras novas. No candidato, o Worker lê posição e rotação de cada corpo diretamente e escreve no buffer transferível. A implementação anterior construía uma matriz de mundo, reextraía a rotação dela e criava um array JavaScript por corpo. O browser carregou os dois módulos e WASMs pela origem local, com requisições externas bloqueadas.

## P95 por rodada com 500 caixas ativas

- **Leitura das poses.** Jolt anterior 0,5 / 0,5 / 0,5 ms. Jolt com leitura direta 0,3 / 0,3 / 0,3 ms. Ammo contemporâneo 0,3 / 0,3 / 0,3 ms.
- **Passo físico.** Jolt com leitura direta 2,2 / 2,0 / 2,2 ms. Ammo contemporâneo 2,6 / 2,5 / 2,4 ms.
- **Ida e volta.** Jolt com leitura direta 2,8 / 2,4 / 2,6 ms. Ammo contemporâneo 3,0 / 2,9 / 2,8 ms.
- **Caixas adormecidas, ida e volta.** Jolt com leitura direta 0,4 / 0,4 / 0,4 ms. Ammo contemporâneo 0,4 / 0,5 / 0,5 ms.

As 54 execuções passaram as verificações de transformações e alturas. A resolução observada do relógio foi 0,1 ms. A comparação com a versão anterior do Jolt usa uma coleta separada. A comparação com o Ammo usa as rodadas alternadas desta coleta. A medição sustenta manter a leitura direta no laboratório. A troca de motor no Hubs exige verificar o protocolo do Worker, incluindo formatos de colisores, eventos de contato, velocidade e ciclo de vida dos corpos, além do A/B de tempo de quadro. [Amostras JSON da repetição](jolt-worker-poses-2026-12-01.json)

## Verificação da sala e do Admin

Os contêineres de cliente, Reticulum e Admin estavam ativos. A suíte unitária do cliente passou no contêiner. A página da sala `nmSKpn8` serviu o HTML e o bundle `hub-ab8578609fc7c02a0408.js`, mas o canal do Reticulum respondeu `closed` antes de a cena e a malha de navegação ficarem prontas. A recusa de entrada também revelou uma condição de corrida no cliente. Quando os preloads terminavam após a remoção da cena, o cliente iniciava o loop de renderização e o primeiro tick falhava ao acessar os sistemas. A correção verifica se a cena segue conectada ao DOM após os preloads. No reteste da build local, a sala continuou a mostrar a tela de indisponibilidade e o navegador não emitiu a exceção de renderização.

A sala piloto continua fechada. O Admin respondeu HTTP 200, e a API do profiler retornou 401 no navegador de teste sem sessão administrativa. Persistência no Admin, travessia da sala piloto e comparação de FPS com substituição do motor continuam pendentes. O relatório registra o ensaio disponível, com o histórico da sala como referência de protocolo. [Histórico no Admin](https://hubs.local:4000/admin#/performance?room=nmSKpn8)

## Carga adicional no lobby da sala alternativa

O ensaio exploratório usou a sala `mGXpv4X`, cena `xEqvQ4C`, build `hub-b944de6eae9ebbd8c7cd.js`, Chrome headless em Windows e NVIDIA GeForce GTX 650 via ANGLE/D3D11. O buffer era 1280 × 624, com renderização direta e um participante indicado. A câmera permaneceu no enquadramento inicial do lobby, aproximadamente `(336,89; 4,33; 109,11)`. O perfil do navegador começou novo. A malha de navegação ficou pronta em 15,15 s numa abertura. As janelas em regime residente começaram após a cena renderizar e mais cinco segundos de espera.

Cada rodada coletou cerca de oito segundos de intervalos de `requestAnimationFrame` em três condições. A referência foi o lobby com o Worker normal do Hubs. As outras condições adicionaram um Worker Ammo ou Jolt com 500 caixas ativas, 90 passos de aquecimento e solicitação de passos por timer de 60 Hz, com no máximo um passo pendente. A ordem inverteu na segunda rodada. O Worker adicional não alterou os objetos da sala. A rodada observa competição por CPU e troca de mensagens em paralelo ao render, com critério exploratório de P95 e orçamento de 16,67 ms por quadro. A medição anterior da Gallery usou outra revisão e outro enquadramento, por isso a comparação usa as três janelas de referência deste ensaio.

- **Rodada 1.** Lobby 481 intervalos. Ammo 480 intervalos e 494 passos extras. Jolt 480 intervalos e 498 passos extras.
- **Rodada 2.** Lobby 481 intervalos. Ammo 480 intervalos e 498 passos extras. Jolt 480 intervalos e 498 passos extras.
- **Rodada 3.** Lobby 480 intervalos. Ammo 480 intervalos e 499 passos extras. Jolt 480 intervalos e 496 passos extras.

Nas nove janelas, o FPS médio foi 60,0. O intervalo de quadro teve média de 16,67 ms, mediana de 16,7 ms e P95 e P99 de 16,8 ms. O P95 do passo adicional foi 3,5 / 3,0 / 2,9 ms no Ammo e 3,1 / 2,7 / 2,7 ms no Jolt. O ensaio não cronometrava o trabalho da GPU. O lobby ficou próximo da cadência de 60 FPS em todas as condições. Mantive o Ammo como motor da sala e o Jolt local no laboratório. A evidência cobre carga concorrente no lobby, com FPS limitado pela cadência observada. [Amostras de quadro e do Worker](jolt-carga-lobby-mGXpv4X-2026-12-01.json) · [Histórico da sala no Admin](https://hubs.local:4000/admin#/performance?room=mGXpv4X)

Para reproduzir, execute `node bin/medir-carga-jolt-lobby.mjs` na composição com Playwright disponível. `XEPA_PLAYWRIGHT` aceita o caminho para o módulo instalado e `XEPA_TEST_CHROME` aceita o caminho para o executável. O primeiro argumento é o diretório opcional que contém os artefatos Ammo da revisão do lockfile. O segundo é o caminho de saída do JSON.

Em um teste separado, o clique em **Entrar** no navegador automatizado não chegou ao estado `entered` em 25 s. A evidência de FPS da sala alternativa cobre o lobby. A travessia com avatar permanece pendente.
