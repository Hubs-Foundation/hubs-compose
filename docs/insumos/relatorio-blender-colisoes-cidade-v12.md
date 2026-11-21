# Cidade X v12 — o que alterar no Blender

Cena publicada: **Xepa Cidade X - v12 - ruas e skyline** (`k5bEBVX`).  
Modelo em uso: `https://hubs.local:4000/files/b0648e6a-b9f1-402a-812a-db0394b0058c.bin`.  
Medido na sala **Teste cidade** (`https://hubs.local:4000/jppNfDz/teste-cidade`), em 12/11/2026.

O cliente Hubs não foi usado para editar este arquivo. Os hides de malha e o bloqueio de parede que existem no código são paliativos de execução. Eles não corrigem o arquivo e somem se a cena for republicada sem as mudanças abaixo.

## Como o Hubs decide por onde o avatar anda

O avatar não tem corpo físico. Parede visual, box de colisão e `trimesh` não o seguram.

| Objeto no glTF | O que o Hubs faz com ele | O que fazer no Blender |
| --- | --- | --- |
| Malha chamada `navMesh` | Única superfície em que o avatar anda. O passo é cortado na borda dessa malha. | Esta é a colisão de locomoção. Ela precisa cobrir rua e interior, com um corredor em cada porta, e parar onde há parede. |
| Malha chamada `trimesh` | Colisor físico da cena. O avatar não o consulta ao caminhar. | Não usar isto como substituto da `navMesh`. Pode ficar para objetos, mas não abre porta nem fecha parede para o jogador. |
| `HUBS_Colisao_nucleo_entrada_corrigida` | Não bloqueia o passo. O grupo `xepa_v11_colisao_entrada_corrigidaglb` ainda pode aparecer como volume sobrando. | Apagar. É um bloco escalado (cerca de 330 m × 5 m × 235 m) em volta do centro, não um conjunto de paredes. |
| Paredes, portas e cartazes | Só enfeite, salvo se a `navMesh` for cortada no mesmo desenho. | O vão tem de existir na geometria e, ao mesmo tempo, na `navMesh`. |

Piso medido: na rua do spawn, y ≈ 0; na galeria, y ≈ 2,48. O spawn da cidade está em `(0, 0, 80)`, na rua em frente ao prédio nftfy.

## 1. Levar a navMesh para dentro de cada sala

A porta da exposição **Paste In Place** está aberta no modelo e fechada para o avatar.

- O vão na parede `ORIG__CombinedMesh021` fica em x ≈ −23, entre z 15,7 e z 18,4 (cerca de 2,7 m de largura).
- A `navMesh` chega só até x = −23, do lado de fora. O triângulo que encosta nessa porta liga os pontos `(−11, 54)`, `(−23, 16)` e `(−23, 26)`. Nenhum triângulo atravessa o vão.
- No piso da sala, em torno de `(−26, 2,48, 17)`, não há polígono de caminhada. O triângulo mais próximo está a cerca de 16 m.

O avatar para na soleira porque a malha de caminhada acaba ali. Alargar o vão visual dessa porta não resolve: os 2,7 m já cabem uma pessoa.

Fazer o mesmo em todas as portas, não só nesta:

1. A `navMesh` entra pela porta e cobre o piso interno até as paredes da sala.
2. A faixa que atravessa a porta tem pelo menos 1,2 m de largura livre no meio do vão, sem encostar nos batentes.
3. O polígono acompanha a altura real do piso. Se a sala estiver mais alta que a rua, a ligação é uma rampa ou degraus baixos na própria `navMesh`, contínuos, sem degrau vertical.
4. A malha não passa por baixo da parede nem por cima do vão como um lençol único. O teste desta porta mostrou triângulos enormes cobrindo a rua inteira; esse tipo de triângulo deixa o avatar atravessar a parede onde o lençol continua do outro lado.

A `navMesh` atual tem 753 triângulos e cobre de x −165 a 165 e de z −110 a 125, com y entre 0,08 e 4,57. Ela precisa ser refeita por trechos andáveis (rua, calçada, interior), não como um plano só.

Nome do objeto exportado: `navMesh`. No Hubs esse nome vira a zona de navegação `character`.

## 2. Fechar a passagem nas paredes

Onde há parede, a `navMesh` tem um buraco com o contorno da parede. O avatar não pode ter polígono dos dois lados de uma parede sem um corredor de porta ligando os dois.

Não contar com:

- a malha `trimesh` (2584 triângulos, limites parecidos com os da cidade, grupo oculto);
- o bloco `HUBS_Colisao_nucleo_entrada_corrigida`.

Esses dois não seguram o jogador.

Altura útil da parede para o corpo, na galeria: do piso (y ≈ 2,48) até cerca de y 4,5. Um vão que existe só no alto, ou um batente que desce até essa faixa, continua bloqueando. A abertura da porta vai do piso até acima da cabeça.

## 3. Apagar geometria que não é cenário

Estes objetos estão no arquivo publicado e não devem ir na próxima exportação:

- `Plane004_2`, filho de `ORIG__Plane005`. São 5522 triângulos brancos no piso da sala do meio. No cliente eles são escondidos depois do carregamento; no Blender devem ser apagados.
- Grupo `xepa_v11_colisao_entrada_corrigidaglb` e a malha `HUBS_Colisao_nucleo_entrada_corrigida`. É o volume corrigido da entrada, escalado para cobrir o centro. Não funciona como parede e sobra na cena.
- Cartazes de porta muito finos, como `ORIG__porta-amanda-illustrash`. São planos de ilustração. Não entram na `navMesh` e não fecham o vão.

Manter o spawn `Spawn_Point` em `(0, 0, 80)`, sobre a `navMesh` da rua. Se o ponto ficar fora da malha ou em y 0 onde o piso da rua for outro, o avatar nasce no vazio.

## 4. Checklist antes de exportar

Na vista de cima, com a `navMesh` sozinha visível:

- Toda rua e todo piso interno que o visitante deve pisar está coberto.
- Cada porta tem um corredor da malha ligando fora e dentro.
- Nenhuma parede tem malha atravessando o volume dela.
- Não há triângulo gigante cobrindo um quarteirão inteiro.
- `Plane004_2` e `HUBS_Colisao_nucleo_entrada_corrigida` não estão na exportação.
- O objeto da malha de caminhada se chama `navMesh`.
