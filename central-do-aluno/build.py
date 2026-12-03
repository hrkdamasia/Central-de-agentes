import json
arts = json.load(open('src/arts.json'))
PORTAL_ART = '''<svg viewBox="0 0 400 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <defs><radialGradient id="g6" cx="30%" cy="25%" r="75%"><stop offset="0" stop-color="#4a0d17"/><stop offset="1" stop-color="#0a0a0b"/></radialGradient>
      <pattern id="gr6" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#fff" stroke-opacity=".06"/></pattern></defs>
      <rect width="400" height="400" fill="url(#g6)"/><rect width="400" height="400" fill="url(#gr6)"/>
      <g transform="translate(200 40) rotate(-8)">
        <rect x="-70" y="0" width="140" height="250" rx="22" fill="#18181b" stroke="#ec203a" stroke-width="3"/>
        <rect x="-58" y="14" width="116" height="222" rx="12" fill="#0b0b0d"/>
        <rect x="-46" y="28" width="60" height="8" rx="4" fill="#fff" fill-opacity=".7"/>
        <g fill="#ec203a"><rect x="-46" y="50" width="44" height="44" rx="8"/><rect x="4" y="50" width="44" height="44" rx="8" fill-opacity=".55"/><rect x="-46" y="102" width="44" height="44" rx="8" fill-opacity=".55"/><rect x="4" y="102" width="44" height="44" rx="8"/><rect x="-46" y="154" width="44" height="44" rx="8" fill-opacity=".35"/><rect x="4" y="154" width="44" height="44" rx="8" fill-opacity=".35"/></g>
      </g>
      <circle cx="330" cy="70" r="80" fill="#ec203a" fill-opacity=".15"/>
    </svg>'''
arts = arts[:1] + [PORTAL_ART] + arts[1:]

CSS = """<style>
main{position:relative;padding:8px 16px 40px;display:grid;gap:26px}
.item{--c:354 84% 52%}
.card{position:relative;display:flex;flex-direction:column;min-height:380px;border-radius:18px;overflow:hidden;color:#fff;text-decoration:none;
 box-shadow:0 0 40px -15px hsl(var(--c)/.5),0 0 0 1px rgba(255,255,255,.08);transition:transform .5s ease-in-out,box-shadow .5s ease-in-out}
.card:hover,.card:focus-visible{transform:scale(1.05);box-shadow:0 0 60px -15px hsl(var(--c)/.75),0 0 0 1px hsl(var(--c)/.5)}
.card:focus-visible{outline:3px solid #fff;outline-offset:3px}
.art{position:absolute;inset:0;transition:transform .5s ease-in-out}
.art svg{width:100%;height:100%;display:block}
.card:hover .art,.card:focus-visible .art{transform:scale(1.1)}
.ov{position:absolute;inset:0;background:linear-gradient(to top,hsl(var(--c)/.92),hsl(var(--c)/.6) 30%,transparent 62%)}
.ov2{position:absolute;inset:0;background:linear-gradient(to top,rgba(0,0,0,.55),transparent 55%)}
.ct{position:relative;flex:1;display:flex;flex-direction:column;justify-content:flex-end;padding:70px 22px 22px}
.ctop{position:absolute;top:18px;left:18px;right:18px;display:flex;justify-content:space-between;align-items:center}
.chip{border-radius:99px;background:rgba(0,0,0,.45);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);border:1px solid rgba(255,255,255,.15);padding:4px 12px;font-size:13px;font-weight:600}
.ctop img{height:20px;width:auto;filter:drop-shadow(0 0 8px rgba(0,0,0,.6))}
.ct h2{font-size:30px;line-height:1.05;font-weight:800;letter-spacing:-.01em;text-transform:uppercase}
.st{margin:6px 0 0;font-size:14px;font-weight:500;color:rgba(255,255,255,.85);line-height:1.4}
.cr{margin:12px 0 0;padding:0;list-style:none;display:grid;gap:4px;font-size:14px}
.cr b{font-weight:600}
.pw{font-family:ui-monospace,Menlo,monospace;background:rgba(0,0,0,.35);border:1px solid rgba(255,255,255,.2);border-radius:6px;padding:1px 7px;white-space:nowrap}
.go{margin-top:18px;display:flex;align-items:center;justify-content:space-between;gap:10px;border-radius:10px;padding:12px 16px;
 background:hsl(var(--c)/.22);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border:1px solid hsl(var(--c)/.4);box-shadow:0 12px 26px -6px rgba(0,0,0,.85),0 3px 8px rgba(0,0,0,.55);transition:background .3s,border-color .3s}
.card:hover .go{background:hsl(var(--c)/.42);border-color:hsl(var(--c)/.6)}
.go span{font-family:Archivo,sans-serif;font-size:14px;font-weight:700;letter-spacing:.04em}
.go svg{width:18px;height:18px;flex:none;transition:transform .3s}
.card:hover .go svg{transform:translateX(4px)}
.go.wa{background:rgba(31,168,85,.85);border-color:rgba(255,255,255,.25)}
.card:hover .go.wa{background:#1fa855}
.go small{font-weight:500;opacity:.85;font-size:12px;margin-left:6px}
.extra{display:block;text-align:center;margin:12px auto 0;max-width:46ch;font-size:14px;line-height:1.5;color:var(--mute)}
.extra b{color:#fff}
.extra a{color:#fff;font-weight:600;text-underline-offset:3px}
.extra a:hover{color:var(--red2)}
@media(max-width:380px){.ct h2{font-size:26px}}
.intro{position:relative;border-radius:18px;padding:18px 16px 16px;background:linear-gradient(160deg,#2a0a10,#0f0f11 60%);
 box-shadow:0 0 50px -12px rgba(236,32,58,.6),0 0 0 1px rgba(236,32,58,.55)}
.intro .tag{display:inline-flex;align-items:center;gap:8px;border-radius:99px;background:#ec203a;color:#fff;padding:5px 12px;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.intro .tag i{width:8px;height:8px;border-radius:50%;background:#fff;animation:pulse 1.4s ease-in-out infinite}
@keyframes pulse{50%{opacity:.25}}
.intro h2{margin:12px 0 4px;font-size:26px;line-height:1.1;font-weight:800;text-transform:uppercase}
.intro p{margin:0 0 14px;font-size:14px;color:rgba(255,255,255,.85);line-height:1.4}
.vbox{position:relative;margin:0 auto;max-width:340px;aspect-ratio:9/16;border-radius:14px;overflow:hidden;background:#000}
.vbox video{width:100%;height:100%;display:block;object-fit:cover}
.vplay{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:10px;padding-bottom:28px;border:0;cursor:pointer;color:#fff;
 background:linear-gradient(to top,rgba(0,0,0,.7),transparent 45%);font:700 15px Archivo,sans-serif;letter-spacing:.03em}
.vplay span:first-child{width:72px;height:72px;border-radius:50%;background:#ec203a;display:grid;place-items:center;box-shadow:0 0 0 8px rgba(236,32,58,.3)}
.vplay svg{width:30px;height:30px;margin-left:4px}
.vbox.on .vplay{display:none}
.vcall{display:flex;align-items:center;gap:12px;margin:18px auto 0;max-width:420px;text-align:left;border-radius:14px;padding:12px 14px;background:#ec203a;color:#fff;text-decoration:none;
 box-shadow:0 10px 30px -8px rgba(236,32,58,.8);animation:glow 2s ease-in-out infinite}
@keyframes glow{50%{box-shadow:0 10px 40px -4px rgba(236,32,58,1)}}
.vcall b{display:block;font:800 15px Archivo,sans-serif;text-transform:uppercase;letter-spacing:.02em}
.vcall small{display:block;font-size:13px;opacity:.9}
.vcall .pi{flex:none;width:40px;height:40px;border-radius:50%;background:#fff;color:#ec203a;display:grid;place-items:center}
.vcall .pi svg{width:18px;height:18px;margin-left:3px}
@media (prefers-reduced-motion:reduce){.intro .tag i,.vcall{animation:none}}

</style>
<main class="wrap">
  <section class="intro" id="intro" aria-labelledby="intro-t">
    <span class="tag"><i></i>Comece por aqui</span>
    <h2 id="intro-t">Assista antes de tudo</h2>
    <p>Em 45 segundos, os seus primeiros passos na pós. Assista antes de abrir os acessos abaixo.</p>
    <div class="vbox" id="vbox">
      <video id="vid" src="/assets/boas-vindas.mp4" poster="/assets/boas-vindas.jpg" preload="metadata" playsinline controls></video>
      <button class="vplay" type="button" id="vplay" aria-label="Assistir o vídeo de boas-vindas"><span><svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l13-7.5z"/></svg></span><span>Assistir agora · 45s</span></button>
    </div>
  </section>
  <script>(function(){var b=document.getElementById('vplay'),v=document.getElementById('vid'),x=document.getElementById('vbox');
  v.controls=false;b.onclick=function(){x.classList.add('on');v.controls=true;v.play()};v.onplay=function(){x.classList.add('on');v.controls=true};\n  document.getElementById('vcall').onclick=function(e){e.preventDefault();x.scrollIntoView({behavior:'smooth',block:'center'});b.click()}})();</script>
"""

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
LOGO = '<img src="data:image/webp;base64,LOGO_B64" alt="">'

# Páginas: cada variante só muda o grupo da turma e os textos do topo.
# Para ativar uma variante, preencha "grupo" e "chip" (deixe None para não gerar).
VARIANTS = {
 "presencial": dict(out="index.html", nome="Presencial", desc="Pós presencial",
                    grupo="https://chat.whatsapp.com/EaDAyB5bQN05JN02yJvQiQ", chip="Turma 7 · Presencial"),
 "online":     dict(out="online/index.html", nome="Online", desc="Pós online",
                    grupo=None, chip=None),
 "fellowship": dict(out="fellowship/index.html", nome="Fellowship", desc="Fellowship",
                    grupo=None, chip=None),
}

def make_cards(v):
  return [
 dict(c="354 84% 50%", href=v["grupo"], chip=v["chip"],
      title="Grupo da sua turma", st="Avisos importantes, troca de experiências e networking com médicos na mesma jornada que você.",
      cr="", go="Entrar no grupo", wa=True, small="WhatsApp"),
 dict(c="355 82% 46%", href="https://portal.liberdademedicaedu.com.br", chip="Sem senha",
      title="Portal do Aluno", st="Marque plantões, agende imersões e acompanhe financeiro, aulas e seu histórico acadêmico.",
      cr='<li><b>Login:</b> seu CPF (só números)</li><li><b>Acesso:</b> código de 6 dígitos enviado ao e-mail da matrícula, vale 5 min</li>', go="Acessar o portal", wa=False, small="",
      extra='Código não chegou? Confira o spam. <b>Dica:</b> instale como app "Portal LM" (iPhone: Safari → Compartilhar → Adicionar à Tela de Início · Android: Chrome → Instalar app).'),
 dict(c="350 78% 38%", href="https://liberdade-medica.memberkit.com.br/", chip="Memberkit",
      title="Plataforma de aulas", st="Onde está todo o conteúdo da sua pós.",
      cr='<li><b>Login:</b> seu e-mail</li><li><b>Senha:</b> <span class="pw">123456</span></li>', go="Acessar agora", wa=False, small=""),
 dict(c="357 90% 45%", href="https://plantaoecg.com.br/login", chip="Apoio no plantão",
      title="Plantão ECG", st="Apoio na interpretação de eletrocardiogramas, pra ter mais segurança nos plantões.",
      cr='<li><b>Login:</b> e-mail cadastrado na matrícula</li><li><b>Senha:</b> <span class="pw">LiberdadeMedica123</span></li>', go="Entrar no Plantão ECG", wa=False, small="",
      extra='Primeira vez? <a href="https://plantaoecg.com.br/" target="_blank" rel="noopener">Veja como usar (clique em DEMO)</a>'),
 dict(c="345 70% 32%", href="https://wa.me/5562942630723", chip="24 horas",
      title="Buda do Plantão", st="Orientações, prescrições e triagem nos seus plantões. No primeiro contato, faça o cadastro com os mesmos dados da sua contratação.",
      cr="", go="Chamar o Buda", wa=True, small="(62) 9 4263-0723"),
 dict(c="352 80% 42%", href="https://wa.me/5562981396751", chip="Seg a sex · 9h às 18h",
      title="Central de Suporte", st="Fale direto com o nosso time pra tirar dúvidas e resolver o que precisar.",
      cr="", go="Falar com o Suporte", wa=True, small="(62) 98139-6751"),
  ]

import os
head_tpl = open('src/head_part.html').read()
foot = open('src/foot_part.html').read()
# drop the old tilt script from footer part
i = foot.index('<script>'); j = foot.index('</script>') + len('</script>')
foot = foot[:i] + foot[j:]
logo = open('src/logo.b64').read()

VCALL = ('<a class="vcall" href="#intro" id="vcall"><span class="pi"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l13-7.5z"/></svg></span>'
         '<span><b>Comece por aqui</b><small>Assista o vídeo de boas-vindas (45s)</small></span></a>')

def build(v):
  cards = make_cards(v)

  out = [CSS]
  for art, d in zip(arts, cards):
      cr = f'<ul class="cr">{d["cr"]}</ul>' if d["cr"] else ""
      small = f'<small>{d["small"]}</small>' if d["small"] else ""
      extra = f'<div class="extra">{d["extra"]}</div>' if d.get("extra") else ""
      out.append(f'''  <div class="item" style="--c:{d["c"]}">
    <a class="card" href="{d["href"]}" target="_blank" rel="noopener" aria-label="{d["title"]}: {d["go"]}">
      <div class="art">{art}</div>
      <div class="ov2"></div><div class="ov"></div>
      <div class="ctop"><span class="chip">{d["chip"]}</span>{LOGO}</div>
      <div class="ct">
        <h2>{d["title"]}</h2>
        <p class="st">{d["st"]}</p>
        {cr}
        <div class="go{' wa' if d["wa"] else ''}"><span>{d["go"]}{small}</span>{ARROW}</div>
      </div>
    </a>
    {extra}
  </div>
''')
  out.append('</main>\n\n')
  head = (head_tpl.replace('<title>Central do Aluno – Presencial</title>', f'<title>Central do Aluno – {v["nome"]}</title>')
                .replace('<p>Pós presencial. Salve', f'<p>{v["desc"]}. Salve'))
  head = head.replace('<div class="brand">Liberdade Médica</div>', '<div class="brand">Liberdade Médica</div>\n    ' + VCALL, 1)
  html = head + ''.join(out) + foot
  html = html.replace('LOGO_B64', logo)
  d = os.path.dirname(v["out"])
  if d: os.makedirs(d, exist_ok=True)
  open(v["out"], 'w').write(html)
  print(v["out"], len(html), html.count('LOGO_B64'))

for nome, v in VARIANTS.items():
  if v["grupo"] and v["chip"]:
    build(v)
  else:
    print(f"{nome}: pulado (falta link do grupo/nome da turma)")
