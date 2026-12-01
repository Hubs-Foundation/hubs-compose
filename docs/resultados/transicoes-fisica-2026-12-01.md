# Transições reais na OmniCloud e Xepa Gallery

**1 de dezembro de 2026 · Referência do streaming atual**

Sala `mGXpv4X`, cena `xEqvQ4C`, Chrome headless em Windows e GTX 650 por ANGLE/D3D11, modo direto. As passagens foram feitas com avatar presente e a cena principal carregada. O navegador iniciou com perfil novo e as repetições compartilharam o cache. A leitura dos quadros usa `requestAnimationFrame`; os corpos contados são os registros do sistema de física do Hubs, e geometrias e texturas são contadores do renderizador. O orçamento é 16,67 ms a 60 FPS.

Na OmniCloud o runner partiu de X 344, Z 124, correu em direção aos racks até Z 167 e fez o retorno até Z 126. A captura continuou por 600 ms após a saída. Na Gallery partiu da estação em X 0, Z 85, aproximou-se até Z 79, fez um deslocamento lateral, avançou em direção a Z 66 e tentou voltar até Z 85. Os limites foram verificados pela posição efetiva do avatar. As mudanças de local antes do início de cada janela usaram waypoints. As rotas fizeram três repetições em ordem alternada.

A build foi `hub-0c363b0b8fb6ce478a37`, com buffer 1280 × 720 e um participante mostrado. Em perfil novo, a malha de navegação ficou pronta em 14,78 s, medidos separadamente. As seis passagens mantiveram cinco corpos registrados no Hubs.

- **OmniCloud.** 59,1 / 59,0 / 59,1 FPS. P95 16,8 ms nas três rodadas e P99 33,3 / 33,2 / 33,3 ms. Portaria, segundo espaço e racks apareceram nas três idas e saíram nas três voltas. O descarregamento observável ocorreu entre Z 126,7 e 127,2. Os recursos de geometria subiram ao chegar aos racks, voltando de 712 para 633 nas duas rodadas com cache quente. O contador de texturas ficou em 168 nos eventos da zona.
- **Gallery.** 59,8 / 59,3 / 59,9 FPS. P95 16,8 ms nas três rodadas e P99 16,8 / 33,3 / 16,8 ms. Os três trajetos chegaram a Z 66. Nenhum retornou ao limiar Z 85 dentro da janela. O trecho observado não apresentou troca de zonas nem mudança de corpos.

As seis séries foram importadas e conferidas no perfil desktop, direto, 1280 × 720 do Admin. Horários de importação exibidos no painel: OmniCloud às 17:10:45, 17:11:09 e 17:11:36, com 1.210 / 1.210 / 1.211 intervalos válidos. Gallery às 17:11:02, 17:11:07 e 17:11:14, com 989 / 987 / 992. A importação guarda os intervalos reais de quadro. Tempos exclusivos do motor, GPU e CPU permanecem ausentes. Os pontos de posição e mudanças de zona estão no JSON bruto. [Histórico no Admin](https://hubs.local:4000/admin#/performance?room=mGXpv4X) · [Série bruta](transicoes-fisica-2026-12-01.json)

O streaming visual da OmniCloud teve efeito observável nos recursos, mantendo a contagem de corpos estável. O teste não demonstrou uma troca de grupos de colisores do Jolt nesses trajetos. A política de produção deve continuar enquanto se procura um cenário com colisores efetivamente dinâmicos por zona. Quando existir esse cenário, a [ativação em lotes](colisores-em-lotes-2026-12-01.md) é a variante candidata.
