# Plano do skate na Galeria Objectos do Olhar

É viável usar a pista que já existe na cidade para um primeiro skate jogável. O piloto usa a malha de navegação e o bloqueio de paredes do Hubs para circular na área plana. As rampas, os copings e as manobras aéreas pedem detecção de contato própria e uma animação que mantenha os pés no shape.

## Decisões dos chats

- **Avaliar Gameplay Inicial** propôs o veículo como teste da extensibilidade da Xepa. A locomoção comum continua no Hubs e a sessão de skate fornece o deslocamento enquanto o jogador está montado.
- **Mapear animações de skate** propôs que as capacidades pertençam ao equipamento e sejam ativadas pelo território e pela montagem. A análise visual distingue aproximação, subida, perda de contato, apoio do truck, sustentação e reentrada. A referência gravada serve para estudar essas fases. O shape, os trucks, as rodas e as futuras poses são originais da Xepa.

## Primeiro piloto

1. **Modelo 3D.** Shape low-poly de 83,5 × 20,8 cm, lixa grafite, lâminas de madeira, base magenta, dois trucks e quatro rodas ciano independentes. O GLB tem 700 triângulos, usa cores de material e tem origem no contato das rodas com o piso.
2. **Ativação.** O cliente identifica os lotes da pista e das rampas na cena publicada. A proximidade do terreno carrega o módulo e o GLB. Dentro da pista, a até 1,6 m do skate, aparece **Montar no skate**. O ponto inicial fica em X −116, Z 28, com a altura do piso obtida por raycast.
3. **Controle.** No desktop, W impulsiona, A/D viram e S freia. O skate ganha e perde velocidade progressivamente. O personagem continua usando a navegação do Hubs. A sessão limita o deslocamento ao piso da pista e interrompe a entrada em rampas altas. **Descer do skate** ou Escape restaura o controle comum. Sair do terreno ou trocar de cena remove a instância e libera a geometria e os materiais.
4. **Critérios de teste.** Confirmar que o modelo aparece no piso, que montar e desmontar funciona no ponto inicial, que virar e frear respondem com o skate em movimento, e que o jogador recupera a caminhada após desmontar, teletransportar ou sair do terreno.

Ao montar, a prancha fica vinculada ao avatar. No desktop, a câmera acompanha os dois e volta ao modo anterior ao desmontar. Participantes próximos veem a prancha presa ao avatar remoto e reproduzem a manobra a partir do estado em rede. A posse compartilhada fica para a próxima etapa.

## Manobras no piso plano

A opção **Como usar o skate** aparece junto de **Montar no skate** e continua disponível durante o uso.

- **W**, **A/D**, **S** · impulsionar, virar e frear.
- Segure **E** para preparar o salto. Mantendo **E** pressionado, toque **Espaço** para fazer um **ollie**.
- Segure **E** e **A** ou **D**. Toque **Espaço** para fazer um **shove-it** de 180° para o lado escolhido.
- Na borda ou num anteparo logo acima do avatar, o contato dá um impulso para o alto em vez de travar.
- **Esc** ou **Descer do skate** · voltar a caminhar.
- Pular, agachar e sentar do avatar, e as teclas do skate, ficam no menu aberto com **M**.

A postura lateral e a preparação reaproveitam as poses de repouso e agachamento. O salto adapta as rotações do clipe de pulo e usa a mesma curva de altura para a prancha e o avatar. No shove-it, a prancha gira independente do corpo. O movimento observado na [referência Low Poly Skater](https://sketchfab.com/3d-models/low-poly-skater-17ffb3f070074f2081dd2cef545068c9) orientou essas fases.

## Próximas etapas

1. Refinar a pose lateral com uma passada de impulso com apoio alternado e flexão na frenagem. Ajustar pés e peso no rig Xepa usando pontos no shape como alvos e verificar a posição da câmera com a nova postura.
2. Adicionar contato dianteiro e traseiro com as rampas, orientar a prancha pela inclinação, preservar a inércia e detectar perda e retomada de contato. Validar descida, subida, travessia e aterrissagem nas rampas.
3. Implementar um stall sobre o coping como estados de aproximação, subida, apoio do truck, sustentação comandada pelo jogador e reentrada. A seguir, testar aéreos com prancha em rotação independente.
4. Sincronizar posse e posição da prancha estacionada por sessão. Testar dois participantes, desmontagem por desconexão e carregamento seletivo para quem está perto.
5. O placar local e o visor já medem ollie, shove-it e borda. A evolução de conta, placar da sala e padrões de trajetória está em [PLANO-PLACAR-SKATE.md](PLANO-PLACAR-SKATE.md).

## Arquivos

- Fonte editável em [xepa-skate.blend](insumos/xepa-skate.blend) e gerador em [gerar-skate-xepa.py](../bin/gerar-skate-xepa.py).
- GLB em [skate.glb](../services/hubs/src/assets/xepa-skate/skate.glb) e sessão em [xepa-skate-session.js](../services/hubs/src/utils/xepa-skate-session.js).
- Pista em [xepa-objectos-pista-revisada.glb](insumos/xepa-objectos-pista-revisada.glb) e registro em [xepa-objectos-publicacao.json](insumos/xepa-objectos-publicacao.json).
