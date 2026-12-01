# Xepa Cidade 1.1.0-rc.2

**1 de dezembro de 2026 · Candidato do piloto local**

Esta versão adota os contatos Jolt no skate desktop, com retorno automático ao Three.js, e conserva Ammo/Bullet para a física geral do Hubs. A portaria da OmniCloud reaproveita o pacote visual por até seis segundos entre saídas e retornos. O laboratório versionado inclui ensaios de corpos, colisores por zona e objetos renderizados na sala. [Arquitetura e casos validados](FISICA-HIBRIDA-XEPA.md) · [Serviço de ensaios](SERVICO-ENSAIOS-FISICA-XEPA.md)

## Sala consolidada

A [Xepa Cidade 1.1.0 RC2](https://hubs.local:4000/AxMaRCG/xepa-cidade-1-1-0-rc2), sala `AxMaRCG`, foi publicada no ambiente local com a cena `xEqvQ4C`, a mesma revisão da cidade validada. O teste em navegador confirmou a presença na lista de salas disponíveis, a entrada com avatar, o skate com Jolt no caminho padrão, o início do ollie, o desmonte e a reutilização da portaria. O cliente local serviu o bundle `hub-617553ed4e7a8f56ecb5.js`.

Salas que apareciam na lista antes da publicação:

- [Xepa World, versão atual](https://hubs.local:4000/mGXpv4X/xepa-piloto-de-entrada-e-passeio), `mGXpv4X`, cena `xEqvQ4C`. Referência dos ensaios e do histórico no Admin.
- [Xepa World](https://hubs.local:4000/jppNfDz/xepa-world), `jppNfDz`, cena `K6FXxSu`. Referência anterior da cidade.
- [OmniCloud 3.2.7](https://hubs.local:4000/iCkx8tw/omnicloud-3-2-7), `iCkx8tw`, cena `WVkW6Lm`. Laboratório independente da OmniCloud.
- [Laboratório Jolt FPS](https://hubs.local:4000/SqDQEUc/xepa-laboratorio-jolt-fps), `SqDQEUc`, cena `964kMxm`. Bancada anterior de física, com histórico próprio e sem as malhas nomeadas que habilitam o skate.

## Repositórios do candidato

- Cliente e Admin em `services/hubs`, commit `a5a504a5b9627a595ffbdce7f1fcba2f4092cb03`. [xepa-hubs-client](https://github.com/jonasdavanco/xepa-hubs-client)
- Reticulum em `services/reticulum`, commit `aba90865b745137285a46301bf22f1dd473fb813`, a mesma API e migração da RC1. [xepa-reticulum](https://github.com/jonasdavanco/xepa-reticulum)
- Composição no commit marcado por `xepa-city-v1.1.0-rc.2`. [xepa-hubs](https://github.com/jonasdavanco/xepa-hubs)

Os arquivos de cena publicados residem no armazenamento do Reticulum. Os GLBs de trabalho continuam locais, em `docs/insumos/`. A composição usa também assets de `../assets/data_center`.

## Publicação pelo GitHub Desktop

Adicione as três pastas como repositórios locais e publique a branch `codex/xepa-city-v1.1.0-rc.2` no cliente e no Reticulum antes da composição. Os destinos são os repositórios de `jonasdavanco`, configurados como remote `xepa`. Confira o URL de destino exibido no Desktop, pois `origin` também existe e aponta para a Hubs Foundation. Na composição, publique a tag `xepa-city-v1.1.0-rc.2` e crie a pré-release **Xepa Cidade 1.1.0-rc.2** no GitHub.

## Validação

TypeScript e testes unitários do cliente passaram no contêiner. Os testes de contatos do skate e de ciclo de colisores Jolt passaram no Node. O webpack de produção compilou, incluindo o módulo Jolt e o WASM de 1,93 MiB. A compilação registrou avisos de tamanho de assets e pontos de entrada. A sala publicada usa o cliente de desenvolvimento local. A validação funcional cobre desktop. A expansão para mobile, XR e manobras no pico segue pendente.
