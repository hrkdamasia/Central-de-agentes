# Central de Agentes

## Idioma
- Responder **sempre em português (Brasil)**: mensagens, explicações, textos de interface, comentários de código e mensagens de commit.

## Projetos e interfaces
- **Sempre que for pedido um projeto novo** (app, site, página, dashboard, protótipo, tela) **ou qualquer mudança visual** em um existente, usar a skill `frontend-design` (em `.claude/skills/frontend-design/SKILL.md`) antes de escrever código:
  1. propor o plano de design (paleta, tipografia, layout, princípios);
  2. revisar o plano contra o pedido e cortar o que for genérico;
  3. construir e, se possível, tirar screenshots para revisar.
- Toda interface deve ser responsiva (funcionar bem no celular), acessível (foco visível, contraste, `prefers-reduced-motion`) e escrita em português claro.

## Estrutura do repositório
- `vigia/` — **Vigia · Agente Noturno**: PWA de vigilância noturna em HTML/CSS/JS puro (sem build).
  - `index.html` — telas do app; `css/style.css` — estilos.
  - `js/app.js` — telas, abas e lógica da missão; `js/store.js` — configuração e fotos (armazenamento local);
    `js/sensors.js` — câmera, detecção de movimento e wake lock; `js/pin.js` — código de acesso.
  - `sw.js` + `manifest.webmanifest` + `icons/` — instalação como app e funcionamento offline.
- Cada novo projeto vai em sua própria pasta na raiz.
