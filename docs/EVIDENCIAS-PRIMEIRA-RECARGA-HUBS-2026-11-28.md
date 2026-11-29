# Falha na primeira recarga do Hubs local

Teste em 28/11/2026, às 19h02 (São Paulo), no navegador integrado, na sala Piloto Data Center v4. Reticulum em `hubs.local:4000` e cliente de desenvolvimento em `hubs.local:8080`.

## Primeira recarga

A sala já estava aberta. Ao recarregar a página, a tela mostrou “Preparando o espaço…” e três sobreposições “Uncaught runtime errors” do webpack-dev-server. Nos overlays, a mensagem foi “Script error.”, com referências aos bundles webxr-polyfill (linha 2236), support (6380) e hub-vendors (237486).

```text
19:02:16.322  Uncaught TypeError: Failed to execute 'observe' on 'MutationObserver': parameter 1 is not of type 'Node'.
19:02:17.330  Uncaught TypeError: Cannot read properties of undefined (reading 'hub_id')
19:02:17.726  Service worker registration failed SecurityError: An SSL certificate error occurred when fetching the script.
```

Os dois últimos eventos apontaram para `hub-7c03aca6034a28285aa2.js`. O script do service worker era `https://hubs.local:4000/hub.service.js`.

## Segunda recarga

Recarreguei às 19:02:30.755. Às 19:02:42.333, cerca de 11,6 s depois, o lobby mostrou a sala e as opções “Entrar”, “Entrar em VR” e “Observar”. A causa e a relação entre os três erros continuam em investigação.
