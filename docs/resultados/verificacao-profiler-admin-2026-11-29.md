# Verificação do profiler no admin da Xepa

29 de novembro de 2026 · sala piloto `nmSKpn8` · build `hub-f984759c00655053c1c6`

O fluxo foi exercitado com uma sessão administradora real. Abri **Nova captura**, aguardei a tela da sala, iniciei e encerrei o profiler, confirmei o salvamento e reabri a análise pelo histórico. A captura de verificação ficou registrada às 16:21:26 no horário de São Paulo. Foi feita no lobby, em desktop, renderer direto e buffer 1557 × 805. Os 24 registros históricos da sala continuaram disponíveis.

- Intervalo de quadro. 273 intervalos válidos em 274 quadros. Média 21,31 ms, mediana 16,7 ms, P95 33,6 ms e P99 50,1 ms.
- GPU. 68 consultas válidas em 274 quadros. P95 16,8 ms.
- Render no thread principal. P95 18,4 ms. O contador registrou 801 draw calls por quadro.

## Prontidão e próximas lacunas

O profiler está apto a registrar e reabrir capturas de quadro, CPU, GPU e contadores de render em desktop. Esta verificação cobre um ensaio curto no lobby. Celular, XR e a sobrecarga do próprio profiler sob carga precisam de medição dedicada.

1. **Protocolo e condição estruturados.** Melhor próximo incremento. Registrar percurso ou posição de câmera, referência/candidato, cache, versão do ativo e identificação da bancada. Exibir esses dados no histórico e agrupar a evolução por protocolo. Isso reduz o risco de juntar lobby, travessia e interior numa única curva.
2. **Carregamento por fase.** Necessário antes de decidir sobre KTX2 ou streaming. Medir bytes transferidos, início e fim das fases observáveis de parse/transcode e o marco de cena utilizável. Se a plataforma não expuser upload isolado com precisão, rotular a janela combinada.
3. **Robustez da bancada.** Medir ligado/desligado no mesmo equipamento e percurso. Confirmar que os estados de coleta, pausa, XR e GPU indisponível são claros em dispositivo físico. Verificar o fluxo de reenvio com perda de rede e recarga.
4. **Navegação por séries longas.** Aplicar filtro de protocolo antes da paginação quando o volume aumentar, para mostrar a evolução de capturas comparáveis ao longo de todo o histórico.

[Histórico da sala no admin](https://hubs.local:4000/admin#/performance?room=nmSKpn8) · [Contrato para futuras medições](../CONTRATO-MEDICOES-PROFILER-XEPA.md)
