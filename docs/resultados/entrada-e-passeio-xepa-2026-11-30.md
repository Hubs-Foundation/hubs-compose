# Entrada da Gallery e passeio até a OmniCloud

A revisão publicada `K6FXxSu` tem uma abertura entre a testeira frontal do pátio da Gallery, cuja base fica em torno de Y = 0,04 m, e o terreno em Y = −0,13 m. O candidato prolonga as duas testeiras até o terreno e preserva a abertura central da rampa. A origem das formas marrons da captura ficou sem confirmação. O candidato fecha a linha de visão pela fresta frontal.

A amostragem da `navMesh_V15` encontrou interrupções na calçada sul junto à Gallery (X ≈ 3,5–4,3 m) e dos dois lados do acesso da Rainha (X ≈ 163,5–164,5 m e 171,5–172,3 m). O candidato acrescenta 17 triângulos que compartilham 20 arestas com a malha anterior. As faces anteriores preservam suas coordenadas.

Após a costura, foram amostrados pontos a cada 10 cm de X = 0 a X = 344, em sete linhas em Z = 95, 96, 97, 102, 107, 108 e 109 m. Cada linha teve cobertura contínua em um mesmo componente de triângulos unidos por aresta. A validação foi geométrica. A travessia com avatar e a confirmação visual do fechamento aguardam a abertura do candidato em sala.

O [exportador](../../bin/corrigir-entrada-e-passeio-xepa.py) gera o [GLB candidato](../insumos/xepa-entrada-passeio-candidato.glb) a partir de `xepa-planta-revisada.glb`.

O candidato foi publicado na [sala piloto mGXpv4X](https://hubs.local:4000/mGXpv4X/xepa-piloto-de-entrada-e-passeio), cena `buyrp6b`. O arquivo servido respondeu HTTP 200 com 166.505.284 bytes e SHA-256 igual ao do GLB local. A verificação visual e a caminhada com avatar estão pendentes.

## Revisão de cintilação

A cena `4uaXfWc` substitui `buyrp6b` na mesma sala piloto. A nova revisão recorta as faces antigas em X = 340 e 348 m a partir de Z = 110 m, onde os meios-fios já formavam as duas laterais da rampa da OmniCloud. Na Gallery, remove quatro montantes duplicados e ajusta para 4 cm a folga de 43 painéis em relação às paredes próximas. O gerador preserva as texturas, animações e navmesh. O download do modelo `e0f9d5c1-9e3d-44f6-9390-6fc1eec197ed` retornou o SHA-256 esperado. A confirmação da cintilação em movimento e à distância está pendente.
