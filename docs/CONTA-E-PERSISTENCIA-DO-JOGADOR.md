# Conta de usuário e o que a gameplay já persiste

30/11/2026. Inventário do login do Hubs nesta instância e do estado de jogo que passa a acompanhar a conta.

A conta identifica quem pode moderar, favoritar e publicar. Com o e-mail validado, ela também guarda o perfil e o placar do skate. O navegador fica com uma cópia. Teclas e preferências do aparelho continuam só nele.

## Como a conta funciona

Quem entra na sala pode continuar como visitante. A conta só nasce quando a pessoa conclui o login por e-mail.

1. O cliente abre um canal Phoenix `auth:<id>` e envia `auth_request` com o e-mail. O fluxo está em [auth-channel.js](../services/hubs/src/utils/auth-channel.js) e [auth_channel.ex](../services/reticulum/lib/ret_web/channels/auth_channel.ex).
2. O Reticulum grava um `LoginToken` válido por 30 minutos. Se o SMTP estiver configurado, manda o link com o tópico do canal, o token e um payload cifrado. Sem correio, o token existe e a pessoa não recebe o link. O piloto público depende desse correio, como está em [docs/deploy/README.md](deploy/README.md).
3. O clique no link devolve `auth_verified`. A conta é criada nesse momento, se ainda não existir e a instância permitir criação. O cliente guarda um JWT de 12 semanas e o e-mail em texto na chave `___hubs_store` do `localStorage`. O prazo do token está em `config :ret, Ret.Guardian` de [dev.exs](../services/reticulum/config/dev.exs) e [prod.exs](../services/reticulum/config/prod.exs).

No Postgres, schema `ret0`, a conta ([account.ex](../services/reticulum/lib/ret/account.ex)) tem id, estado, flag de administrador e a data mínima de emissão de token. O login ([login.ex](../services/reticulum/lib/ret/login.ex)) guarda só o hash do e-mail em `identifier_hash`. O endereço em texto não é recuperável a partir do banco. O cliente é quem volta a mostrar o e-mail, porque o gravou junto com o JWT.

A tabela `identities` aceita um nome de 1 a 64 caracteres ligado à conta. O cliente não chama `POST` nem `PATCH /api/v1/accounts`, então esse nome não é o que aparece na sala. Nome, pronomes e avatar saem do perfil local e seguem na presença da sessão, em memória, pelo canal `hub:`. Ao sair, o token e o e-mail são apagados e o avatar volta para um padrão aleatório.

A flag de administrador é definida na criação, quando o hash do e-mail coincide com `admin_email`. Uma conta pode ficar desabilitada. O plug `forbid_disabled_accounts` barra essas sessões.

Com a conta, o servidor associa:

- salas favoritas (`account_favorites`, com `last_activated_at` na entrada);
- salas criadas e o papel de dono em `hub_role_memberships`;
- avatares, arquivos e cenas publicados por essa conta;
- provedores OAuth, se algum for ligado;
- permissão de administrador, no caso acima;
- perfil do jogador (`xepa_player_profiles`: nome, pronomes, avatar);
- placar do skate (`xepa_player_gameplay`).

A presença (posição, mão levantada, postura do skate nos atributos `networked-avatar`) mora no canal e some quando a pessoa sai. `session_stats` usa um `session_id` anônimo, sem vínculo com a conta. Objetos fixados e entidades pertencem à sala. As capturas do profiler (`xepa_profiler_experiments` e `xepa_profiler_captures`) são do Admin e também não têm dono jogador.

## O que já fica da gameplay

O navegador guarda esta cópia. Com a sessão aberta, perfil e placar são lidos e gravados na conta. Teclas, uso da sala e preferências ficam neste aparelho.

| O quê | Onde | O que guarda |
| --- | --- | --- |
| Placar do skate | conta e `xepa.skate.placar.v1` | tentativas, pontos, melhor nota, melhor por manobra, últimas 8 notas, emblemas |
| Perfil | conta e `___hubs_store` → `profile` | nome (3 a 32 caracteres), pronomes, `avatarId` |
| Teclas | `xepa.keyboard.v2` | atalhos, inclusive preparação e ollie do skate |
| Uso da sala | `___hubs_store` → `activity` | quantas entradas, se já trocou o nome, se já concluiu o áudio, flags de tutorial, última entrada |
| Preferências | `___hubs_store` → `preferences` | volumes, qualidade, velocidade, câmera, microfone, falar só ao segurar a tecla, idioma |

O perfil e as preferências passam pelo schema de [store.js](../services/hubs/src/storage/store.js). Os avatares da Xepa (Xepa, Pulso, Faísca, Rota, Visor, Neon, Nexo) são ids locais em [xepa-avatar.js](../services/hubs/src/utils/xepa-avatar.js), não registros de `avatars` no Reticulum.

O placar soma a nota de cada manobra em pontos. Os níveis Faísca, Traço, Ritmo, Precisão e Assinatura são calculados a partir desses pontos, com marcos em 0, 180, 420, 760 e 1200. Os emblemas saem de tentativas, melhor nota e média recente. A forma do estado vazio é `{ attempts, points, best, bestByTrick, recent, badges }`, gravada em [xepa-skate-score.js](../services/hubs/src/utils/xepa-skate-score.js). O desenho das notas está em [PLANO-PLACAR-SKATE.md](PLANO-PLACAR-SKATE.md).

Posição na pista, skate montado, velocidade e uma manobra no ar não são gravados. Inventário e missão ainda não existem.

A validação por e-mail continua sendo o login do Hubs. Desde 30/11/2026, o perfil e o placar do skate também ficam na conta.

Quem entra com o link do e-mail passa a ter `GET /api/v1/xepa-player` e `PUT` de `/profile` e `/skate`, sempre com o JWT da conta. As tabelas `xepa_player_profiles` e `xepa_player_gameplay` referenciam `accounts` e saem junto quando a conta é apagada. O perfil guarda nome, pronomes e `avatarId`. O placar guarda tentativas, pontos, melhor nota, melhor por manobra, as últimas oito notas, os emblemas e só as 10 manobras mais recentes. A skill fica ao lado, como soma e quantidade de amostras de preparação, controle e chegada. Cada manobra nova soma a medida e aumenta a contagem. O `GET` e o `PUT` devolvem essa média. O menu M mostra o ponteiro acumulado e, no histórico, essas 10 manobras. Nível e letra continuam calculados no cliente.

Na sala, o cliente lê a conta antes de gerar um nome aleatório. Se a conta já tem perfil ou placar, essa cópia substitui a do navegador. Se ainda não tem, o que estava neste navegador sobe uma vez. Mudanças feitas depois, com a sessão aberta, voltam para a conta. Visitante segue só no `localStorage`. Teclas, volumes e qualidade gráfica continuam neste aparelho. Se a leitura da conta falhar, o cliente não grava por cima do servidor nessa sessão.

O nome aceito é o mesmo do perfil local: 3 a 32 caracteres entre letras, números, espaço, `_`, `~` e `-`. O placar recusa totais incoerentes, manobras desconhecidas e emblemas fora da lista atual.
