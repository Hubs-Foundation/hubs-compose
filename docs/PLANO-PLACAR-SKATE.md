# Placar de precisão do skate

O placar mede o quão perto cada manobra chegou de um padrão e devolve uma nota na hora. A leitura fica nas laterais, em painéis transparentes e inclinados, no jeito de um visor. O guia de manobras ocupa a esquerda e o placar a direita, só enquanto a pessoa está montada.

## O que já funciona

A sessão guarda, na decolagem, a preparação, a velocidade, a inclinação, o nível da prancha e o giro. Quando a manobra termina, compara esse registro com o padrão e mostra a porcentagem, a nota e a barra de cada parte. Cair da manobra, descer no meio ou sair da pista zera a aterrissagem.

| Manobra | O que pesa | Padrão |
| --- | --- | --- |
| Ollie | preparação 34%, velocidade 33%, nível 33% | agachar cerca de 0,3 s, sair a cerca de 3,4 m/s, prancha nivelada e aterrissar montado |
| Shove-it | preparação 25%, giro 35%, linha 20%, aterrissagem 20% | o mesmo agachamento, giro completo para o lado escolhido, conservar cerca de 80% da velocidade |
| Borda | embalo 40%, inclinação 30%, retomada 30% | chegar à borda a cerca de 4,4 m/s, com a prancha inclinada, e seguir rolando depois do impulso |
| Pico | posição na rampa, 100% | E e Espaço entre 95% e 100% do fim da rampa. Mais cedo a nota cai: a 30% do fim o acerto fica em 30 e o salto é curto |
| Sequência | 0% | Espaço sem a preparação. O placar mostra o erro em vermelho |

Acerto de 90 para cima fica verde. Abaixo disso o número grande fica vermelho, o texto `erro` marca o que faltou, e o trecho vazio de cada barra também fica vermelho. No pico, o salto certo acelera, sobe e a queda volta para a rampa. O salto cedo sobe pouco.

A nota vai de D a S: 45, 60, 75 e 90. A soma das notas enche cinco níveis: Faísca, Traço, Ritmo, Precisão e Assinatura. Seis símbolos acendem como reconhecimento: Centelha, Ritmo, Olho clínico, Giro limpo, Coping e Sequência. O histórico fica neste navegador, na chave `xepa.skate.placar.v1`.

Os padrões estão em [xepa-skate-score.js](../services/hubs/src/utils/xepa-skate-score.js). Uma manobra nova entra como mais um padrão, sem mudar o visor.

## O que o core ainda não sustenta

1. **A nota da conta já existe.** Com a sessão do e-mail aberta, o resumo sobe para `xepa_player_gameplay`. A skill é a média acumulada de preparação, controle e chegada, com a soma e a quantidade de amostras. O histórico guarda só as 10 últimas manobras. O menu M, na aba Skate, mostra os ponteiros e essa lista. Sem conta, o mesmo painel lê o navegador. Republicar o emblema no avatar ainda não acontece.
2. **O muro da pista tem o ranking.** Ollie, shove-it, borda e pico mostram os cinco melhores, um por conta. Nota igual fica com quem fez por último. O letreiro só existe dentro do terreno da Galeria Objectos do Olhar e some junto com o skate. A carreira pessoal continua no visor e na conta.
3. **O padrão ainda é escalar.** A nota olha números da decolagem e do contato com o chão. Não compara a curva do corpo, o ponto de aterrissagem nem uma trajetória de referência. Isso fica possível quando cada manobra expuser as fases de aproximação, perda de contato e retomada.
4. **Stall, grind e flip ainda não têm estado.** O placar só pontua ollie, shove-it e o impulso da borda, que são as manobras que a sessão já reconhece. As próximas manobras do plano do skate entram aqui assim que tiverem início e fim.
5. **O visor é uma camada da tela.** Ele não está preso à câmera nem aparece no VR. Quando o skate sair do desktop, os painéis precisam acompanhar o olhar.
6. **O nível Assinatura não entrega nada além do nome.** A recompensa visual, no shape ou num gesto do avatar, espera esse teto deixar de ser só um rótulo.
