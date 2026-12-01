# Texturas e visibilidade das galerias

## Bancada de texturas

Ensaio exploratório de 30/11/2026 com a sala `jppNfDz` como referência e o GLB da [revisão K6FXxSu](../insumos/xepa-planta-revisada-publicacao.json). Foram extraídos os três atlas de cor da Gallery e geradas prévias de 512 × 512 em PNG, com reamostragem bicúbica. Nenhum arquivo da cena foi alterado. A contagem considera nós alcançáveis na cena selecionada que usam cada atlas como textura de cor.

- `V6_Atlas_BAKED.004`, 27 nós. 5.671.406 → 573.216 bytes.
- `V6_Atlas_BAKED.006`, 27 nós. 5.812.884 → 548.461 bytes.
- `V6_Atlas_BAKED.008`, 29 nós. 6.425.495 → 598.031 bytes.
- Total de 17.909.785 → 1.719.708 bytes, redução de 90,4% nos três arquivos. O número mede os PNGs isolados.

Se os atlas completos saírem do GLB inicial e forem solicitados sob demanda, a economia inicial potencial é de aproximadamente 16,2 MB. Se ambas as versões forem baixadas, o visitante que vir o detalhe transfere também os bytes das prévias. Com RGBA8 e cadeia completa de mipmaps, a estimativa para os três atlas passa de 64 para 4 MiB enquanto só as prévias estiverem residentes. A estimativa depende do formato e da residência efetivos. O renderer já pode amostrar mipmaps à distância. O candidato muda o que foi baixado e carregado, e a aprovação depende de qualidade visual e tempo de quadro.

Os nomes dos materiais identificam as portas de Cechk, Illustrash, Vivi e Raaf. Os atlas são compartilhados entre muitos nós. A associação de cada malha a uma sala precisa ser validada pelo posicionamento, incluindo portas, vidro, obras visíveis da entrada e materiais compartilhados.

## Candidato de bancada e marcação das portas

O [gerador de prévias](../../bin/preparar-previas-gallery.py) produziu um GLB de 149.273.112 bytes a partir dos 165.463.352 bytes da referência. SHA-256 do candidato `b78ffeb4d24af2c7f177d9640804177175ffc1154dca7c8081e07412383cf244`. A comparação confirmou os bytes das três prévias, igualdade de todos os demais buffer views e igualdade do JSON da cena após retirar os offsets e metadados de armazenamento. O candidato permite avaliar a versão leve fixa. A troca para os originais por aproximação ainda precisa de um teste no cliente.

As quatro placas de porta são primitivas da **mesma malha**, `ORIG__porta-amanda-illustrash`. Os respectivos materiais e projeções XZ em metros permitem usar as placas como referência para delimitar as salas.

- Illustrash, X de −12,59 a −3,95 e Z −21,76.
- Cechk, X de −8,25 a 1,81 e Z −9,54.
- Vivi, X −22,69 e Z de −10,46 a −2,38.
- Raaf, X 22,78 e Z de −6,16 a 2,72.

O Chrome headless encerrou na inicialização do processo de GPU, inclusive com SwiftShader. Uma segunda configuração iniciou o DevTools, mas a aba ficou em `about:blank` durante a tentativa de navegação. A URL da sala respondeu HTTP 200 por HTTPS fora do navegador. A validação em sala e a persistência no Admin seguem pendentes.

### Publicação local e verificação funcional

O candidato foi publicado na [sala piloto uNWBnxB](https://hubs.local:4000/uNWBnxB/xepa-gallery-piloto-de-texturas-512-px), cena `ekKxFSK`, modelo `de112f5c-a53f-4748-893d-1b8e62247b28`. O download HTTP 200 retornou 149.273.112 bytes com o SHA-256 esperado. A sala principal `jppNfDz`, cena `K6FXxSu`, serviu de referência.

No Chrome interativo em Windows, o lobby da variante exibiu as obras e o avatar entrou na sala com áudio silenciado. Em vistas semelhantes do lobby, a obra vermelha da variante de 512 px ficou visivelmente mais suave. Esta observação foi exploratória, com a câmera do lobby em movimento. A comparação controlada de enquadramentos, o A/B de tempo de quadro e as [capturas no Admin](https://hubs.local:4000/admin#/performance?room=uNWBnxB) seguem pendentes.

## Contagem da pista de Objectos

Foram contados os nós alcançáveis da cena glTF, usando os quatro grupos do [exportador da pista](../../bin/otimizar-pista-objectos.py). A comparação usa o GLB da passarela unificada com navmesh como referência anterior e o GLB da pista com correção de UV como variante revisada.

- Piso, 12 → 920 triângulos.
- Rampas e faces de muro, 460 → 460 triângulos somados. O exportador redistribui as faces verticais entre os lotes.
- Barras e copings, 228 → 228 triângulos.
- Total, 700 → 1.608 triângulos. A revisão K6FXxSu também tem 16 triângulos nas laterais da fundação.

Os 908 triângulos adicionais dos quatro grupos estão no piso subdividido para a iluminação assada. Esta comparação não isola duas versões da curvatura. Para esse A/B, ainda é necessário localizar o par de geometrias equivalentes. O resultado atual orienta um candidato restrito ao piso, se o perfil mostrar custo relevante e o teste visual confirmar a preservação da iluminação.

## Ensaios desta rodada

1. **Texturas da Gallery.** Usar a mesma geometria e o mesmo percurso. Comparar atlas originais com prévia e troca para detalhe na aproximação. Pré-carregar o detalhe antes da distância de leitura e preservar a prévia até o upload terminar. Conferir qualidade das obras de perto, bordas de UV, bytes iniciais, tempo até jogar e picos de quadro durante a troca. Se o mesmo atlas atende várias salas, começar com troca por atlas. A divisão por sala depende do inventário de uso.
2. **Salas do fundo.** Usar um A/B temporário de visibilidade no cliente com os recursos residentes. Marcar Cechk, Illustrash, Mädchen Vivi e Raaf por sala, preservando fachada, portas, vidro e tudo que for legível a partir da rua. Observar da OmniCloud, da calçada, da entrada e do corredor interno, inclusive no retorno. Comparar draw calls, triângulos e P95/P99. Repetir separadamente do ensaio de texturas.
3. **Culling por distância.** Comparar `xepaCull` ligado e desligado com o mesmo GLB experimental marcado, perfil fixo e trajeto. Fazer em celular real e registrar se houve descarte durante a amostra.
4. **Instancing nos racks.** Comparar a referência e lotes por fileira com frustum culling ativo, pela soleira e ao longo e através do corredor. Fixar a frequência das telas. Decidir por tempo de quadro e usar CPU, GPU, chamadas e triângulos para explicar o resultado.
5. **Pista de Objectos.** Identificar os componentes equivalentes da pista arredondada e da leve, contar o delta e verificar a contribuição por quadro durante a aproximação. Preparar troca visual se a geometria adicional justificar, com a colisão e o contato do skate preservados.

Para os A/B de quadro, alternar a ordem e executar três repetições por condição conforme o [contrato do profiler](../CONTRATO-MEDICOES-PROFILER-XEPA.md). O teste atual mede arquivos e não gerou série de quadros. Capturas de runtime e persistência no Admin estão pendentes.

## Próxima rodada

A ativação de `xepa_zones` no GLB da cidade, o descarregamento de interiores por zonas e o culling por portal ou outra oclusão baseada na linha de visão ficam para a próxima rodada. O ensaio de salas do fundo desta rodada usa apenas ocultação temporária com o conteúdo residente para estimar o trabalho de renderização evitável.
