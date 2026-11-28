# Xepa World — Data Center com interior ampliado

**2026-11-22 · v3 · Horário de São Paulo**

Complementa os relatórios [v1](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v1.md) e [v2](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v2.md). A composição estava na branch `experiment/graphics-hybrid-rendering`, HEAD `a745f82d7a56cdfc79336f60a6d7b270d81e0e74`. O cliente `hubs@0.0.1` estava na mesma branch, HEAD `12406884e587cf246d25c132ef43a9407363d3a0`, com carregador por zonas alterado localmente. A origem foi a revisão publicada `S2XJHr3` da sala `jppNfDz`. O candidato foi carregado em uma sessão isolada. Consulte o v2 para o hash do GLB de origem.

## Empacotamento e acesso frontal

- O [exportador](../../assets/integracao_omnicloud_3_2_7/exportar_piloto_porta_dc.py) com `--progressive --expanded` transfere **82 nós**, ante 45 no v2. A portaria vai de 3 para 5 nós, o segundo espaço de 2 para 8 e os racks de 40 para 69. As adições incluem sinalização, detalhes de equipamento, cabos de bancada, CDN e camadas dos núcleos.
- A base ampliada com a grade calibrada ocupa **81.485.888 bytes**, contra **84.295.208 bytes** no v2 e **90.212.816 bytes** no controle compacto. A redução inicial é de **3,3%** frente ao v2 e **9,7%** frente ao controle. Os pacotes têm 202.248, 1.860.420 e 6.676.392 bytes, respectivamente. O total após visitar os três espaços é **90.224.948 bytes**. A economia é de bytes adiados, com os pacotes maiores chegando nas etapas seguintes.
- A geometria e os índices de **1.728 nós**, incluindo a navmesh e os 82 nós transferidos, foram conferidos por hash de seus buffers contra o controle. Casca, elementos que misturam espaços, colisões de acesso, monitores interativos e pulsos animados continuam na base.
- Os componentes da grade estão na malha `V3_building_architecture_V3_Laranja_original`. A análise dos vértices localizou as barras perto de `z=128`, o vão central entre `x=340` e `x=348` e os postes entre `z=127,67` e `z=128,33`. O limite frontal ampliado usa `z<127,65` no percurso central de saída. A entrada e as portas internas continuam simuladas no teste.

SHA-256 do candidato com limite calibrado:

- Base `2c7bba2aa449dd85ad4b19e68a5e9f9212efcdc542f8771500aa93983d7fe91b`
- Portaria `aa95b2023c5651fd96c63ea7268455a8f881430489a195ed90d70cd6919638cd`
- Segundo espaço `344e5f1adfadc6932040a2629cc22ca3fb09397bd2976b374753f7ca53251d70`
- Racks `8def8c0a291989a8cdb47e0913ce24e3232888f5d9062410bda4f2f9b521a8c1`

## Comparação no Hubs

Chrome em Windows, GTX 650 com ANGLE/D3D11 e buffer 1472 × 769. Foi usado o mesmo trajeto em `x=344` da rua aos racks e de volta, com uma caminhada e uma corrida para cada perfil, sem atraso e com 900 ms adicionais por pacote. O primeiro comparativo manteve o limite frontal do v2 nas duas variantes para isolar o efeito de empacotar mais conteúdo.

- **Antes da portaria**, o ampliado reduziu de cerca de 338 mil para 288 mil triângulos por quadro, aproximadamente **15%** frente ao v2, nas quatro condições.
- **Entre portaria e racks**, os triângulos ficaram em **219–247 mil**, ante aproximadamente 260 mil no v2. O momento de entrada dos pacotes varia ligeiramente em razão do intervalo de verificação do carregador.
- **Correndo com atraso**, a cena ampliada ficou em **42,5 FPS** no vestíbulo, ante **41,4 FPS** no v2. O P95 passou de **66,8 para 83,3 ms**. As duas versões completaram todas as travessias. As medições sem atraso tiveram forte variação entre sessões, por isso não sustentam uma estimativa de ganho típico de FPS.
- **Após abrir os três espaços**, a versão ampliada mostrou entre 525 e 526 mil triângulos por quadro no corredor. Os equipamentos adicionados entram na carga visual ao abrir seus espaços e permanecem visíveis até a saída.

## Travessia com a grade calibrada

O segundo ensaio iniciou em `z=125,8`, avançou até os racks em `z≥165,7` e retornou a `z≤127,15`. Foram quatro passagens, caminhada e corrida, cada uma com resposta local e com 900 ms simulados por pacote. Em todas, os três pedidos ocorreram na ordem prevista, as portas simuladas continuaram abertas na volta e nenhum pacote ficou invisível antes da face externa da grade. Depois da travessia, os três pacotes foram removidos da cena, com zero remanescentes. Nas três remoções observadas durante a amostragem do percurso, o avatar estava entre `z=127,51` e `z=126,86`. Na quarta passagem, a remoção foi confirmada na inspeção após o último quadro amostrado.

A etapa valida o limite associado à geometria da grade e o acoplamento estático ampliado no trajeto central. Ficaram pendentes as portas físicas e seus bloqueios, a ligação da visibilidade aos elementos interativos e animados residentes, e o desempenho com várias pessoas e rede limitada. O candidato permaneceu separado da publicação `S2XJHr3`. Para a próxima etapa, medir a integração dos elementos residentes por grupo de espaço e preservar seus componentes no Hubs, começando pelos monitores e pelo lote de pulsos dos racks. Somar esse custo ao teste de abertura antes de aprovar a publicação.
