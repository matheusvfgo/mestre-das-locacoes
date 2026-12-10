"""Gera o site do Marketing das Locações.

Uso:  python _src/build.py   (rode na raiz do repositório)

Cada página fica em _src/paginas/*.html (e os artigos em _src/posts/*.html).
O topo de cada arquivo é um comentário com um JSON de dados da página
(caminho, título, descrição, perguntas frequentes...). O script monta o
cabeçalho, o rodapé, as tags de SEO, os dados estruturados, o sitemap e o
robots.txt. A pasta _src não vai para o ar: o GitHub Pages ignora pastas
que começam com "_".

Para trocar de domínio: mude CFG["site"] e o arquivo CNAME, e rode de novo.
"""
import html
import json
import math
import pathlib
import re
import urllib.parse

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SRC = RAIZ / "_src"

CFG = {
    "site": "https://mestredaslocacoes.com.br",
    "marca": "Marketing das Locações",
    "slogan": "Quem aparece primeiro, aluga.",
    "pessoa": "Matheus",
    "whatsapp": "5571991190854",
    "whatsapp_exibicao": "(71) 99119-0854",
    "telefone_schema": "+55-71-99119-0854",
    "instagram": "https://www.instagram.com/mestredaslocacoess/",
    "instagram_exibicao": "@mestredaslocacoess",
    "cidade": "Salvador",
    "uf": "BA",
    "atualizado": "2026-12-10",
    # ID de medição do Google Analytics 4 (G-XXXXXXXXXX). Vazio = sem medição e sem aviso de cookies.
    "ga4": "",
    "versao_assets": "20261210",
}

MSG_PADRAO = "Olá, Matheus! Vi o site do Marketing das Locações e quero conversar sobre a minha locadora."
MSG_SITE = "Olá, Matheus! Vi o site do Marketing das Locações e quero um orçamento de site."

MENU = [
    ("Google Ads", "/google-ads-para-locadoras/"),
    ("Site para locadora", "/site-para-locadora-de-equipamentos/"),
    ("Site institucional", "/criacao-de-sites-salvador/"),
    ("Blog", "/blog/"),
]


def wa(msg=MSG_PADRAO):
    return f"https://wa.me/{CFG['whatsapp']}?text={urllib.parse.quote(msg)}"


def esc(t):
    return html.escape(t, quote=True)


def url_abs(caminho):
    return CFG["site"] + caminho


SIMBOLO = ('<svg class="simbolo" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
           '<g fill="currentColor"><rect x="10" y="10" width="8" height="38" rx="1.5"/>'
           '<rect x="46" y="10" width="8" height="38" rx="1.5"/><rect x="6" y="48" width="16" height="5" rx="1.5"/>'
           '<rect x="42" y="48" width="16" height="5" rx="1.5"/></g>'
           '<path d="M14 14 32 38 50 14" fill="none" stroke="currentColor" stroke-width="6.5"/></svg>')

ICONE_WHATS = ('<svg viewBox="0 0 32 32" aria-hidden="true" focusable="false"><path fill="currentColor" d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.4.7 4.7 1.9 6.7L3 29l6.9-2.1c1.9 1 4 1.6 6.1 1.6 7 0 12.7-5.6 12.7-12.6S23 3 16 3Zm0 23.1c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.1 1.2 1.3-4-.3-.4a10.4 10.4 0 0 1-1.6-5.6C5.5 9.8 10.2 5.2 16 5.2s10.5 4.6 10.5 10.4S21.8 26.1 16 26.1Zm5.8-7.8c-.3-.2-1.9-.9-2.2-1-.3-.1-.5-.2-.7.2-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.3-.5-2.5-1.6-.9-.8-1.6-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.5-.6.3-.5c.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.1-1.2 2.8s1.2 3.2 1.4 3.4c.2.2 2.4 3.6 5.7 5 .8.4 1.4.6 1.9.7.8.3 1.6.2 2.2.1.7-.1 1.9-.8 2.2-1.5.3-.7.3-1.4.2-1.5-.1-.2-.3-.3-.6-.4Z"/></svg>')


# ---------------------------------------------------------------- leitura das páginas

def ler(arquivo):
    texto = arquivo.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->\s*", texto, re.S)
    if not m:
        raise SystemExit(f"{arquivo.name}: falta o comentário com os dados da página")
    meta = json.loads(m.group(1))
    meta["corpo"] = texto[m.end():]
    meta["arquivo"] = arquivo.name
    return meta


def substituir(t):
    trocas = {
        "{{WA}}": esc(wa()),
        "{{WA_SITE}}": esc(wa(MSG_SITE)),
        "{{WA_EXIBICAO}}": CFG["whatsapp_exibicao"],
        "{{INSTAGRAM}}": CFG["instagram"],
        "{{IG_EXIBICAO}}": CFG["instagram_exibicao"],
        "{{WHATSAPP_NUMERO}}": CFG["whatsapp"],
        "{{ICONE_WHATS}}": ICONE_WHATS,
        "{{SIMBOLO}}": SIMBOLO,
    }
    for k, v in trocas.items():
        t = t.replace(k, v)
    return t


# ---------------------------------------------------------------- dados estruturados

ORG_ID = CFG["site"] + "/#org"
PESSOA_ID = CFG["site"] + "/#matheus"
SITE_ID = CFG["site"] + "/#site"


def schema_base():
    org = {
        "@type": "ProfessionalService",
        "@id": ORG_ID,
        "name": CFG["marca"],
        "url": CFG["site"] + "/",
        "logo": url_abs("/assets/marca/icon-512.png"),
        "image": url_abs("/assets/marca/og.jpg"),
        "description": "Google Ads e site para locadora de equipamentos. Também faz site institucional para outras empresas.",
        "slogan": CFG["slogan"],
        "telephone": CFG["telefone_schema"],
        "address": {"@type": "PostalAddress", "addressLocality": CFG["cidade"],
                    "addressRegion": CFG["uf"], "addressCountry": "BR"},
        "areaServed": {"@type": "Country", "name": "Brasil"},
        "founder": {"@id": PESSOA_ID},
        "sameAs": [CFG["instagram"]],
    }
    pessoa = {
        "@type": "Person",
        "@id": PESSOA_ID,
        "name": CFG["pessoa"],
        "jobTitle": "Especialista em Google Ads para locadoras de equipamentos",
        "worksFor": {"@id": ORG_ID},
        "sameAs": [CFG["instagram"]],
    }
    site = {
        "@type": "WebSite",
        "@id": SITE_ID,
        "url": CFG["site"] + "/",
        "name": CFG["marca"],
        "inLanguage": "pt-BR",
        "publisher": {"@id": ORG_ID},
    }
    return [org, pessoa, site]


def schema_pagina(p):
    grafo = schema_base()
    url = url_abs(p["path"])
    grafo.append({
        "@type": "WebPage", "@id": url + "#pagina", "url": url, "name": p["title"],
        "description": p["description"], "isPartOf": {"@id": SITE_ID}, "inLanguage": "pt-BR",
    })
    if p.get("breadcrumb"):
        grafo.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": nome, "item": url_abs(cam)}
                for i, (nome, cam) in enumerate(p["breadcrumb"])
            ],
        })
    if p.get("servico"):
        s = p["servico"]
        area = ({"@type": "City", "name": s["cidade"]} if s.get("cidade")
                else {"@type": "Country", "name": "Brasil"})
        grafo.append({
            "@type": "Service", "name": s["nome"], "serviceType": s["tipo"],
            "description": p["description"], "provider": {"@id": ORG_ID},
            "areaServed": area, "url": url,
        })
    if p.get("faq"):
        grafo.append({
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", r)}}
                for q, r in p["faq"]
            ],
        })
    if p.get("post"):
        grafo.append({
            "@type": "BlogPosting",
            "headline": p["h1"],
            "description": p["description"],
            "datePublished": p["post"]["data"],
            "dateModified": p["post"].get("atualizado", p["post"]["data"]),
            "author": {"@id": PESSOA_ID},
            "publisher": {"@id": ORG_ID},
            "mainEntityOfPage": url,
            "image": url_abs("/assets/marca/og.jpg"),
            "inLanguage": "pt-BR",
        })
    return json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False,
                      separators=(",", ":"))


# ---------------------------------------------------------------- pedaços do layout

def cabeca(p):
    v = CFG["versao_assets"]
    url = url_abs(p["path"])
    robots = '<meta name="robots" content="noindex">' if p.get("noindex") else ""
    og_tipo = "article" if p.get("post") else "website"
    ga = f' data-ga4="{esc(CFG["ga4"])}"' if CFG["ga4"] else ""
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(p["title"])}</title>
<meta name="description" content="{esc(p["description"])}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_tipo}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{esc(CFG["marca"])}">
<meta property="og:title" content="{esc(p.get("og_title", p["title"]))}">
<meta property="og:description" content="{esc(p["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url_abs('/assets/marca/og.jpg')}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(CFG["marca"])}: Google Ads e site para locadora de equipamentos">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1628">
<script>document.documentElement.classList.add("js")</script>
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/marca/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/marca/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo+Narrow:wght@500;700&family=Archivo:wght@400;600;700&display=swap">
{p.get("head_extra", "")}<link rel="stylesheet" href="/assets/css/site.css?v={v}">
<script type="application/ld+json">{schema_pagina(p)}</script>
</head>
<body{ga}>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
"""


def topo(p):
    itens = []
    for nome, cam in MENU:
        atual = ' aria-current="page"' if p["path"] == cam or (cam == "/blog/" and p["path"].startswith("/blog/")) else ""
        itens.append(f'<li><a href="{cam}"{atual}>{nome}</a></li>')
    return f"""<header class="topo">
  <div class="container topo-linha">
    <a class="marca" href="/" aria-label="{esc(CFG["marca"])}, página inicial">{SIMBOLO}<span class="marca-nome">Marketing <span class="das">das</span> Locações</span></a>
    <button class="menu-botao" type="button" aria-expanded="false" aria-controls="menu"><span class="menu-icone" aria-hidden="true"></span><span class="sr">Abrir menu</span></button>
    <nav class="menu" id="menu" aria-label="Principal">
      <ul>{''.join(itens)}</ul>
      <a class="botao botao--pequeno" href="/diagnostico/">Diagnóstico grátis</a>
    </nav>
  </div>
</header>
"""


def trilha(p):
    if not p.get("breadcrumb"):
        return ""
    partes = []
    for i, (nome, cam) in enumerate(p["breadcrumb"]):
        if i == len(p["breadcrumb"]) - 1:
            partes.append(f'<li aria-current="page">{esc(nome)}</li>')
        else:
            partes.append(f'<li><a href="{cam}">{esc(nome)}</a></li>')
    return f'<nav class="trilha" aria-label="Você está em"><ol>{"".join(partes)}</ol></nav>'


def faq_html(p):
    if not p.get("faq"):
        return ""
    itens = "".join(
        f'<details class="pergunta"><summary>{esc(q)}</summary><div class="resposta"><p>{r}</p></div></details>'
        for q, r in p["faq"]
    )
    titulo = p.get("faq_titulo", "Perguntas que sempre aparecem")
    return f"""<section class="secao secao--papel" aria-labelledby="faq-titulo">
  <div class="container estreito">
    <p class="sobretitulo">Perguntas frequentes</p>
    <h2 id="faq-titulo">{esc(titulo)}</h2>
    <div class="perguntas">{itens}</div>
  </div>
</section>
"""


def rodape(posts):
    links_posts = "".join(f'<li><a href="{q["path"]}">{esc(q["curto"])}</a></li>' for q in posts)
    return f"""<footer class="rodape">
  <div class="container rodape-grade">
    <div class="rodape-marca">
      <a class="marca" href="/">{SIMBOLO}<span class="marca-nome">Marketing <span class="das">das</span> Locações</span></a>
      <p class="slogan">{esc(CFG["slogan"])}</p>
      <p>Google Ads e site para locadora de equipamentos. {CFG["cidade"]}, {CFG["uf"]}.</p>
    </div>
    <div>
      <p class="rodape-titulo">Serviços</p>
      <ul>
        <li><a href="/google-ads-para-locadoras/">Google Ads para locadora</a></li>
        <li><a href="/site-para-locadora-de-equipamentos/">Site para locadora</a></li>
        <li><a href="/criacao-de-sites-salvador/">Site institucional em Salvador</a></li>
        <li><a href="/diagnostico/">Diagnóstico grátis</a></li>
      </ul>
    </div>
    <div>
      <p class="rodape-titulo">Blog</p>
      <ul>{links_posts}</ul>
    </div>
    <div>
      <p class="rodape-titulo">Contato</p>
      <ul>
        <li><a href="{esc(wa())}" data-evento="whatsapp_click" rel="noopener" target="_blank">WhatsApp {CFG["whatsapp_exibicao"]}</a></li>
        <li><a href="{CFG["instagram"]}" rel="noopener" target="_blank">Instagram {CFG["instagram_exibicao"]}</a></li>
      </ul>
    </div>
  </div>
  <div class="container rodape-base">
    <p>© <span data-ano>2026</span> {esc(CFG["marca"])}</p>
    <p><a href="/privacidade.html">Privacidade</a> · <a href="/termos.html">Termos de uso</a></p>
  </div>
</footer>
<a class="whats-fixo" href="{esc(wa())}" data-evento="whatsapp_click" rel="noopener" target="_blank" aria-label="Conversar no WhatsApp">{ICONE_WHATS}</a>
<script src="/assets/js/site.js?v={CFG["versao_assets"]}" defer></script>
</body>
</html>
"""


def leitura_min(corpo):
    palavras = len(re.sub("<[^>]+>", " ", corpo).split())
    return max(2, math.ceil(palavras / 200))


def data_br(iso):
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
             "setembro", "outubro", "novembro", "dezembro"]
    a, m, d = iso.split("-")
    return f"{int(d)} de {meses[int(m) - 1]} de {a}"


def montar(p, posts):
    corpo = substituir(p["corpo"])
    corpo = corpo.replace("<!--TRILHA-->", trilha(p))
    if p.get("post"):
        corpo = corpo.replace(
            "<!--POST_META-->",
            f'<p class="post-meta">Por {CFG["pessoa"]} · <time datetime="{p["post"]["data"]}">'
            f'{data_br(p["post"]["data"])}</time> · {leitura_min(p["corpo"])} min de leitura</p>')
    if "<!--LISTA_POSTS-->" in corpo:
        cards = "".join(
            f'<article class="card-post"><p class="post-meta"><time datetime="{q["post"]["data"]}">{data_br(q["post"]["data"])}</time> · {leitura_min(q["corpo"])} min</p>'
            f'<h2><a href="{q["path"]}">{esc(q["h1"])}</a></h2><p>{esc(q["post"]["resumo"])}</p>'
            f'<a class="link-seta" href="{q["path"]}" aria-hidden="true" tabindex="-1">Ler o artigo</a></article>'
            for q in posts)
        corpo = corpo.replace("<!--LISTA_POSTS-->", cards)
    if "<!--FAQ-->" in corpo:
        corpo = corpo.replace("<!--FAQ-->", faq_html(p))
    else:
        corpo += faq_html(p)
    return cabeca(p) + topo(p) + f'<main id="conteudo">\n{corpo}\n</main>\n' + rodape(posts)


def destino(caminho):
    if caminho.endswith("/"):
        return RAIZ / caminho.strip("/") / "index.html" if caminho != "/" else RAIZ / "index.html"
    return RAIZ / caminho.lstrip("/")


def main():
    paginas = [ler(a) for a in sorted((SRC / "paginas").glob("*.html"))]
    posts = sorted([ler(a) for a in (SRC / "posts").glob("*.html")],
                   key=lambda q: (q["post"]["data"], -q["post"].get("ordem", 0)), reverse=True)
    todas = paginas + posts
    caminhos = set()
    for p in todas:
        if p["path"] in caminhos:
            raise SystemExit(f"caminho repetido: {p['path']}")
        caminhos.add(p["path"])
        alvo = destino(p["path"])
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(montar(p, posts), encoding="utf-8")
        print("ok", p["path"])

    no_mapa = [p for p in todas if not p.get("noindex")]
    linhas = "".join(
        f"  <url><loc>{url_abs(p['path'])}</loc><lastmod>{p.get('post', {}).get('atualizado', p.get('post', {}).get('data', CFG['atualizado']))}</lastmod></url>\n"
        for p in no_mapa)
    (RAIZ / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + linhas + "</urlset>\n",
        encoding="utf-8")
    (RAIZ / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {CFG['site']}/sitemap.xml\n", encoding="utf-8")
    print("ok sitemap.xml e robots.txt:", len(no_mapa), "páginas no mapa")


if __name__ == "__main__":
    main()
