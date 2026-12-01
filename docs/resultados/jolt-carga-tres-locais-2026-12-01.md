# Carga de física na OmniCloud, Gallery e pista

**1 de dezembro de 2026 · Ensaio exploratório**

Sala Laboratório Jolt FPS `SqDQEUc`, cena `964kMxm`. Chrome headless em Windows, GTX 650 via ANGLE/D3D11, renderização direta, buffer 1280 × 624. O perfil do navegador começou novo. A comparação foi feita com a cena carregada e avatar presente. A entrada a frio não faz parte das amostras de quadro.

O runner reposicionou o avatar pela malha de navegação antes de cada janela. Os pontos de partida solicitados foram `(344; 0,57; 165)` no Data Center da OmniCloud, `(0; 0,57; 64)` na área da Gallery perto da escultura e `(-125; 0,57; 0)` na área da pista. Na OmniCloud, os comandos foram corrida para frente e recuo. Na Gallery, caminhada e deslocamento lateral. Para a pista, o runner tenta montar e enviar os comandos de impulso, ollie e direção. Quando montar está indisponível, a janela registra caminhada com mudanças de direção e marca a condição no JSON.

O A/B alternou Ammo e Jolt a cada rodada, com o mesmo cenário de 500 caixas ativas, Worker separado, 90 passos de aquecimento e janelas de aproximadamente quatro segundos. O benchmark roda como carga adicional na página. As colisões nativas do Hubs, a navegação do avatar e a simulação própria do skate conservam seus caminhos normais. O orçamento de quadro foi 16,67 ms e a métrica principal foi P95. O profiler do Admin não recebeu esta série, pois o navegador automatizado não tinha sessão administrativa. As três capturas autenticadas de movimento anteriores têm outro percurso e resolução. [Capturas anteriores](jolt-capturas-movimento-SqDQEUc-2026-12-01.md)

## Resultados

As 18 janelas da build `hub-b944de6eae9ebbd8c7cd` terminaram sem erro de página. P95 e P99 em ms por rodada, de 1 a 3:

- **OmniCloud.** P95 Ammo 16,8 / 16,8 / 16,8 e Jolt 16,8 / 16,8 / 16,8. P99 Ammo 33,4 / 33,3 / 16,8 e Jolt 16,9 / 16,8 / 17,0. O avatar partiu de cerca de Z 165,2 e terminou entre Z 168,6 e 168,8.
- **Xepa Gallery.** P95 Ammo 16,8 / 16,8 / 16,8 e Jolt 16,8 / 16,8 / 16,8. P99 Ammo 16,8 / 16,8 / 16,9 e Jolt 17,1 / 16,9 / 16,9. O trecho acabou perto de Z 63.
- **Área da pista.** P95 Ammo 16,8 / 16,7 / 16,8 e Jolt 16,8 / 16,8 / 16,8. P99 Ammo 16,8 / 16,8 / 16,8 e Jolt 33,3 / 16,8 / 16,8. O controle de montagem não apareceu. As seis janelas medem deslocamento a pé na área da pista. Ollie, rampas e aterrissagens ficaram pendentes.

O FPS médio por janela variou de 58,2 a 60,0 com Ammo e de 58,7 a 60,0 com Jolt. A diferença de P95 de quadro ficou dentro de 0,1 ms, e a frequência de resposta do Worker variou de janela a janela. A vantagem observada no P99 da OmniCloud foi exploratória. A Gallery e a pista apresentaram outros padrões de P99. A série cobre competição por CPU e mensagens em paralelo à renderização. A validação da troca real do motor de corpos rígidos depende de um adaptador para os colisores, restrições, velocidades e contatos do Worker do Hubs. Para testar o skate com contato calculado pelo Jolt, a rotina própria de raycasts também precisaria de integração. [Amostras completas](jolt-carga-tres-locais-2026-12-01.json)
