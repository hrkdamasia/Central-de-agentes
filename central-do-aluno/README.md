# Central do Aluno – Liberdade Médica (Presencial)

Página estilo "link na bio", com os acessos do aluno da pós presencial.

## Como está organizado

- `index.html`: a página pronta.
- `assets/`: o vídeo de boas-vindas (`boas-vindas.mp4`, comprimido e sem áudio, 1,8 MB) e a capa dele (`boas-vindas.jpg`).

As pastas `online/` e `fellowship/` levam uma cópia de `assets/` (o build copia sozinho). Dá pra subir no Netlify o site inteiro ou só a pasta de uma página: o vídeo funciona nos dois casos. Só não suba um `index.html` sozinho, sem a pasta `assets` ao lado.
- `build.py`: monta as páginas. Os cartões (título, textos, links, cores) ficam em `make_cards`. As versões (presencial, online, fellowship) ficam em `VARIANTS`.
- `src/head_part.html`: o topo, com o logo, a frase do propósito e o título.
- `src/foot_part.html`: o rodapé.
- `src/arts.json`: os fundos desenhados (SVG) de cada cartão.
- `src/logo.b64`: o logo do M em base64. Ele substitui o marcador `LOGO_B64` no HTML.

## Como gerar a página de novo

```
python3 build.py
```

O comando gera `index.html` (presencial), `online/index.html` e `fellowship/index.html`. Uma versão só é gerada quando o link do grupo e o nome da turma (`grupo` e `chip` em `VARIANTS`) estão preenchidos.

## O que está pronto

- Cartões, nesta ordem: Grupo da Turma 7, Portal do Aluno, Plataforma de aulas (Memberkit), Plantão ECG, Buda do Plantão e Central de Suporte
- Estilo dos cartões: o cartão inteiro é clicável, cresce e acende um brilho vermelho no hover, e a seta da barra de ação desliza
- Os botões de WhatsApp ficam verdes. Os outros seguem os tons de vermelho da marca
- No topo vai a frase do propósito: "Salvar 1 milhão de vidas nos próximos 10 anos"

- Vídeo de boas-vindas: fica no topo, logo abaixo do logo, com o selo "Comece por aqui". Começa a tocar sozinho e fica em repetição. Não tem som: o áudio foi tirado do arquivo e não há botão de som. Aparece em todas as versões da página

## Próximos passos

- Páginas prontas: presencial (`/`), online (`/online`) e fellowship (`/fellowship`), todas no mesmo site do Netlify
- Não colocar o WhatsApp do Financeiro (decisão do Herick).
