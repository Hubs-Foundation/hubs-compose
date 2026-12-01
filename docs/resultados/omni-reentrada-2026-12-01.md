# Reentrada na portaria da OmniCloud

**1 de dezembro de 2026 · Piloto local**

A portaria é uma zona visual. O cliente retira seu pacote do cenário na saída e oculta os residentes como na referência. A variante guarda o pacote decodificado por seis segundos. Se o avatar volta à área nesse intervalo, o pacote volta ao cenário. Após expirar ou trocar de cena, o cliente libera seus recursos. O segundo espaço e os racks continuam com descarte imediato. A referência pode ser selecionada com `?xepaOmniReuse=0`.

Sala `mGXpv4X`, cena `xEqvQ4C`, build `hub-617553ed4e7a8f56ecb5`. Chrome headless em Windows, GTX 650 via ANGLE/D3D11, render direto em 1280 × 720. As condições usaram contextos novos e alternaram a ordem em três rodadas. A ocupação indicada no início dos contextos foi de um e dois participantes. Isso limita a atribuição das diferenças de quadro à variante.

Com avatar, a ida começou em X 344, Z 124. Correu-se até Z 132,5, voltou-se até Z 126 e entrou-se novamente. O runner observou a retirada da portaria em todas as saídas. Depois da série de quadro, reposicionou o avatar fora, esperou 6,2 s e fez uma nova entrada para confirmar a expiração. O orçamento de quadro é 16,67 ms.

- **Referência.** A reentrada recarregou o pacote nas três rodadas. Da ordem de avanço até o destino visível, o retorno levou 1.320 / 1.240 / 1.216 ms. O P95 da janela completa foi 17,3 / 33,4 / 16,8 ms e o P99 foi 33,3 / 33,5 / 16,9 ms.
- **Reutilização.** O pacote foi reutilizado nas três voltas rápidas e carregado novamente nas três entradas após a expiração. Os retornos levaram 1.237 / 1.335 / 1.248 ms. O P95 de quadro foi 33,4 / 33,4 / 16,8 ms e o P99 foi 33,5 / 33,5 / 33,3 ms.

O ganho confirmado é evitar o caminho de recarga e decodificação em uma volta curta. A latência do trajeto e os percentis de quadro variaram entre as rodadas. A otimização foi aplicada no cliente local, restrita à portaria e ao intervalo de seis segundos. O custo dessa reserva temporária em dispositivos com menos memória precisa de medição antes de ampliar o uso. O teste não mediu memória total ou GPU e a física continua pelo Hubs. O carregamento inicial e a definição de um caso de física temporária para Jolt permanecem frentes separadas. [Travessia anterior](transicoes-fisica-2026-12-01.md)

As seis capturas foram importadas e conferidas no perfil desktop, direto, 1280 × 720 do Admin, entre 18:14:07 e 18:14:31. Cada série contém 277–314 intervalos válidos. Estado das zonas e posição do avatar estão no JSON. [Histórico no Admin](https://hubs.local:4000/admin#/performance?room=mGXpv4X) · [Amostras](omni-reentrada-2026-12-01.json)
