# Experimento gráfico inspirado no Abyssal Garden

A base do ambiente é o commit `aa852c6` do repositório de composição, registrado localmente em `xepa/main`. A branch do experimento é `experiment/graphics-hybrid-rendering`. O cliente em `services/hubs` tem Git próprio e está na branch `xepa/zonas-sob-demanda`. Registrar o SHA do cliente e criar uma branch nesse repositório antes de editar o renderer.

## Comparação

Usar a galeria registrada em `docs/insumos/relatorio-blender-colisoes-cidade-v12.md` como candidata. Confirmar seu GLB, a câmera inicial e o percurso antes de preparar as variantes.

- **A — Referência.** Carregar a galeria atual e registrar a configuração e as métricas iniciais.
- **B — Materiais e iluminação.** Ajustar propriedades PBR, luzes e pós-processamento com os recursos existentes do cliente. O código já inclui `EffectComposer` e usa forks do A-Frame e do Three.js.
- **C — Efeitos avançados.** Adicionar um efeito procedural de shader à variante B e medir o custo incremental.

Vincular os controles de parede e luz a identificadores estáveis da cena. Verificar permissões, propagação entre dois clientes e restauração ao entrar novamente na sala. Manter os valores compartilhados no estado do mundo, aplicando-os visualmente no cliente.

## Validação

Usar o mesmo GLB de origem, percurso, dispositivo, resolução e navegador para as três variantes. Registrar capturas equivalentes, tempo de carregamento, tempo de quadro mediano e p95 e draw calls. Testar também colisões na galeria e o comportamento dos controles com dois usuários. Registrar as versões e os resultados junto com a configuração de cada variante.
