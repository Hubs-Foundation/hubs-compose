# Validação do candidato viário da Xepa

**29 de novembro de 2026**

- **Fonte MacQUPS** · `206bcce99e5894020f7c554b89e67f54c6f65c7e90f2bdb991f81264c86e2ed8`.
- **Candidato** · `5a82c0a4677bccf9f7098e3252e386b5890bc929bd63cfda65b6a69983ac20a8`.

A leitura do GLB reexportado confirmou 23 grupos de tampos de pista, passeio, terreno, travessias e acessos sem sobreposições acima da tolerância de 0,2 mm nas bordas. A geometria da navmesh coincidiu com a da origem. O ensaio estático amostrou a cada 10 cm as cinco travessias e os quatro acessos do corredor. Cada sequência permaneceu no mesmo componente navegável. Os centros das 34 reservas também pertencem ao componente do corredor.

Os três testes cartográficos confirmaram IDs R01–R34, áreas de 2.880 m², anéis e recortes das camadas. O JSON externo coincidiu com o cadastro embutido no GLB. O teste de interface em Chrome headless confirmou abertura e fechamento do painel, seleção de lotes e pontos, atualização do marcador e descarte do mapa ao trocar de cena.

Na sala experimental jppNfDz, o Chrome recebeu o candidato por substituição temporária apenas na sessão de teste. O cliente compilado exibiu a opção M → Mapa da Xepa e a seleção de R01. A captura está em `xepa-mapa-menu-m.png`.

O controlador real do Hubs completou as 18 sequências direcionais com amostras a cada 12 cm. O critério foi desvio de até 45 cm durante o percurso e até 20 cm na chegada. Um primeiro ensaio mais estrito, com limite de 6 cm por amostra, registrou correções pontuais junto às travessias em x=68 e x=257. As sequências chegaram aos destinos nos dois sentidos no ensaio completo.

O avatar também cruzou a junta de Objectos por teclado, de z=103,85 a z=97,46 com W, e retornou até z=102,04 com S. A captura em altura de rua está em `xepa-via-objectos.png`.

A aprovação das divisas depende de tentativas laterais e inspeção de cada bloqueio em jogo. A presença do centro de um lote no componente navegável não confirma o estado de todas as suas entradas. O candidato permanece local.
