---
name: xepa-shader
description: Valida a névoa cromática e o pulso emissivo opcional da Xepa.
---

Revise o shader. A névoa índigo em `services/hubs/src/utils/atmospheric-rendering.js` precisa continuar o padrão da sala, com `?xepaFog=0` devolvendo o fundo publicado. O pulso dos materiais emissivos só pode ligar com `?xepaPulse`, em `xepa-emissive-pulse.js`, e o tick precisa atualizar o uniforme. Sem o parâmetro, o shader compilado da sala não muda.
