# Decisão de desempenho dos monitores R02

**27 de novembro de 2026 · sala piloto · GTX 650**

Adotamos **1 Hz na repintura automática das quatro telas R02**. A atualização por clique e ao voltar à vista é imediata. As telas ocultas suspendem a pintura.

No ensaio intercalado com câmera fixa, limitar a marcação de upload de cerca de 5 Hz para 1 Hz reduziu o **p95 de GPU de 74,2 ms para 17,7 ms**. O p95 do intervalo de quadro passou de 50,1 ms para 33,4 ms. As condições tiveram cerca de 933 draw calls e 454 mil triângulos. Foram três janelas de 4,5 s por condição. A pintura de canvas continuou ativa nesse ensaio, que isolou a frequência de marcação de upload.

A cadência dos monitores já foi identificada como causa dos picos nesse cenário e a correção foi aplicada ao piloto. Em investigações futuras, usar 1 Hz como referência e verificar primeiro se o comportamento regrediu. A validação em celular físico e o tamanho do ganho em outros dispositivos continuam em aberto.

[Metodologia, resultados e validação do piloto](../PERFIL-RACKS-DATA-CENTER-2026-11-27.md#cpu-e-gpu-com-câmera-fixa)
