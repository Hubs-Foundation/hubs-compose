# Avenida da Xepa com pista contínua

O GLB MacQUPS identificou o círculo como V4_P1_Praca das Galerias, um disco de 32 m cujo contorno cortava a pista e a travessia. O passeio diagonal ao sul vinha da rede V12. O desenho substitui essa aproximação oblíqua por um encontro direto com a via transversal, preservando a ligação ao traçado ao sul.

A avenida segue com pista de 8 m, dois passeios de 4 m, meios-fios baixos e cinco travessias com rebaixos onde o passeio encontra a pista. As faixas são triângulos do próprio pavimento, na mesma cota do asfalto. A Praça das Galerias e a Praça do Festival ficam ao lado da avenida, conectadas ao passeio. Os canteiros existentes compõem a borda. Novos postes ou plantas ficam condicionados à comparação de carga pelo profiler da Xepa.

O teste em planta mostrou uma segunda interferência em Objectos. O topo da fundação cobria uma parte da rampa. A fundação passou a ter um recorte na largura do acesso. Em Objectos, Gallery e Praça Tropical, a navegação antiga ficava acima dos perfis redesenhados. O exportador ajusta apenas cotas nos acessos, mantendo o traçado horizontal e as faces da navmesh.

A verificação do GLB reaberto confirmou 20 grupos de tampos dentro da tolerância horizontal de 0,2 mm, a continuidade da pista, a simetria dos passeios ao longo da quadra da diagonal e as praças fora da pista. Os nove trajetos foram amostrados a cada 10 cm com cobertura visível e navegável no mesmo componente. O mapa corresponde ao cadastro embutido no candidato, com os 34 centros de lote ligados à rede.

Artefatos em docs/insumos/xepa-avenida-candidata.glb, docs/insumos/xepa-avenida-candidata.mapa.json e docs/resultados/xepa-avenida-vista-superior.png. SHA-256 do GLB 360599a844860887cce85be0e06b7337f8deda2ebef2369f7fcb66602fb1fc4a.

No Chrome, a sala local jppNfDz carregou o candidato por substituição temporária apenas naquela sessão. O controlador real do Hubs completou os nove trajetos nos dois sentidos em passos de 12 cm. A vista superior foi renderizada do GLB final no Blender. O candidato segue local e o ensaio não coletou FPS nem memória.
