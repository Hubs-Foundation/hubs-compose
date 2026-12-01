# Carregamento progressivo de edifícios complexos na Xepa

**Padrão para novas construções com interiores pesados.** A rua deve carregar a fachada, os acessos e o que o visitante consegue enxergar do lado de fora. Os ambientes internos entram na ordem em que se tornam acessíveis. A OmniCloud é a implementação de referência. [Registro da sala atual](resultados/omnicloud-progressiva-cidade-2026-11-30.md)

## Projetar e exportar

1. **GLB base.** Mantenha a casca do prédio, cobertura, fachada, sinalização externa, portas, rampas, colisão e navmesh. Inclua a parte do interior que pode ser vista pela porta ou pelo vidro antes de o primeiro pacote estar pronto. Se uma malha reúne partes internas e externas, separe-a na autoria ou mantenha-a na base até poder dividir com segurança.
2. **Primeiro pacote.** Exporte a geometria estática da recepção ou portaria. Inicie a carga ao entrar no terreno e revele o conteúdo antes que ele entre no campo de visão. Uma soleira, um recuo ou um vestíbulo pode dar tempo para o download e a preparação da geometria.
3. **Pacotes seguintes.** Exporte um GLB por espaço ou conjunto que o visitante sempre vê junto. Priorize o próximo ambiente acessível. Deixe a sala mais pesada, como a de racks, para a última etapa e comece a pré-carga antes da porta.
4. **Coordenadas e recursos.** Use a mesma origem, escala e orientação da cidade em todos os GLBs. Confira o encaixe de portas e pisos. Retire da base a geometria estática movida para os pacotes e compacte os recursos sem referência. Separe lotes por ambiente para preservar a granularidade do frustum culling.
5. **Componentes dinâmicos.** Mantenha na base os objetos que dependem da inicialização da cena, como telas, pulsos ou interações. Vincule sua visibilidade à zona por `residentTags` ou `residentNames`. Nas telas e efeitos, confira se o código também suspende trabalho dispensável enquanto o objeto está oculto. A ocultação mantém o objeto residente e, por si só, pode deixar atualizações ou interações ativas.

## Configurar o manifesto

Grave `extras.xepa_zones.zones` em um nó do GLB base. Cada zona tem `id` único e `src` com a URL do pacote publicado. Use `visualOnly: true` nos pacotes de geometria visual, mantendo a navegação e os bloqueios de passagem no GLB base. O [carregador de zonas](../services/hubs/src/utils/zone-streaming.js) avalia os limites pela posição do avatar, no sistema de coordenadas local da raiz do ambiente.

- **`loadBounds`** inicia a solicitação. Use um objeto com `min` e `max` em XYZ.
- **`visibleBounds`** permite revelar o pacote depois de carregado. Deve estar dentro de `loadBounds`. Ajuste o limiar pelo primeiro ponto de visão real, incluindo entradas alternativas e janelas.
- **`unloadBounds`** mantém o pacote residente enquanto o avatar estiver dentro. Deve conter `loadBounds`. Use a margem de retenção para evitar cargas repetidas quando o jogador vai e volta na soleira.
- **`keepVisible: true`** mantém o pacote revelado até a descarga. Use onde fizer sentido conservar à vista o ambiente já visitado durante a volta.
- **`afterReveal`** exige que uma zona anterior já tenha sido revelada. Declare essa zona primeiro e configure nela `keepVisible: true` e `visibleBounds`. Use essa dependência em percursos lineares. Para um prédio com acessos independentes, teste cada entrada e defina seus próprios gatilhos.

Na OmniCloud, a portaria solicita carga em Z = 127,65 m e aparece em Z = 130 m. A segunda sala solicita em Z = 138 m e aparece em Z = 147 m. Os racks solicitam em Z = 147 m e aparecem em Z = 155 m. A saída pela grade, abaixo de Z = 127,65 m, descarrega os três pacotes. São limites ajustados à planta da OmniCloud. Em outro edifício, determine os limites pelo percurso, pela velocidade do avatar e pelo tempo de carga observado. [Exportador da OmniCloud na cidade](../bin/preparar-omnicloud-progressiva.py)

## Validar antes de promover

1. **Publicação.** Confirme os hashes dos GLBs servidos, a ordem das solicitações e a ausência de pedidos de interiores na chegada à rua. Verifique se fachada, vitrines e portas continuam legíveis a partir dos pontos em que o prédio aparece na cidade.
2. **Travessia.** Entre, avance até a última sala e volte caminhando e correndo. Teste também com rede lenta e falha de um pacote. Confira se o próximo espaço aparece antes de ser necessário, se a saída continua disponível, se o retry funciona e se os pacotes descarregam ao sair. Valide colisão, navmesh, telas e interações, incluindo o retorno à porta e a entrada por teleporte quando aplicável.
3. **Desempenho.** Use a mesma build, resolução, dispositivo e percurso no controle e no candidato. Meça separadamente entrada a frio, travessia e regime estável. Faça pelo menos três repetições intercaladas por condição para decidir a promoção. Compare bytes iniciais, tempo até jogar e P95/P99 de quadro, com draw calls e triângulos para explicar os resultados. Registre CPU, GPU e memória quando a bancada permitir. Salve as capturas no Admin e o resultado em `docs/resultados/`. [Contrato de medições da Xepa](CONTRATO-MEDICOES-PROFILER-XEPA.md)

No caso da OmniCloud, o [ensaio de isolamento visto da escultura](resultados/isolamento-omni-rainha-gallery-2026-11-30.md) mostrou a redução de 1.445 para 480 draw calls ao ocultar o interior. A [validação posterior](resultados/omnicloud-progressiva-cidade-2026-11-30.md) confirmou a ordem e a descarga com posições simuladas. O benchmark da sala publicada e a travessia física com avatar permanecem verificações distintas.
