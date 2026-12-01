# Candidato Rainbow-passion

30/11/2026 · Preparação do A/B da Xepa Gallery. Fonte local K6FXxSu, SHA-256 f0b8d6686343e39d8a89936e384e398c8282d96afbe69813f1d095fe281415c9. [Auditoria anterior](draw-calls-xepa-gallery-2026-11-30.md).

O candidato reúne as 26 primitivas de ORIG__Rainbow-passion em uma só. A malha contém 104 vértices e 52 triângulos. A validação comparou posições, normais e UVs na ordem dos índices de cada triângulo e confirmou igualdade. O material e o JSON fora da alteração também conferiram. O buffer original permaneceu byte a byte no prefixo do candidato. A variante mede 165.465.312 bytes, 1.960 a mais que a referência porque os buffers originais foram mantidos. SHA-256 ac8421ab79992b2568d70df694dc0fe04b5ff24360b781dfda77afd4a172bc32.

[GLB candidato](../insumos/xepa-gallery-rainbow-merge.glb) · [Gerador](../../bin/mesclar-rainbow-passion.py).

O ganho teórico é de até 25 submissões por passe que desenhe todas as partes separadamente. Se o enquadramento mostrar só parte do objeto, a diferença depende do descarte dos lotes original e consolidado. A validação é de dados do ativo. Falta carregar a variante numa sala piloto que aceite o GLB candidato e medir o mesmo enquadramento contra o GLB de referência, com captura no [Admin](https://hubs.local:4000/admin#/performance?room=jppNfDz). A rodada ainda não tem novas amostras de quadro ou de render nem nova captura no Admin. A sala principal não recebeu a variante.

Atualização posterior. As salas piloto e as capturas estão documentadas no [teste no Hubs](teste-rainbow-passion-hubs-2026-11-30.md).
