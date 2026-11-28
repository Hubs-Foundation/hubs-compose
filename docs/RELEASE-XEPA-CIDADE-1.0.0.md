# Xepa Cidade 1.0.0

**27 de novembro de 2026 · Versão estável do piloto local**

As cinco estações da cidade aparecem automaticamente em mapas compatíveis. O menu abre perto de um totem e leva à entrada do destino pela malha de navegação. O corredor central dos racks volta a permitir a travessia nos dois sentidos. O Data Center carrega os três espaços sob demanda e atualiza automaticamente as telas R02 a 1 Hz, com atualização imediata por clique e ao reaparecer.

## Componentes da versão

- Cliente Hubs no commit `2aee0f55a8e89253409377920a378122718745d9`. Inclui os totens, o menu, a correção de navegação e o carregamento dos espaços do Data Center.
- O runtime OmniCloud vem de `ambientes/assets/data_center`, montado separadamente no ambiente de composição. O [patch versionado do R02](../files/omnicloud-r02-1hz.patch) registra a mudança de frequência desse runtime. Em uma cópia dos assets que ainda não contém a alteração, execute da raiz da composição.

  ```powershell
  $patch = (Resolve-Path files/omnicloud-r02-1hz.patch).Path
  git -C ../assets apply --check $patch
  git -C ../assets apply $patch
  ```

  Para confirmar uma cópia já atualizada, use `git -C ../assets apply --check --reverse $patch`.
- A [sala piloto](https://hubs.local:4000/nmSKpn8/xepa-piloto-data-center-v4) usa a cena `XQLMReZ` e os GLBs identificados no [registro de publicação](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v5.md). A mudança de navegação é aplicada ao carregar a malha correspondente no cliente.

## Aceitação no ambiente local

- Chrome desktop, sem parâmetro de ativação. As cinco estações, as quatro opções por menu, Escape, proximidade e as chegadas foram verificados na sala Teste cidade e na sala piloto. [Procedimento de reprodução](PILOTO-TELEPORTE-XEPA.md)
- A travessia dos racks no eixo `x=344` passou pelo antigo bloqueio em `z=167,90`, chegou a `z=174,96` e voltou a `z=166,13`.
- Na GTX 650, o p95 no interior caiu de 50,1 para 33,4 ms nas medições em sessões sucessivas. Cada tela atualizou três vezes em 3,15 s com o avatar parado. [Relatório de desempenho](PERFIL-RACKS-DATA-CENTER-2026-11-27.md)

Esta versão abrange o piloto desktop. A validação em celular físico, headset e com chegadas simultâneas segue pendente. A composição local usa o servidor de desenvolvimento e os assets da Xepa já disponíveis no ambiente.
