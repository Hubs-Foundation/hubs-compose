# Levar a Xepa para a internet

**30 de novembro de 2026.** Primeira nota de deploy. Registra o que executar, o que o servidor precisa e a forma recomendada para o primeiro endereço público. Não é um roteiro de comandos: o `docker-compose.yml` desta pasta sobe o laboratório local e o próprio README do Hubs Compose avisa que essa composição não trata de segurança nem de escala.

A sala que funciona hoje em `https://hubs.local:4000` depende de quatro coisas que não atravessam a internet como estão: portas presas a `127.0.0.1`, certificado local, cliente de desenvolvimento na porta 8080 e o IP anunciado do Dialog vazio. Abrir a porta do roteador desta máquina não publica a Xepa.

## O que o visitante realmente usa

| Peça | No laboratório | Na internet |
| --- | --- | --- |
| Reticulum | `127.0.0.1:4000`, Elixir em modo dev | API, salas, WebSocket e arquivos da cena, em HTTPS no domínio |
| Cliente Hubs | `npm run local` na porta 8080, com recarga do webpack | Build de produção deste repositório, publicado no Reticulum |
| Dialog | `127.0.0.1:4443` e UDP `40000–40050` | Sinalização HTTPS e uma faixa UDP alcançável de fora |
| Postgres 14 | volume `xepa-hubs_pgdata`, senha `postgres` | Mesma versão, senha própria, porta fechada para a internet |
| PostgREST | só na rede interna | Continua interno |
| Armazenamento | volume `xepa-hubs_retstorage`, pasta `storage/dev` | Disco persistente do servidor, com o host público em HTTPS |
| Spoke | `127.0.0.1:9090` | Só se alguém for editar cenas no servidor público |
| Admin | `127.0.0.1:8989` | Build de produção, atrás de acesso de administrador |
| Mutagen | sincroniza `services/` com os volumes | Não entra no servidor |

O desenho da cena acontece no navegador de quem entra. O servidor não precisa de GPU. A GTX 650 desta estação mede o cliente, não a máquina que vai hospedar.

As cenas já publicadas, entre elas a sala piloto `nmSKpn8` / cena `XQLMReZ`, estão no volume do Reticulum, não no Git. Os GLBs grandes de `docs/insumos/` também ficam de fora do commit. Perder `xepa-hubs_pgdata` ou `xepa-hubs_retstorage` apaga contas, salas e arquivos mesmo com o código intacto.

O cliente desta pasta não é o cliente genérico do Hubs. O deploy tem de construir `services/hubs` (e o admin, se o painel for junto) e enviá-los com `npm run deploy` em `services/hubs/scripts/deploy.mjs`, depois de `npm run login`. O console local chega a indicar cliente local por não haver esse build publicado. O script lê a configuração do Reticulum de destino, gera o pacote e chama `/api/ita/deploy/hubs`.

O mount `../assets/data_center` existe só no contentor de desenvolvimento. A sala piloto publicada pede os GLBs ao Reticulum. Qualquer recurso que o cliente ainda busque nesse caminho local tem de ser publicado na origem pública antes de abrir a sala fora desta máquina.

## O que executar, nesta ordem

1. **Escolher o primeiro recorte.** Uma sala, visitantes em desktop, voz opcional. A [versão 1.0.0](../RELEASE-XEPA-CIDADE-1.0.0.md) ainda não foi validada em celular físico, headset nem com chegadas ao mesmo tempo. O endereço público não substitui esse teste.
2. **Contratar o servidor** descrito abaixo e apontar um domínio para o IPv4 público. Não usar esta estação Windows nem uma ligação residencial atrás de CGNAT: o Dialog precisa de anunciar um IP que os outros participantes consigam contactar, e o UDP de entrada tem de chegar à máquina.
3. **Subir a base de produção**, separada do `bin/up`. Postgres 14, Reticulum em modo de produção, Dialog e um terminador TLS (Caddy ou equivalente) com certificado reconhecido pelo navegador. O certificado `files/xepa-local.cert.pem` fica no laboratório. As chaves de permissão de desenvolvimento também ficam: o README do Compose diz que foram geradas só para isso.
4. **Levar os dados.** Exportar o Postgres e o volume de armazenamento desta estação, ou voltar a publicar as cenas com os scripts já usados no laboratório. Confirmar no navegador, sem redirecionar ficheiros, que o GLB da sala abre a partir do domínio novo.
5. **Publicar o cliente desta árvore.** `npm run login` e `npm run deploy` contra esse Reticulum. Repetir o admin se o painel de desempenho for fazer parte do piloto público. O Spoke fica de fora até alguém precisar de editar cenas lá.
6. **Abrir a voz.** Definir `MEDIASOUP_ANNOUNCED_IP` com o IPv4 público. No Dialog, a faixa por omissão do processo é `40000–49999`; a composição local só publica `40000–40050`, pouco para várias pessoas com áudio e vídeo. Abrir no firewall a mesma faixa que o processo anuncia, em UDP. Testar com dois navegadores em redes diferentes. Uma chamada que só funciona dentro da mesma LAN não conta.
7. **Correio e cópias.** O login de produção envia o link por SMTP (`Ret.Mailer` em `config/prod.exs`). Sem isso, a entrada continua dependente de ler o log do contentor, o que não serve num servidor público. Agendar cópia do Postgres e do disco de cenas. Restaurar uma vez numa pasta à parte antes de considerar o piloto aberto.
8. **Medir no sítio novo** com o [contrato do profiler](../CONTRATO-MEDICOES-PROFILER-XEPA.md), em desktop e depois num celular real. O primeiro carregamento da sala piloto transfere dezenas de megabytes (cerca de 81 MB no GLB publicado do Data Center; a cena de origem chegou a 160 MB).

## Necessidades do servidor

**Arquitetura.** x86_64 / AMD64. As imagens locais do cliente, do admin e do Spoke estão fixadas em `linux/amd64` e o cliente de desenvolvimento usa Node 22. Um VPS ARM obrigaria a reconstruir essas imagens e o binário nativo do mediasoup.

**Tamanho para o primeiro piloto.** 4 vCPU, 8 GB de RAM e 160 GB de SSD chegam para Reticulum, Postgres, Dialog e um punhado de pessoas na mesma sala. O Dialog abre um worker por núcleo. A folga de disco cobre o Postgres, os GLBs já publicados e as próximas cenas. A rede pesa mais do que o processador: cada visita fria pode puxar cerca de 80 MB ou mais. Um teto de transferência de 2–4 TB por mês aguenta o ensaio; várias dezenas de visitas completas à cidade esgotam um plano pequeno.

**Região.** Perto de quem vai entrar. Para um piloto no Brasil, um IPv4 em São Paulo reduz a espera do GLB e o atraso da voz. IPv6 sozinho não substitui o IPv4 enquanto o IP anunciado do Dialog for um endereço IPv4.

**Portas públicas.**

- TCP 80 e 443, para o certificado e para o site.
- UDP na faixa do Dialog, a mesma configurada em `MEDIASOUP_MIN_PORT` e `MEDIASOUP_MAX_PORT`. Para o ensaio, `40000–40200` já é mais folgado do que os 51 portos locais. A faixa completa `40000–49999` só vale a pena se o fornecedor deixar abrir esses mil portos sem custo extra.
- TCP 4443 só se a sinalização do Dialog não passar pelo proxy do 443. O cliente de desenvolvimento assume 4443; no domínio público o habitual é esconder isso atrás do HTTPS do próprio domínio.

**Portas que ficam fechadas.** 5432 (Postgres), 3000 (PostgREST), 8080 e 8989 (servidores de desenvolvimento), 9090 (Spoke, até existir motivo) e qualquer porta de depuração.

**Sistema.** Ubuntu LTS, Docker se a produção continuar em contentores, firewall na máquina e no painel do fornecedor, relógio sincronizado. O laboratório já mostrou falha de `jwt expired` com relógio desviado. Cópias diárias para outro disco ou outro fornecedor. O disco da VPS não é cópia.

**Correio.** Um SMTP autenticado no domínio, usado pelo Reticulum. Pode ser o correio do próprio domínio ou um serviço transacional. Sem isto, a criação de conta no piloto público fica incompleta.

**Certificado.** Let's Encrypt, ou o certificado gerido pelo proxy, no domínio real. Cada visitante teria de aceitar à mão o certificado atual, e o telemóvel trata isso pior do que o Chrome desta estação.

## Recomendação

Um único VPS x86_64, com IPv4 público, domínio próprio e os quatro processos que o visitante precisa: proxy TLS, Reticulum, Postgres e Dialog. Spoke, Mutagen, webpack e esta estação Windows ficam no laboratório.

Guardar as cenas no disco desse VPS no primeiro piloto. O Reticulum de desenvolvimento já usa pasta local (`storage_path` em `config/dev.exs`). Um bucket S3 é o hábito das instalações grandes do Hubs e o script de deploy ainda espera uma pausa de “flush” depois do upload, mas acrescenta outra conta e outra cópia antes de haver visitantes. Introduzir armazenamento externo quando o disco, a banda ou as cópias deixarem de ser simples.

Não partir já o Dialog para uma segunda máquina. No mesmo host, o IP anunciado é o IPv4 da VPS e o teste de voz tem menos peças. Separar quando a sala e a transferência dos GLBs passarem a competir.

Adiar TURN (`Ret.Coturn` aparece nas tarefas agendadas de produção e não está na composição local) até uma chamada entre duas redes diferentes falhar. Aí sim um TURN no mesmo IP público, com os portos UDP correspondentes.

Trocar senha do Postgres, chave de permissão e chave de administrador antes do DNS apontar para o servidor. Não reutilizar os segredos desta pasta.

O critério para chamar o endereço de piloto público é pequeno e verificável: a sala abre num computador fora desta rede, o GLB vem do domínio novo, duas pessoas em redes diferentes entram e a voz liga, o login chega por correio, e existe uma cópia restaurável do Postgres e dos ficheiros. Celular e headset continuam a ser ensaios próprios, com o contrato de medições, e não uma consequência automática de publicar o servidor.
