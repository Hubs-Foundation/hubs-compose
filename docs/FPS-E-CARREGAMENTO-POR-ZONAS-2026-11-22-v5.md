# Xepa World — publicação local do piloto do Data Center

**2026-11-22 · v5 do registro · piloto v4 · Horário de São Paulo**

A sala [Xepa - Piloto Data Center v4](https://hubs.local:4000/nmSKpn8/xepa-piloto-data-center-v4) usa o ID `nmSKpn8`, a cena `XQLMReZ` e o GLB principal `61a6c29a-20b6-45d8-90f8-b8e7070c86bb.glb`. A sala original `jppNfDz` permaneceu na revisão `S2XJHr3`. Esta publicação disponibiliza para teste o [candidato descrito no v4](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v4.md), com as URLs dos três pacotes substituídas por arquivos do Reticulum. As portas simuladas da bancada não fazem parte da publicação.

## Identificação

- Branch da composição e do cliente `experiment/graphics-hybrid-rendering`. HEAD da composição `a745f82d7a56cdfc79336f60a6d7b270d81e0e74`. HEAD do Hubs `12406884e587cf246d25c132ef43a9407363d3a0`, pacote `hubs@0.0.1`, com alterações locais do piloto sincronizadas no contêiner. Bundle servido `hub-a0267fb7c7b5b2d323ef.js`.
- Publicação via [script do Reticulum](../../assets/integracao_omnicloud_3_2_7/publicar_piloto_data_center.exs). O script cria sala, cena e arquivos próprios, verifica a revisão de origem e devolve a sala existente se executado novamente com a mesma versão. O manifesto é regravado sem modificar o bloco binário GLB.
- **Base publicada**, 81.485.944 bytes, SHA-256 `ee9607efc64a3eb214bca74cfdbce56acd54e861c75f488082826451c13cf500`.
- **Portaria**, `84880f22-800c-4df8-b215-e04825384cba.glb`, 202.248 bytes, SHA-256 `aa95b2023c5651fd96c63ea7268455a8f881430489a195ed90d70cd6919638cd`.
- **Segundo espaço**, `58455473-d8ee-4ad5-9e28-2eb44f464f5d.glb`, 1.860.420 bytes, SHA-256 `344e5f1adfadc6932040a2629cc22ca3fb09397bd2976b374753f7ca53251d70`.
- **Racks**, `5b6bd97a-6199-44b2-817c-7d3f2788e4d2.glb`, 6.676.392 bytes, SHA-256 `8def8c0a291989a8cdb47e0913ce24e3232888f5d9062410bda4f2f9b521a8c1`.

## Validação após publicar

Os quatro GLBs retornaram HTTP 200 e os hashes dos bytes transferidos conferiram. No Chrome, sem redirecionar arquivos nem injetar o carregador, a sala abriu na cena `XQLMReZ` e não solicitou nenhum dos três pacotes no spawn. Nas travessias caminhando e correndo, os pedidos vieram na ordem portaria → segundo espaço → racks, cada um com HTTP 200. Os três espaços, quatro telas e o lote de pulsos estavam visíveis nos racks. Depois de cruzar a grade na volta, os três pacotes foram removidos da cena e os monitores e pulsos voltaram a ficar ocultos.

Com dois participantes na mesma sala, o primeiro cliente manteve os três espaços ativos dentro do Data Center. O segundo entrou no spawn com zero solicitações dos pacotes, monitores ocultos e pulsos ocultos. A decisão de carga e visibilidade é local por visitante. O ensaio é funcional. Ele não mede FPS concorrente, áudio com duas pessoas ou controles em headset.
