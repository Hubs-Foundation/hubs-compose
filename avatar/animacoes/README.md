# AnimaÃƒÂ§ÃƒÂµes da Xepa

A biblioteca editÃƒÂ¡vel ÃƒÂ© `xepa-animacoes.blend`. No Action Editor do Blender, selecione o rig AvatarRoot e escolha uma aÃƒÂ§ÃƒÂ£o com prefixo `Xepa_`. O cliente carrega a versÃƒÂ£o empacotada em `services/hubs/src/assets/models/XepaAvatar.glb`.

| AÃƒÂ§ÃƒÂ£o | Controle desktop | Origem |
| --- | --- | --- |
| Repouso e caminhada | Parar e deslocar | Quaternius `Idle_Loop` e caminhada ajustada |
| Corrida | Shift durante o deslocamento | Quaternius `Sprint_Loop` |
| Pulo | J | Quaternius `Jump_Start`, `Jump_Loop` e `Jump_Land` |
| Agachar ou levantar | H | Quaternius `Crouch_Idle_Loop` e `Crouch_Fwd_Loop` |
| Sentar no chÃƒÂ£o ou levantar | N | Pose criada no rig Xepa |
| Acenar | U | AnimaÃƒÂ§ÃƒÂ£o criada no rig Xepa |
| Interagir | Ativar um botÃƒÂ£o 3D ou pressionar Y para prÃƒÂ©via | Quaternius `Interact` |

A movimentaÃƒÂ§ÃƒÂ£o encerra a pose sentada. A corrida usa o controle de aceleraÃƒÂ§ÃƒÂ£o que jÃƒÂ¡ existe no Hubs. O pulo altera a pose e a altura visual do corpo. O controlador de movimento continua responsÃƒÂ¡vel pela cÃƒÂ¢mera, pela navegaÃƒÂ§ÃƒÂ£o e pelas colisÃƒÂµes do jogador. As posturas de agachar e sentar e os gestos de pular, acenar e interagir sÃƒÂ£o enviados aos demais clientes pelo componente `networked-avatar`. O gesto de interaÃƒÂ§ÃƒÂ£o acompanha o acionamento dos botÃƒÂµes 3D tratados por `single-action-button-system.js`. A tecla Y reproduz o gesto para teste, sem acionar um objeto.

## Atualizar o GLB

Use o Blender em modo background. Partindo da raiz deste repositÃƒÂ³rio, use o executÃƒÂ¡vel do Blender no lugar de `blender` se ele estiver fora do PATH.

```powershell
blender --background avatar/testes/quaternius/caminhada-ajustada.blend --python-exit-code 1 --python avatar/animacoes/gerar_biblioteca.py
Copy-Item avatar/animacoes/xepa-avatar.glb services/hubs/src/assets/models/XepaAvatar.glb -Force
```

O script usa a malha de `avatar/xepa-avatar-v003.blend` e a biblioteca `avatar/testes/quaternius/UAL1_Standard.glb`. A fonte ÃƒÂ© a [Universal Animation Library do Quaternius, CC0](https://quaternius.itch.io/universal-animation-library). A lista de clipes, os controles e as transiÃƒÂ§ÃƒÂµes ficam em `services/hubs/src/components/avatar-locomotion.js`.
