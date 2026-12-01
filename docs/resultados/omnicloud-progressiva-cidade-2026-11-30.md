# Carregamento progressivo da OmniCloud na cidade

A [sala atual mGXpv4X](https://hubs.local:4000/mGXpv4X/xepa-piloto-de-entrada-e-passeio) passou da cena `4uaXfWc` para `xEqvQ4C`. A referência para a decisão foi o [isolamento na vista da escultura](isolamento-omni-rainha-gallery-2026-11-30.md).

A partir de Z = 127,65 m, dentro da faixa X = 313–376 m, o cliente solicita a portaria e a exibe a partir de Z = 130 m. Depois de revelar a portaria, o segundo espaço pode ser solicitado em Z = 138 m e exibido em Z = 147 m. Os racks mantêm o protocolo anterior: pré-carga após revelar o segundo espaço, a partir de Z = 147 m, e exibição a partir de Z = 155 m. Na volta pela grade, em Z < 127,65 m, os pacotes descarregam e seus residentes ficam ocultos.

O edifício, a rampa, a sinalização e os itens externos permanecem na base. Malhas mistas que incluem elementos externos também ficaram na base. Telas, pulsos e demais componentes com interação ou animação continuam vinculados ao ambiente, com visibilidade controlada pelo estágio. A comparação binária confirmou a preservação das posições e índices da navmesh urbana.

## Validação funcional

O Chrome em Windows executou o carregador real com posições simuladas de Z = 85, 131, 148, 162 e 125 m. Em Z = 85, as três zonas ficaram inativas, com zero residentes visíveis. Em Z = 131 a portaria estava pronta e visível. Em Z = 148 a segunda sala apareceu e os racks terminaram a pré-carga ainda ocultos. Em Z = 162 os racks apareceram. Na volta a Z = 125 as três zonas retornaram a inativas, com zero residentes visíveis. O código temporário do ensaio foi retirado e o cliente recompilou sem erros. A validação não mediu FPS nem usou deslocamento físico com avatar.

Todos os arquivos publicados responderam HTTP 200. A base servida tem 83.117.176 bytes e SHA-256 `0021743672dde793b9e81266559a3c5fadc7d4b383e57e7db2567716116c31a2`. Os hashes de portaria, segundo espaço e racks conferem com os três pacotes originais do [piloto do Data Center](../FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v5.md).

## Salas consolidadas

A sala `mGXpv4X` passou a se chamar **Xepa World - Versao atual**. Os pilotos Data Center v4 (`nmSKpn8`), Gallery 512 px (`uNWBnxB`) e Rainbow A (`AmaW8r5`) foram encerrados por alteração de modo de entrada. O encerramento é reversível e preserva cenas, GLBs e resultados. A sala principal anterior (`jppNfDz`) permanece como referência, a sala OmniCloud 3.2.7 (`iCkx8tw`) como laboratório independente, e Rainbow B (`uZoZZV4`) como variante de arte ainda distinta.

A Rainbow B foi encerrada após o [teste final com câmera fixa](teste-rainbow-passion-hubs-2026-11-30.md). A variante e os resultados foram preservados.
