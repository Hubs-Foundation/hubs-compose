# Xepa Cidade 1.1.0-rc.1

**1 de dezembro de 2026 · Candidato do piloto local**

O cliente inclui mapa da cidade no menu M, enquadramento inicial da cidade, ajustes de avatar, microfone e controles, e o ranking do skate por manobra. O Admin inclui a página de desempenho. O Reticulum recebe a sincronização de dados do jogador e os endpoints do profiler.

O candidato também reúne os scripts, mapas JSON e registros das revisões viárias e dos ensaios de carregamento e visibilidade das galerias. Os GLBs de trabalho estão em `docs/insumos/` no ambiente local. O armazenamento do Reticulum contém as salas e cenas publicadas, e a composição usa assets de `../assets/data_center`.

## Repositórios do candidato

- Cliente e Admin em `services/hubs` no commit `5872bdffd22c05dd4c3144407948d193139f1b85`. [xepa-hubs-client](https://github.com/jonasdavanco/xepa-hubs-client)
- Reticulum em `services/reticulum` no commit `aba90865b745137285a46301bf22f1dd473fb813`. Aplique as migrações do Reticulum ao preparar o ambiente, incluindo `20261129190000_create_xepa_profiler.exs`. [xepa-reticulum](https://github.com/jonasdavanco/xepa-reticulum)
- Composição no commit marcado por `xepa-city-v1.1.0-rc.1`. [xepa-hubs](https://github.com/jonasdavanco/xepa-hubs)

## Publicação

No GitHub Desktop, adicione as três pastas como repositórios locais. Publique a branch `codex/xepa-city-v1.1.0-rc.1` primeiro no cliente e no Reticulum, depois na composição. Confira o destino em cada publicação. O remote `xepa` aponta para os repositórios de `jonasdavanco` e o remote `origin` aponta para Hubs Foundation.

Na composição, publique também a tag `xepa-city-v1.1.0-rc.1`. Para criar uma GitHub Release, selecione essa tag, use o título **Xepa Cidade 1.1.0-rc.1** e marque como pré-release.

## Validação

Os checks de diff foram executados nos três repositórios. Nesta preparação, os testes unitários do cliente ficaram pendentes porque o AVA estava indisponível. A validação da migração e o teste integrado ficaram pendentes porque o Docker Engine estava indisponível.
