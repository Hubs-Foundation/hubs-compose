---
name: xepa-materiais
description: Valida papéis de material, cor e tone mapping do cliente Hubs.
---

Revise materiais e luz. O relatório precisa separar material sem luz, cor de base e emissivo. O renderer só pode ficar sem tone mapping quando o pipeline HDR liga o passe ACES em `environment-system.js`. Intensidades de luz da three.js r155 não entram no fork r141. `rack-iluminacao-v1.glb` permanece a versão de materiais já existente; não há substituição do GLB de origem.
