---
name: xepa-fisica
description: Valida o passo fixo e o contato de rampa do skate.
---

Revise a física do skate. `skateSubsteps` divide um quadro de até 50 ms em no máximo quatro passos de 1/60, e 60 Hz continua em um passo só. `move` soma os deslocamentos; `integrate` conserva raycast de pista, rampa, wheelbase e gravidade. Um quadro a 60 Hz não pode mudar o resultado de um único passo. O teste `bin/testar-skills-xepa.py` precisa passar. Não há GLB novo de pista.
