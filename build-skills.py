#!/usr/bin/env python3
"""Gera as paginas da colecao Skills Abertas a partir dos arquivos .md.

Uso: python3 build-skills.py [--preview]
--preview gera uma copia em _preview/ com o formulario simulado (sem rede),
para aprovacao antes de subir.
"""
import re, sys, pathlib, zipfile, markdown

ROOT = pathlib.Path(__file__).parent
PREVIEW = "--preview" in sys.argv
SB_URL = "https://frbwozhudkjiidwxsnuf.supabase.co"
SB_KEY = "sb_publishable_zatkDozUksqw3ZbuC0jnrQ_PYTC9aJX"

MATERIAIS = [
    {
        "slug": "portfolio-como-produto",
        "num": "01",
        "titulo": "Portfólio como Produto",
        "subtitulo": "Método para designers de UX e de produto, de research a implementação",
        "busca": "Portfólio UX como Produto: método para designers, por Diéville",
        "desc": "Método em sete fases para montar ou reconstruir um portfólio de UX e de produto, com apoio de IA. Licença CC BY 4.0, grátis.",
        "versao": "2.0",
        "data": "nov 2026",
        "estado": "publicado",
        "tempo": "25 min de leitura",
        "pacote": ["portfolio-como-produto.md", "arquivo-de-contexto.md"],
        "resumo": "Portfólio não é entrega, é produto: tem público, hipótese, versão e ciclo de revisão. Sete fases, do objetivo à manutenção, com prompts prontos para qualquer IA e uma tabela de adaptação por papel.",
    },
]

CSS = """
:root{color-scheme:dark;--bg:#0F0E14;--surface:#19171F;--alt:#14121B;--ink:#F2F1F6;--text2:#C4C2CE;--text3:#9A98A6;--line:#2C2935;--chip:#252231;--accent:#7E7CCC}
*{box-sizing:border-box}
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
body{margin:0;background:var(--bg);color:var(--ink);font-family:'Inter',system-ui,sans-serif;line-height:1.6}
a{color:inherit}a:hover{opacity:.8}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid var(--accent);outline-offset:3px;border-radius:4px}
.mono{font-family:'JetBrains Mono',monospace}
.w{max-width:1120px;margin:0 auto;padding:0 32px}
.topbar{position:sticky;top:0;z-index:50;background:rgba(15,14,20,.88);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid transparent;transition:transform .3s,border-color .3s}
.topbar.down{transform:translateY(-100%)}.topbar.sc{border-color:var(--line)}
@media (prefers-reduced-motion:reduce){.topbar{transition:none}}
nav.top{display:flex;justify-content:space-between;align-items:center;padding:24px 0;font-family:'JetBrains Mono',monospace;font-size:13px}
nav.top .l{display:flex;gap:24px;align-items:center}nav.top a{text-decoration:none}
nav.top a[aria-current="page"]{color:var(--accent)}
nav.top .cta{padding:8px 14px;border-radius:8px;background:var(--accent);color:#0F0E14}
.eyebrow{font-family:'JetBrains Mono',monospace;font-size:13px;color:var(--accent);letter-spacing:.04em}
h1{font-size:52px;line-height:1.04;letter-spacing:-.03em;margin:16px 0 20px}
h2{font-size:34px;line-height:1.14;letter-spacing:-.02em;margin:0 0 16px}
h3{font-size:20px;margin:0 0 6px}
p{margin:0 0 14px;color:var(--text2);font-size:16px}
.lede{font-size:18px;max-width:660px;color:var(--text2)}
section.blk{padding:72px 0;border-top:1px solid var(--line)}
.btn{display:inline-flex;align-items:center;gap:8px;font:inherit;font-weight:600;border:0;border-radius:10px;padding:13px 20px;background:var(--accent);color:#0F0E14;cursor:pointer;text-decoration:none}
.btn.ghost{background:transparent;border:1px solid var(--line);color:var(--ink)}
.btn[disabled]{opacity:.6;cursor:progress}
footer{max-width:1120px;margin:0 auto;padding:32px;display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;font-size:14px;color:var(--text3)}
/* capa do material */
.cover{display:grid;grid-template-columns:1.25fr .75fr;gap:56px;align-items:start;padding:56px 0 72px}
.ficha{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:8px 24px 24px}
.meta{list-style:none;margin:0;padding:0}
.meta li{display:flex;justify-content:space-between;align-items:baseline;gap:16px;padding:14px 0;border-bottom:1px solid var(--line);font-size:14px;color:var(--text2)}
.meta li.files{flex-direction:column;align-items:stretch;gap:8px}
.meta li.files .fl{display:flex;flex-direction:column;gap:5px;font-family:'JetBrains Mono',monospace;font-size:13px;color:var(--text2)}
.meta li:last-child{border-bottom:0;padding-bottom:18px}
.meta b{font-weight:500;color:var(--text3);font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.03em;white-space:nowrap}
.meta span{text-align:right}
.meta li.files span{text-align:left}
.badge{display:inline-flex;align-items:center;gap:8px;font-family:'JetBrains Mono',monospace;font-size:12px;padding:5px 10px;border-radius:99px;background:var(--chip);color:var(--text2)}
.badge.free{background:#1E3A2E;color:#9FE3BE}
.tags{display:flex;gap:8px;flex-wrap:wrap;margin:22px 0 0}
.acts{display:flex;gap:12px;flex-wrap:wrap;margin:24px 0 0}
.duo{display:grid;grid-template-columns:1.05fr .95fr;gap:56px;align-items:start}
.duo .lede{max-width:none}
.sidebox{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:32px 28px 26px}
.sidebox h3{font-size:18px;margin:-2px 0 10px;line-height:1.3}
.sidebox>*:last-child{margin-bottom:0}
.sidebox p{font-size:15px;margin:0 0 14px}
.sidebox p:last-child{margin:0}
.sidebox .acts{margin-top:18px}
@media (max-width:980px){.duo{grid-template-columns:1fr;gap:32px}}
/* leitura */
.read{display:grid;grid-template-columns:260px minmax(0,1fr);gap:56px;padding:0 0 96px}
.toc{position:sticky;top:88px;align-self:start;max-height:calc(100vh - 120px);overflow:auto}
.toc .t{font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--text3);letter-spacing:.06em;margin-bottom:10px}
.toc ol{list-style:none;margin:0;padding:0;counter-reset:t}
.toc li{counter-increment:t}
.toc a{display:block;text-decoration:none;font-size:14px;color:var(--text3);padding:7px 10px;border-left:2px solid var(--line);line-height:1.35}
.toc a:hover{color:var(--ink)}
.toc a.on{color:var(--ink);border-color:var(--accent);background:var(--alt)}
.doc{min-width:0;max-width:760px;font-size:17px}
.doc h2{font-size:30px;margin:64px 0 16px;scroll-margin-top:100px}
.doc h2:first-child{margin-top:0}
.doc h3{font-size:21px;margin:36px 0 10px;scroll-margin-top:100px}
.doc h4{font-size:17px;margin:28px 0 8px;font-family:'JetBrains Mono',monospace;color:var(--accent);font-weight:500}
.doc p{font-size:17px;color:var(--text2);margin:0 0 18px}
.doc strong{color:var(--ink);font-weight:600}
.doc a{color:var(--accent)}
.doc a.btn{color:#0F0E14}.doc a.btn.ghost{color:var(--ink)}
.doc ul,.doc ol{color:var(--text2);padding-left:22px;margin:0 0 20px}
.doc li{margin:8px 0}
.doc li::marker{color:var(--accent)}
.doc hr{border:0;border-top:1px solid var(--line);margin:56px 0}
.doc blockquote{margin:0 0 24px;padding:18px 22px;background:var(--alt);border-left:3px solid var(--accent);border-radius:0 10px 10px 0}
.doc blockquote p{margin:0 0 8px;font-size:16px}.doc blockquote p:last-child{margin:0}
.doc table{width:100%;border-collapse:collapse;font-size:15px;margin:0 0 24px;display:block;overflow-x:auto;white-space:normal}
.doc th,.doc td{text-align:left;padding:12px 14px;border-bottom:1px solid var(--line);vertical-align:top;color:var(--text2)}
.doc th{font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--text3);font-weight:500;letter-spacing:.03em;border-bottom:1px solid var(--accent);white-space:nowrap}
.doc td strong{color:var(--ink)}
.doc pre{background:var(--alt);border:1px solid var(--line);border-radius:12px;padding:20px;overflow-x:auto;margin:0 0 24px}
.doc pre code{font-family:'JetBrains Mono',monospace;font-size:13.5px;line-height:1.65;color:var(--text2);white-space:pre}
.doc :not(pre)>code{font-family:'JetBrains Mono',monospace;font-size:14px;background:var(--chip);padding:2px 6px;border-radius:5px;color:#D9D6F2}
.doc .cb{flex:0 0 auto;width:18px;height:18px;margin-top:4px;border:1.5px solid var(--text3);border-radius:4px;background:var(--alt)}
.doc li:has(>.cb){display:flex;gap:12px;align-items:flex-start;margin:10px 0}
.doc ul:has(.cb){list-style:none;padding-left:0}
/* download */
.dl{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:28px}
.field{display:flex;flex-direction:column;gap:7px;margin:0 0 18px}
.field label{font-size:13px;color:var(--text3);font-family:'JetBrains Mono',monospace}
input,select{font:inherit;background:var(--alt);border:1px solid var(--line);color:var(--ink);border-radius:10px;padding:13px 14px;width:100%}
.fine{font-size:13px;color:var(--text3);margin:16px 0 0}
.ok{display:none;font-size:16px;color:#9FE3BE;margin:16px 0 0}
.err{display:none;font-size:15px;color:#E07A6B;margin:16px 0 0}
/* barra fixa de download */
.sticky{position:fixed;right:20px;bottom:20px;z-index:60;display:none;align-items:center;gap:14px;background:var(--surface);border:1px solid var(--accent);border-radius:14px;padding:12px 14px 12px 18px;box-shadow:0 18px 40px rgba(0,0,0,.5);max-width:min(420px,calc(100vw - 40px))}
.sticky.on{display:flex}
.sticky p{margin:0;font-size:14px;color:var(--text2);line-height:1.4}
.sticky .btn{padding:10px 14px;font-size:14px;white-space:nowrap}
.sticky .x{background:none;border:0;color:var(--text3);font:inherit;font-size:18px;cursor:pointer;padding:0 2px;line-height:1}
@media (max-width:620px){.sticky{left:16px;right:16px;bottom:16px;max-width:none;padding:12px 14px}.sticky p{font-size:13px}}
@media (prefers-reduced-motion:no-preference){.sticky.on{animation:up .3s ease-out}@keyframes up{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}}
/* chamado no meio da leitura */
.mid{background:var(--alt);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:0 14px 14px 0;padding:24px 26px;margin:48px 0}
.mid b{display:block;font-size:18px;margin-bottom:6px;color:var(--ink)}
.mid p{font-size:16px;margin:0 0 16px}
/* indice da colecao */
.cards{display:grid;gap:20px;margin-top:40px}
.card{display:grid;grid-template-columns:76px minmax(0,1fr) auto;gap:28px;align-items:start;background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:28px 32px;text-decoration:none}
a.card:hover{border-color:var(--accent);opacity:1}
.card .n{font-family:'JetBrains Mono',monospace;font-size:34px;color:var(--accent);line-height:1}
.card h3{font-size:24px;letter-spacing:-.01em;margin:0 0 8px}
.card p{margin:0 0 12px}
.card .tags{display:flex;gap:8px;flex-wrap:wrap}
.card .go{font-family:'JetBrains Mono',monospace;font-size:13px;color:var(--accent);white-space:nowrap;padding-top:8px}
.card.soon{opacity:.6}.card.soon .n{color:var(--text3)}
.prin{display:grid;grid-template-columns:repeat(3,1fr);gap:32px;margin-top:40px}
.prin .it{border-top:2px solid var(--ink);padding-top:16px}
.prin .it .n{font-family:'JetBrains Mono',monospace;color:var(--accent);font-size:12px}
.prin .it p{font-size:15px;margin:6px 0 0}
@media (max-width:980px){.read{grid-template-columns:1fr;gap:0}.toc{position:static;max-height:none;margin-bottom:40px;border-bottom:1px solid var(--line);padding-bottom:24px}}
@media (max-width:820px){
h1{font-size:36px}h2{font-size:28px}.doc h2{font-size:26px}
.cover{grid-template-columns:1fr;gap:32px;padding:32px 0 48px}
.prin{grid-template-columns:1fr}
.card{grid-template-columns:1fr;gap:12px;padding:24px}.card .n{font-size:24px}.card .go{padding-top:0}
.dl{padding:24px}
.w{padding:0 20px}
nav.top .l a:not(.cta){display:none}
}
"""

CLARITY = """<div id="ck" class="ck" hidden role="dialog" aria-label="Aviso de privacidade"><p>Uso o Microsoft Clarity para entender como o site é usado, sem guardar o que você digita. Posso ativar?</p><div><button id="ckY">Pode ativar</button><button id="ckN">Agora não</button></div></div>
<style>.ck{position:fixed;left:16px;right:16px;bottom:16px;max-width:520px;margin:0 auto;z-index:99;background:#19171F;color:#F2F1F6;border:1px solid #2C2935;border-radius:14px;padding:16px 18px;font:14px/1.5 Inter,system-ui,sans-serif;box-shadow:0 18px 40px rgba(0,0,0,.5)}.ck p{margin:0 0 12px;color:#C4C2CE}.ck div{display:flex;gap:10px}.ck button{font:inherit;font-weight:600;border-radius:8px;padding:9px 14px;cursor:pointer;border:1px solid #2C2935;background:transparent;color:#F2F1F6}.ck #ckY{background:#7E7CCC;color:#0F0E14;border-color:#7E7CCC}.ck button:focus-visible{outline:3px solid #7E7CCC;outline-offset:2px}</style>
<script>(function(){var ID="zeotzek2uq";if(!ID)return;var k="dv-clarity",v=null;try{v=localStorage.getItem(k)}catch(e){}
function load(){(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)})(window,document,"clarity","script",ID);window.clarity("consent")}
if(v==="sim"){load();return}if(v==="nao")return;var b=document.getElementById("ck");b.hidden=false;
document.getElementById("ckY").onclick=function(){try{localStorage.setItem(k,"sim")}catch(e){}b.remove();load()};
document.getElementById("ckN").onclick=function(){try{localStorage.setItem(k,"nao")}catch(e){}b.remove()};})();</script>"""

TOPBAR_JS = """<script>(function(){const t=document.getElementById('topbar');let ly=scrollY;addEventListener('scroll',()=>{const y=scrollY;t.classList.toggle('sc',y>10);t.classList.toggle('down',y>ly&&y>200);ly=y},{passive:true})})()</script>"""


def head(title, desc, canonical, extra=""):
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="https://dieville.com.br/img/og.jpg"><meta property="og:url" content="{canonical}"><meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#0F0E14">
<meta name="author" content="Diéville Leandro">
<link rel="icon" href="/favicon.png" type="image/png"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{CSS}</style>{extra}
</head>
<body>
<div class="topbar" id="topbar"><div class="w"><nav class="top" aria-label="Principal"><a href="/" aria-label="Diéville, início" style="display:flex;align-items:center;gap:10px"><img src="/img/logo.svg" alt="Diéville" width="118" height="24" style="display:block"><span style="color:#7E7CCC">v2.2</span></a><span class="l"><a href="/#projetos">Cases</a><a href="/sobre.html">Sobre</a><a href="/skills/" aria-current="page">Skills</a><a class="cta" href="/#contato">Quero conversar</a></span></nav></div></div>"""


def foot(versao=None):
    v = versao or "v2.2 · atualizado em nov 2026"
    return f"""<footer><span>Diéville Leandro, Product Designer © 2026</span><span class="mono">{v}</span></footer>
{TOPBAR_JS}
{CLARITY}</body></html>"""


def slugify(t):
    t = re.sub(r"[`*]", "", t).strip().lower()
    t = (t.replace("á", "a").replace("ã", "a").replace("â", "a").replace("à", "a")
          .replace("é", "e").replace("ê", "e").replace("í", "i").replace("ó", "o")
          .replace("õ", "o").replace("ô", "o").replace("ú", "u").replace("ç", "c"))
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t


def corpo(md_text):
    """Converte o markdown em HTML, sem o frontmatter nem o cabecalho de capa."""
    t = re.sub(r"^---\n.*?\n---\n", "", md_text, flags=re.S)
    linhas = t.split("\n")
    # remove o H1 e o bloco de citacao de abertura (viram a capa da pagina)
    i = 0
    while i < len(linhas) and not linhas[i].startswith("# "):
        i += 1
    i += 1
    while i < len(linhas) and (linhas[i].startswith(">") or linhas[i].strip() == ""):
        i += 1
    t = "\n".join(linhas[i:])
    t = re.sub(r"^(\s*)- \[ \] ", r"\1- <span class='cb'></span>", t, flags=re.M)
    html = markdown.markdown(t, extensions=["tables", "fenced_code", "attr_list", "sane_lists"])
    # ids e sumario a partir dos h2
    toc = []
    def add_id(m):
        nivel, texto = m.group(1), m.group(2)
        s = slugify(re.sub(r"<[^>]+>", "", texto))
        if nivel == "2":
            toc.append((s, re.sub(r"<[^>]+>", "", texto)))
        return f'<h{nivel} id="{s}">{texto}</h{nivel}>'
    html = re.sub(r"<h([23])>(.*?)</h\1>", add_id, html, flags=re.S)
    # caixas de selecao da checklist
    # chamado de download no meio da leitura, antes da primeira fase
    alvo = '<h2 id="fase-0-objetivo-antes-de-tudo">'
    if alvo in html:
        html = html.replace(alvo, MID + alvo, 1)
    return html, toc

MID = """<div class="mid"><b>Vai usar com IA? Leve o pacote.</b>
<p>São dois arquivos: este material em markdown e o arquivo de contexto separado, para colar no início de cada conversa e não repetir o seu histórico toda vez. Grátis, só o e-mail.</p>
<a class="btn" href="#baixar">Baixar o pacote</a></div>"""


def pagina_material(m):
    md_path = ROOT / "skills" / m["slug"] / f"{m['slug']}.md"
    html, toc = corpo(md_path.read_text(encoding="utf-8"))
    canonical = f"https://dieville.com.br/skills/{m['slug']}"
    ld = f"""<script type="application/ld+json">{{"@context":"https://schema.org","@type":"Article","headline":"{m['titulo']}","description":"{m['desc']}","author":{{"@type":"Person","name":"Diéville Leandro","url":"https://dieville.com.br"}},"inLanguage":"pt-BR","datePublished":"2026-11-28","version":"{m['versao']}","license":"https://creativecommons.org/licenses/by/4.0/deed.pt-BR","isAccessibleForFree":true,"url":"{canonical}"}}</script>"""
    tocli = "\n".join(f'<li><a href="#{s}">{t}</a></li>' for s, t in toc)
    dl_js = "PREVIEW" if PREVIEW else "REAL"
    return f"""{head(m['busca'], m['desc'], canonical, ld)}
<main>
<div class="w"><div class="cover">
<div>
<div class="eyebrow">SKILLS ABERTAS · {m['num']}</div>
<h1>{m['titulo']}</h1>
<p class="lede">{m['subtitulo']}.</p>
<p class="lede" style="margin-top:18px">{m['resumo']}</p>
<div class="tags"><span class="badge free">grátis</span><span class="badge">método, não template</span><span class="badge">funciona em qualquer IA</span></div>
<div class="acts"><a class="btn" href="#baixar">Baixar o pacote</a><a class="btn ghost" href="#como-usar-este-arquivo">Começar a ler</a></div>
<p class="fine">O material inteiro está nesta página, grátis e sem cadastro. O pacote em markdown, para colar na sua IA, vai por e-mail.</p>
</div>
<div class="ficha">
<ul class="meta">
<li><b>AUTOR</b><span>Diéville Leandro</span></li>
<li><b>VERSÃO</b><span class="mono">{m['versao']} · {m['data']}</span></li>
<li><b>PARA QUEM</b><span>UX e produto, de júnior a sênior</span></li>
<li><b>LEITURA</b><span>{m['tempo']}</span></li>
<li><b>LICENÇA</b><span>CC BY 4.0</span></li>
<li class="files"><b>PACOTE</b><span class="fl"><span>portfolio-como-produto.md</span><span>arquivo-de-contexto.md</span></span></li>
</ul>
</div>
</div></div>

<div class="w"><div class="read">
<nav class="toc" aria-label="Sumário do material"><div class="t">NESTE MATERIAL</div><ol>{tocli}</ol></nav>
<article class="doc">{html}</article>
</div></div>

<section class="blk" id="baixar"><div class="w"><div class="duo">
<div>
<div class="eyebrow">BAIXAR O PACOTE</div><h2>Dois arquivos para colar na sua IA.</h2>
<p class="lede">O texto desta página você já tem. O pacote entrega o que dá trabalho montar: o material em markdown, pronto para a conversa, e o <strong>arquivo de contexto</strong> separado, aquele que você preenche uma vez e cola no começo de toda sessão, para a IA parar de perguntar quem você é.</p>
<p class="lede">Deixa o e-mail e eu mando o link, mais um aviso quando sair uma versão nova. Sem newsletter, sem lista de disparo.</p>
<p class="fine">Prefere sem e-mail? A leitura desta página é a íntegra do material, e dá para copiar o que quiser. A licença permite.</p>
</div>
<div>
<form class="dl" id="f" novalidate>
<div class="field"><label for="e">Seu e-mail</label><input id="e" name="email" type="email" inputmode="email" autocomplete="email" required placeholder="voce@email.com"></div>
<div class="field"><label for="p">O que você faz (opcional)</label><select id="p" name="papel">
<option value="">Prefiro não dizer</option>
<option>UX Research</option><option>UX Writing</option><option>UI Design</option><option>UX Design</option><option>Product Design</option><option>UX Builder ou Design Engineer</option><option>Estudando ou em transição</option><option>Recruto ou lidero design</option><option>Outra</option>
</select></div>
<button class="btn" id="b" type="submit">Receber o pacote</button>
<p class="ok" id="ok" role="status"></p>
<p class="err" id="er" role="alert"></p>
<p class="fine">Guardo só o e-mail e o papel, para medir uso e avisar de versão nova. Nada de lista comprada, nada de repasse. Você pode pedir a remoção quando quiser.</p>
</form>
</div>
</div></div></section>

<section class="blk"><div class="w"><div class="duo">
<div>
<div class="eyebrow">LICENÇA E CRÉDITO</div><h2>Use, adapte, ensine. Só mantenha o crédito.</h2>
<p class="lede">Este material está sob <a href="https://creativecommons.org/licenses/by/4.0/deed.pt-BR" target="_blank" rel="noopener" style="color:#7E7CCC">Creative Commons Atribuição 4.0</a>. Você pode copiar, traduzir, adaptar e usar em mentoria, aula ou consultoria, inclusive pagas, desde que cite o autor e aponte para o original. Ao adaptar, diga o que mudou.</p>
</div>
<div class="sidebox">
<h3>Usou e funcionou?</h3>
<p>Me conta. Relato de uso real é o que orienta a próxima versão, e é a única coisa que eu peço de volta.</p>
<div class="acts"><a class="btn ghost" href="https://linkedin.com/in/dieville" target="_blank" rel="noopener">No LinkedIn ↗</a><a class="btn ghost" href="mailto:dieville@gmail.com?subject=Usei%20o%20Portf%C3%B3lio%20como%20Produto">Por e-mail</a></div>
</div>
</div></div></section>

<section class="blk"><div class="w"><div class="duo">
<div>
<div class="eyebrow">COLEÇÃO</div><h2>Tem mais vindo.</h2>
<p class="lede">As Skills Abertas são os métodos que eu uso no dia a dia, publicados um por vez. Material novo só nasce de prática que eu já faço de verdade, não de pesquisa feita para escrever conteúdo.</p>
</div>
<div class="sidebox">
<h3>Próximo material</h3>
<p>Em preparo. Os candidatos: pesquisa com pouco tempo e pouco orçamento, design system começando do zero, handoff que o dev lê, e IA no processo por fase do Double Diamond.</p>
<div class="acts"><a class="btn ghost" href="/skills/">Ver a coleção</a></div>
</div>
</div></div></section>
<div class="sticky" id="sb" role="complementary" aria-label="Atalhos da página">
<p id="sbt">Pacote em markdown para colar na sua IA. Grátis.</p>
<a class="btn" id="sba" href="#baixar">Baixar</a>
<button class="x" type="button" id="sbx" aria-label="Fechar atalho">✕</button>
</div>
</main>
<script>
(function(){{
 var SB=document.getElementById('sb'),X=document.getElementById('sbx'),DL=document.getElementById('baixar'),
     T=document.getElementById('sbt'),A=document.getElementById('sba'),fechado=false,modo='';
 try{{fechado=sessionStorage.getItem('dv-sb')==='x'}}catch(e){{}}
 X.onclick=function(){{SB.classList.remove('on');fechado=true;try{{sessionStorage.setItem('dv-sb','x')}}catch(e){{}}}};
 A.addEventListener('click',function(ev){{
  if(modo!=='topo')return;
  ev.preventDefault();
  scrollTo({{top:0,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'}});
  var h=document.querySelector('h1');if(h){{h.setAttribute('tabindex','-1');h.focus({{preventScroll:true}})}}
 }});
 function ver(){{
  if(fechado){{SB.classList.remove('on');return}}
  var ck=document.getElementById('ck');
  if(ck&&!ck.hidden){{SB.classList.remove('on');return}}
  if(scrollY<700){{SB.classList.remove('on');return}}
  var perto=DL.getBoundingClientRect().top<innerHeight-40;
  var novo=perto?'topo':'baixar';
  if(novo!==modo){{
   modo=novo;
   if(modo==='topo'){{T.textContent='Chegou ao fim. Quer voltar para o começo?';A.textContent='↑ Ir ao topo';A.href='#'}}
   else{{T.textContent='Pacote em markdown para colar na sua IA. Grátis.';A.textContent='Baixar';A.href='#baixar'}}
  }}
  SB.classList.add('on');
 }}
 addEventListener('scroll',ver,{{passive:true}});setTimeout(ver,1200);
}})();
(function(){{
 var MODO="{dl_js}",F=document.getElementById('f'),B=document.getElementById('b'),OK=document.getElementById('ok'),ER=document.getElementById('er');
 var ARQ="/skills/{m['slug']}/{m['slug']}-pacote.zip";
 function erro(t){{ER.textContent=t;ER.style.display='block';B.disabled=false;B.textContent='Receber o pacote'}}
 function baixar(){{var a=document.createElement('a');a.href=ARQ;a.download="{m['slug']}-pacote.zip";document.body.appendChild(a);a.click();a.remove()}}
 function noCelular(){{try{{return matchMedia('(pointer:coarse)').matches&&innerWidth<900}}catch(e){{return innerWidth<900}}}}
 function fim(texto){{F.querySelectorAll('.field,#b').forEach(function(n){{n.style.display='none'}});OK.textContent=texto;OK.style.display='block'}}
 F.addEventListener('submit',function(ev){{
  ev.preventDefault();ER.style.display='none';
  var email=document.getElementById('e').value.trim(),papel=document.getElementById('p').value;
  if(!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(email)){{erro('Confere o e-mail: faltou alguma coisa.');return}}
  B.disabled=true;B.textContent='Enviando...';
  var origem=new URLSearchParams(location.search).get('utm_source')||document.referrer||'direto';
  if(MODO==="PREVIEW"){{setTimeout(function(){{fim(noCelular()?'Mandei para o seu e-mail. (Mockup.)':'Baixei o pacote aqui e mandei também para o seu e-mail. (Mockup.)')}},600);return}}
  var sb=supabase.createClient('{SB_URL}','{SB_KEY}');
  sb.from('skill_leads').insert({{email:email,papel:papel||null,material:'{m['slug']}',origem:String(origem).slice(0,300)}}).then(function(r){{
   if(r.error&&r.error.code!=='23505'){{erro('Deu problema ao salvar. Tenta de novo em um minuto, ou me escreve em dieville@gmail.com.');return}}
   var movel=noCelular();
   if(movel){{
    fim('Mandei para o seu e-mail. Abra no computador quando for usar: o pacote é um .zip com dois arquivos de texto.');
   }}else{{
    baixar();
    fim('Baixei o pacote aqui. Mandei também para o seu e-mail, para você achar quando precisar e receber as versões novas.');
   }}
   sb.functions.invoke('enviar-skill',{{body:{{email:email,material:'{m['slug']}'}}}}).then(function(x){{
     if(x&&x.error){{
      OK.textContent=movel
       ?'Pedido registrado, mas o e-mail não saiu agora. Me escreve em dieville@gmail.com que eu mando na mão.'
       :'Baixei o pacote aqui. O e-mail com a sua cópia pode demorar um pouco para chegar.';
     }}
   }});
   try{{window.clarity&&window.clarity('event','skill-download')}}catch(e){{}}
  }});
 }});
}})();
</script>
<script>
(function(){{
 var links=[].slice.call(document.querySelectorAll('.toc a'));
 if(!links.length||!('IntersectionObserver' in window))return;
 var mapa={{}};links.forEach(function(a){{var el=document.getElementById(a.getAttribute('href').slice(1));if(el)mapa[el.id]=a}});
 var ob=new IntersectionObserver(function(es){{
  es.forEach(function(e){{
   if(e.isIntersecting){{links.forEach(function(a){{a.classList.remove('on')}});if(mapa[e.target.id])mapa[e.target.id].classList.add('on')}}
  }});
 }},{{rootMargin:'-90px 0px -75% 0px'}});
 Object.keys(mapa).forEach(function(id){{ob.observe(document.getElementById(id))}});
}})();
</script>
{'' if PREVIEW else '<script src="/js/supabase.js"></script>'}
{foot(f"Portfólio como Produto v{m['versao']} · CC BY 4.0")}"""


def pagina_indice():
    cards = []
    for m in MATERIAIS:
        cards.append(f"""<a class="card" href="/skills/{m['slug']}/">
<span class="n">{m['num']}</span>
<span><h3>{m['titulo']}</h3><p>{m['resumo']}</p><span class="tags"><span class="badge free">grátis</span><span class="badge">{m['tempo']}</span><span class="badge">v{m['versao']}</span><span class="badge">CC BY 4.0</span></span></span>
<span class="go">Ler →</span></a>""")
    cards.append("""<div class="card soon">
<span class="n">02</span>
<span><h3>Em preparo</h3><p>O próximo material sai de algo que eu já pratico todos os dias. Os candidatos: pesquisa com pouco tempo e pouco orçamento, design system começando do zero em time sem design, handoff que o dev lê de verdade, e IA no processo por fase do Double Diamond.</p><span class="tags"><span class="badge">em preparo</span></span></span>
<span class="go mono" style="color:var(--text3)">em breve</span></div>""")
    return f"""{head("Skills Abertas · métodos de design, grátis · Diéville", "Métodos que eu uso no dia a dia de product design, publicados abertamente com licença CC BY 4.0. Começando por Portfólio como Produto.", "https://dieville.com.br/skills/")}
<main>
<div class="w"><div class="cover">
<div>
<div class="eyebrow">SKILLS ABERTAS</div>
<h1>Os métodos que eu uso, abertos.</h1>
<p class="lede">Transformei o meu processo de design em instruções que uma IA consegue seguir. Em vez de guardar, publico: um material por vez, grátis, com licença que permite adaptar e ensinar. Método, não template, então o resultado de cada pessoa sai diferente.</p>
<p class="lede" style="margin-top:18px">Para gente de UX e de produto: research, writing, UI, UX, product design e quem também constrói.</p>
</div>
<div class="ficha">
<ul class="meta">
<li><b>MATERIAIS</b><span>1 publicado, 1 em preparo</span></li>
<li><b>PREÇO</b><span>grátis, sempre</span></li>
<li><b>FORMATO</b><span>Leitura aberta e markdown</span></li>
<li><b>LICENÇA</b><span>CC BY 4.0</span></li>
<li><b>AUTOR</b><span><a href="/sobre.html" style="color:#7E7CCC">Diéville Leandro</a></span></li>
</ul>
</div>
</div></div>

<section class="blk" style="border-top:0;padding-top:0"><div class="w">
<div class="cards">{''.join(cards)}</div>
</div></section>

<section class="blk"><div class="w">
<div class="eyebrow">COMO ESTES MATERIAIS SÃO FEITOS</div><h2>Três regras que eu sigo.</h2>
<div class="prin">
<div class="it"><span class="n">01</span><h3>Só o que eu pratico</h3><p>Material novo nasce de método que eu já uso no trabalho, não de pesquisa feita para escrever conteúdo.</p></div>
<div class="it"><span class="n">02</span><h3>Método, não receita</h3><p>Entrego as perguntas, os critérios e os prompts. As respostas são de quem usa, então dois portfólios feitos com o mesmo material não ficam parecidos.</p></div>
<div class="it"><span class="n">03</span><h3>Versão à vista</h3><p>Cada material tem número de versão e changelog. Mudou de ideia, aparece. É o mesmo jeito que eu trato o portfólio.</p></div>
</div>
</div></section>

<section class="blk"><div class="w"><div class="duo">
<div>
<div class="eyebrow">MENTORIA</div><h2>Prefere com alguém do lado?</h2>
<p class="lede">Além dos materiais, mentoro designers em início ou transição de carreira, com encontros, trilha e metas combinadas no começo. O que a gente trabalha junto: leitura de portfólio, discovery, apresentação de cases, uso de IA no dia a dia e preparação para entrevistas.</p>
</div>
<div class="sidebox">
<h3>Como funciona</h3>
<p>Encontros combinados, trilha por etapas e uma área própria para acompanhar materiais, metas e o que mudou a cada conversa.</p>
<div class="acts"><a class="btn ghost" href="/sobre.html#mentoria">Ver como funciona</a><a class="btn" href="/#contato">Quero conversar</a></div>
</div>
</div></div></section>
</main>
{foot("Skills Abertas · CC BY 4.0")}"""


def main():
    destino = ROOT / ("_preview" if PREVIEW else ".")
    (destino / "skills" / "portfolio-como-produto").mkdir(parents=True, exist_ok=True)
    (destino / "skills" / "index.html").write_text(pagina_indice(), encoding="utf-8")
    for m in MATERIAIS:
        pasta = destino / "skills" / m["slug"]
        (pasta / "index.html").write_text(pagina_material(m), encoding="utf-8")
        if PREVIEW:
            for arq in m["pacote"]:
                (pasta / arq).write_text(
                    (ROOT / "skills" / m["slug"] / arq).read_text(encoding="utf-8"), encoding="utf-8")
        # pacote .zip com os arquivos do material
        with zipfile.ZipFile(pasta / f"{m['slug']}-pacote.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for arq in m["pacote"]:
                z.write(ROOT / "skills" / m["slug"] / arq, arq)
            z.writestr("LEIA-ME.txt",
                f"{m['titulo']} v{m['versao']}, por Dieville Leandro\n"
                f"Metodo para designers de UX e de produto.\n\n"
                f"portfolio-como-produto.md  o material completo, para colar na sua IA\n"
                f"arquivo-de-contexto.md     o contexto do seu portfolio, para preencher e colar no inicio de cada conversa\n\n"
                f"Versao sempre atualizada em https://dieville.com.br/skills/{m['slug']}\n"
                f"Licenca CC BY 4.0: use, adapte e compartilhe mantendo o credito.\n")
    print(("preview" if PREVIEW else "producao") + " gerado em " + str(destino))


main()
