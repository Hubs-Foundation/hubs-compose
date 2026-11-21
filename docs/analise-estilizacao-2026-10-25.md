# Análise do projeto — atualização de estilização

**Data:** 2026-10-25
**Repo:** `xepa/ambientes/hubs` (fork de `hubs-compose`)
**Branch do infra:** `main` (com modificações não commitadas)
**Branch do cliente:** `services/hubs` → `xepa/customizacao-inicial`

---

## 1. Visão geral do projeto

Fork do [`hubs-compose`](https://github.com/Hubs-Foundation/hubs-compose) adaptado como ambiente de desenvolvimento da **Xepa World**. O orquestrador clona quatro repositórios em `services/` e sobe tudo via Docker Compose:

| Serviço | Stack | Papel |
|---|---|---|
| `reticulum` | Elixir / Phoenix | API, auth, salas, storage |
| `dialog` | Node + mediasoup | SFU WebRTC (voz/vídeo) |
| `hubs` | React + A-Frame | Cliente web (**foco da estilização**) |
| `spoke` | React | Editor de cenas 3D |

Mapeamento das camadas:

```
hubs/                              ← este repo (orquestração)
├── docker-compose.yml             ← modificado
├── bin/init                       ← modificado (idempotente)
├── dockerfiles/*.Dockerfile       ← modificado (CA do host injetada)
├── files/                         ← certs + CA + scripts
└── services/
    ├── hubs/                      ← clone upstream com modificações da Xepa
    │   └── (branch xepa/customizacao-inicial)
    ├── reticulum/
    ├── dialog/
    └── spoke/
```

---

## 2. Mudanças na camada de infra (raiz)

Modificações pendentes, bem estruturadas:

| Arquivo | Resumo | Avaliação |
|---|---|---|
| `docker-compose.yml` | Portas restritas a `127.0.0.1`; monta `files/xepa-local.{cert,key}.pem` em todos os serviços; rede renomeada `mozilla-hubs → xepa-hubs`; `hubs-storybook` sob `profiles: [ui-tools]` | Bom hardening. Storybook sob profile evita subir junto do stack normal. |
| `dockerfiles/dialog.Dockerfile` | Injeta `files/host-network-root.crt` como CA do sistema + `NODE_EXTRA_CA_CERTS` / `REQUESTS_CA_BUNDLE`; remove cópias de `dev-ssl.*` do reticulum (agora vêm via volume) | Correto. Necessário se a rede do host faz SSL inspection. |
| `dockerfiles/hubs.Dockerfile` | Mesma injeção de CA | Correto |
| `dockerfiles/spoke.Dockerfile` | Mesma injeção de CA + concatena com `xepa-local.cert.pem` para formar `xepa-development-ca.pem`; força `bash` no CMD | Correto |
| `bin/init` | Só clona se `.git` não existe (idempotente); remove `deps.compile` do primeiro run do reticulum | Boa — permite re-rodar `bin/init` sem erro |
| `files/conditional-npm-ci` | Adiciona `set -e` | Correção pequena mas certa |
| `.gitignore` / `.dockerignore` | Ignora certs locais no git mas libera no contexto Docker | Correto |

**Nenhum problema identificado nesta camada.**

---

## 3. A atualização de estilização (`services/hubs`)

Diff resumido:

```
 package-lock.json                       |  20 ++
 package.json                            |   1 +   (lottie-react 3.1.2)
 src/assets/locales/pt.json              |  33 +-  (pt-BR revisado + 5 chaves xepa.*)
 src/react-components/home/HomePage.js   |  47 +-  (reescrita do hero)
 src/react-components/home/HomePage.scss | 123 ++  (tipografia Rubik + XepaIdentity)
 src/utils/configs.js                    |   4 +-  (logo troca pra X.svg)
 src/utils/i18n.js                       |   4 +-  (app-name = "Xepa World")
 themes.json                             |  82 +-  (paleta magenta #990060/#ff5ac1)
 webpack.config.js                       |   5 +   (loader asset/resource p/ assets/xepa)
+ src/assets/xepa/                       (fontes Rubik, SVGs e 5 Lotties)
+ src/react-components/home/XepaIdentity.js
```

### 3.1 Identidade visual

Substitui o hero screenshot do Hubs por uma composição animada da Xepa:

- **Container `.xepa-identity`:** gradiente radial roxo/preto (`#30203e → #17131e`), borda magenta `#ff009f`, cantos arredondados 28px.
- **5 camadas Lottie:** `xepa-quadrado.json`, `xepa-quadrado-back-rosa.json`, `xepa-vertical.json`, `abstrato.json`, `bolinhas.json` — posicionadas absolutas sobre o container.
- **Fallback estático:** usa `X.svg` quando `prefers-reduced-motion: reduce`.
- **Tipografia:** fontes Rubik (Regular/Medium/Bold) carregadas via `@font-face` locais.

### 3.2 Temas

`themes.json` repaginado para paleta magenta/rosa Xepa:

| Variável | Antes (dark) | Depois (dark) |
|---|---|---|
| `primary-color` | `#12A4ED` (azul) | `#ff5ac1` (magenta claro) |
| `primary-color-hover` | `#12A4ED` | `#ff8bd3` |
| `accept-color` | `#2B313B` | `#a60068` |
| `background1-color` | `#2B313B` | `#1a1821` |
| `loading-screen-background` | gradiente cinza | gradiente roxo escuro |
| `action-color` | `#000000` | `#b3006f` |

Tema claro (antes vazio `"variables": {}`) agora tem `primary-color: #990060` e companhia.

### 3.3 Pontos fortes

- `XepaIdentity.js` respeita `prefers-reduced-motion` — **acessibilidade correta**.
- `webpack.config.js` separa `asset/resource` para `src/assets/xepa/*.svg` antes do loader SVGR genérico, evitando conflito.
- Chaves novas em `pt.json` acompanham `defaultMessage` no JSX — **i18n correto**.
- Padronização de media queries (`@media(min` → `@media (min`) deixa o SCSS consistente.
- Linter passa limpo nos três arquivos principais (`HomePage.js`, `XepaIdentity.js`, `HomePage.scss`).

---

## 4. Problemas identificados

### 🔴 P1 — Mojibake em `HomePage.js` (bug visível ao usuário)

Em `services/hubs/src/react-components/home/HomePage.js` linha ~108:

```js
defaultMessage="... When you create a room with Hubs, youâ€™ll have a private virtual meeting space ..."
```

O apóstrofo tipográfico `'` (UTF-8 `E2 80 99`) foi lido como Windows-1252 e re-salvo, virando `youâ€™ll`. Vai aparecer **literalmente** na UI para usuários sem o locale `pt` ativo. Deve ser `you'll` (ou `you'll` em ASCII).

**Causa provável:** editor com encoding errado em algum momento da sessão.

**Ação:** consertar + varrer o resto do fork atrás de outros mojibakes (buscar `â€`, `Ã©`, `Ã£`, etc.).

### 🟡 P2 — Logo sumiu do `.logoContainer`

Em `HomePage.js`, o antigo `<AppLogo />` dentro do `.logoContainer` virou:

```jsx
<div className={styles.logoContainer}>
  <span className={styles.xepaEyebrow}>
    <FormattedMessage id="xepa.home.category" ... />
  </span>
</div>
```

E logo em seguida, dentro de `.appInfo`:

```jsx
<span className={styles.xepaEyebrow}>
  <FormattedMessage id="xepa.home.phase" ... />
</span>
```

Dois eyebrows muito próximos sem o logo da marca entre eles. **Confirmar intenção:** era pra ter sumido mesmo o `X.svg` do topo? Se não, falta um `<img src={mark} />` dentro do `.logoContainer`.

### 🟡 P3 — Possível inversão de logo claro/escuro

Em `src/utils/configs.js`:

```js
import appLogo from "../assets/xepa/X-light.svg";
import appLogoDark from "../assets/xepa/X.svg";
```

Convenção comum: `appLogo` = usado em fundo claro (logo escuro); `appLogoDark` = usado em fundo escuro (logo claro). O nome `X-light.svg` sugere logo **claro**, que deveria ser usado em fundo escuro. **Pode estar invertido** — validar visualmente.

### 🟡 P4 — Cores fora do sistema de design

`#ff009f` aparece hard-coded tanto em `themes.json` (`nametag-border-color`) quanto em `HomePage.scss` (`border: 1px solid #ff009f` no `.xepa-identity`). Idem para o gradiente `#30203e → #17131e`.

**Ação:** extrair para variáveis em `themes.json` (ex.: `--xepa-accent-neon`, `--xepa-identity-bg`) para manter consistência quando o tema trocar.

### 🟢 P5 — `pointer-events: none` em `.xepa-identity`

Ok para leitores de tela porque o elemento também tem `aria-hidden="true"`. Documentar que, se um dia houver interação (hover/click), remover ambos.

---

## 5. Plano de ação

Priorizado por impacto e esforço:

| # | Ação | Prioridade | Esforço | Dependência |
|---|---|---|---|---|
| 1 | **Consertar mojibake** em `HomePage.js` + varrer fork atrás de outros `â€`, `Ã©`, `Ã£` | 🔴 Alta | 5min | — |
| 2 | **Validar logo** `.logoContainer` — decidir se o `X.svg` deve voltar ao hero ou se o eyebrow substitui | 🟡 Média | 10min | input visual do time |
| 3 | **Checar inversão** `X-light.svg` ↔ `X.svg` nos temas claro/escuro, abrindo ambos no browser | 🟡 Média | 10min | stack rodando |
| 4 | **Extrair tokens** `#ff009f` e gradiente para variáveis em `themes.json`; `HomePage.scss` passa a usar `var(--xepa-accent-neon)` etc. | 🟡 Média | 20min | — |
| 5 | **Subir o stack** (`bin/init` se necessário + `docker compose up`) e validar a home visualmente nos dois temas + mobile + reduced-motion | 🟢 Normal | 30min | — |
| 6 | **Commit focado** da estilização em `xepa/customizacao-inicial` com mensagem no padrão (ex.: `feat(home): identidade visual Xepa com Lotties e tema magenta`) | 🟢 Normal | 5min | 1–4 feitos |
| 7 | **Commit da infra** no repo raiz separado do commit da estilização (hardening de portas, CA injetada, bin/init idempotente) | 🟢 Normal | 5min | — |
| 8 | **(Opcional)** Documentar as 5 chaves `xepa.*` em outros locales além de `pt.json` (ou garantir fallback) | 🟢 Baixa | 15min | — |
| 9 | **(Opcional)** Acessibilidade: dar `role="img"` + `aria-label` no `.xepa-identity` em vez de `aria-hidden`, se a identidade comunica significado | 🟢 Baixa | 5min | — |

### Ordem sugerida de execução

1. **Agora:** itens 1 e 4 (sem precisar subir o stack).
2. **Com stack rodando:** itens 2, 3 e 5 em paralelo (uma validação visual cobre os três).
3. **Depois dos ajustes:** 6 e 7 (dois commits separados em dois repos).
4. **Backlog:** 8 e 9.

---

## 6. Comandos úteis

Rodar validação visual local (depois que o `bin/init` já foi executado uma vez):

```bash
# na raiz do repo
docker compose up -d
# abrir https://hubs.local:8080 e inspecionar a home
```

Varrer mojibake no fork:

```bash
cd services/hubs
rg 'â€|Ã©|Ã£|Ã§|Ã¡|Ã³' src/
```

Commit da estilização:

```bash
cd services/hubs
git add src/ themes.json webpack.config.js package.json package-lock.json
git commit -m "feat(home): identidade visual Xepa com Lotties e tema magenta"
```

Commit da infra:

```bash
# na raiz
git add .dockerignore .gitignore bin/init docker-compose.yml dockerfiles/ files/conditional-npm-ci
git commit -m "chore(infra): hardening de portas, CA do host e init idempotente"
```

---

**Autor da análise:** sessão de agente, 2026-10-25
