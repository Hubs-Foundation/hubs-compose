# Teletransporte da Xepa

O piloto cobre os deslocamentos longos dentro da cidade. Há uma estação na Xepa Gallery, na Galeria Objectos, na Rainha da Paz, no Festival e na OmniCloud. Ao chegar a 3,5 m de uma estação, o botão Teletransporte abre um menu com as outras quatro. A chegada usa o controlador de movimento do Hubs e um ponto na malha navegável ao lado do totem, voltado para o acesso ao local.

## Reproduzir

1. Gere o totem com Blender 5.2. O script salva o GLB ao lado da fonte. A base octogonal é grafite, o X é magenta e a sinalização usa ciano. O menu usa a mesma paleta do cliente Xepa.

   ```powershell
   blender -b --python-exit-code 1 --python services/hubs/src/assets/xepa-teleport/gerar_estacao.py
   ```

2. Deixe o Mutagen sincronizar o repositório aninhado `services/hubs` com o cliente local. O Webpack inclui o GLB e os estilos. O cliente monta as estações automaticamente quando o mapa tem os marcos da cidade e a navmesh cobre todos os pontos.

3. Abra a [sala Teste cidade](https://hubs.local:4000/jppNfDz/teste-cidade), entre em modo convencional e caminhe até um totem. Abra o menu, escolha um destino e confirme que é possível sair andando. Repita na volta e confira o fechamento por Escape.

4. Execute o teste no Chrome local. Ele usa o Playwright da prévia do Data Center, entra como visitante, posiciona o avatar perto da primeira estação e percorre as cinco pelo menu. Use `XEPA_TEST_CHROME` para indicar outro executável e `XEPA_TEST_ROOM` para testar outra sala.

   ```powershell
   node bin/testar-teleporte-xepa.cjs
   ```

## Referência e próximos testes

Os pés dos totens foram posicionados no piso visível do GLB local publicado na revisão `S2XJHr3`. Os pontos de chegada foram conferidos na navmesh do mesmo arquivo. Em outra revisão, confira a base visual, o espaço ao redor da chegada e o nível correto da navmesh, principalmente sob o edifício da OmniCloud.

Na revisão `K6FXxSu`, a exportação viária substituiu o nó de chegada da Gallery usado na identificação da cidade. O cliente agora aceita o cadastro `xepa_city_map` versão 1 e conserva o reconhecimento pelos três marcos nos GLBs anteriores. A inicialização roda nos dois caminhos de carregamento do Hubs. A inspeção de `navMesh_V15` da revisão encontrou cobertura na altura esperada para as cinco estações e as cinco chegadas.

No Chrome desktop, o teste passou pela Xepa Gallery, OmniCloud, Festival, Rainha da Paz e Galeria Objectos, com retorno à Xepa Gallery. Conferiu os cinco totens carregados, a exclusão da estação atual no menu, o fechamento por Escape, a proximidade e as chegadas com tolerância horizontal de 0,5 m.

O piloto usa um menu HTML para o modo convencional. A experiência em VR fica fora deste ensaio. Antes de ampliar o uso, vale observar se usuários encontram o primeiro totem sem instruções, cronometrar o percurso a pé e via estação e conferir a chegada simultânea de dois avatares.
