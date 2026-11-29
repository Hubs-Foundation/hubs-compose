---
name: xepa-skate-feel
description: Valida input nomeado, câmera com avanço e o squash de aterrissagem do skate.
---

Revise o skate na branch do cliente `experiment/skills-gamedev-xepa`. `xepa-skate-session.js` precisa ler W A S D e as setas pelas bindings, não por tecla física fixa. A câmera em `camera-system.js` desloca o alvo 0,4 m na direção de `skate_yaw`, usando `SKATE_LOOK_AHEAD`. A aterrissagem achata o shape por `skateLandingSquash` e não congela o relógio da simulação. O GLB `skate.glb` não muda.
