"""
Gera o site estático da BGE Energia.

    python build.py        -> gera os .html na raiz do projeto
    python serve.py        -> servidor local em http://localhost:5520 (com URLs limpas, igual à Vercel)

Para atualizar conteúdo, edite os arquivos em _src/:
  site.json     dados da empresa (telefone, endereço, links...)
  cases.json    projetos/cases (aparecem em /cases e os destaques na home)
  cidades.json  páginas locais de SEO (/energia-solar-<cidade>)
  pages/*.html  textos de cada página
"""
import html
import json
import re
import time
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).parent
SRC = RAIZ / "_src"

site = json.loads((SRC / "site.json").read_text(encoding="utf-8"))
cases = json.loads((SRC / "cases.json").read_text(encoding="utf-8"))["cases"]
cidades = json.loads((SRC / "cidades.json").read_text(encoding="utf-8"))["cidades"]
VERSAO = time.strftime("%Y%m%d%H%M")

TIPOS = {
    "residencial": "Residencial",
    "comercial": "Comercial / Indústria",
    "rural": "Rural / Agro",
    "usina": "Usina de solo",
}

esc = html.escape


def slugify(txt):
    txt = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", txt.lower()).strip("-")


# ---------------------------------------------------------------- componentes

def foto_ou_placeholder(c, classe="case-foto"):
    if c.get("foto"):
        return (f'<div class="{classe}"><img src="/img/cases/{esc(c["foto"])}" '
                f'alt="{esc(c["titulo"])} — sistema de energia solar em {esc(c["cidade"])}" '
                f'loading="lazy" decoding="async"></div>')
    return f'<div class="{classe} ph ph-{c["tipo"]}" role="img" aria-label="Ilustração: {esc(TIPOS[c["tipo"]])}"></div>'


def metricas(c):
    itens = [
        ("kwp", "kWp"), ("modulos", "módulos"), ("geracao_mensal", "kWh/mês"), ("economia", "economia"),
    ]
    out = [f'<li><strong>{esc(str(c[k]))}</strong><span>{rot}</span></li>' for k, rot in itens if c.get(k)]
    return f'<ul class="case-metricas">{"".join(out)}</ul>' if out else ""


def card_case(c):
    link_ini = f'<a class="case-link" href="/cases/{c["slug"]}">' if c.get("pagina") else ""
    link_fim = "</a>" if c.get("pagina") else ""
    mais = '<span class="case-mais">Ver case completo →</span>' if c.get("pagina") else ""
    video = '<span class="case-video-tag">▶ vídeo</span>' if c.get("video") else ""
    return f"""
<article class="case-card" data-tipo="{c['tipo']}" data-cidade="{esc(c['cidade'])}">
  {link_ini}
  {foto_ou_placeholder(c)}
  <div class="case-corpo">
    <div class="case-tags"><span class="tag tag-{c['tipo']}">{TIPOS[c['tipo']]}</span>{video}</div>
    <h3>{esc(c['titulo'])}</h3>
    <p class="case-local"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 00-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 00-7-7zm0 9.5A2.5 2.5 0 1112 6.5a2.5 2.5 0 010 5z" fill="currentColor"/></svg>{esc(c['cidade'])} · {esc(c.get('segmento', ''))}</p>
    <p>{esc(c.get('resumo', ''))}</p>
    {metricas(c)}
    {mais}
  </div>
  {link_fim}
</article>"""


def lite_youtube(vid, titulo):
    return (f'<button type="button" class="yt" data-yt="{vid}" aria-label="Assistir ao vídeo: {esc(titulo)}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy" decoding="async">'
            f'<span class="yt-play" aria-hidden="true"><svg viewBox="0 0 68 48"><path d="M66.5 7.7A8.5 8.5 0 0060.5 1.7C55.2.3 34 .3 34 .3S12.8.3 7.5 1.7A8.5 8.5 0 001.5 7.7C.1 13 .1 24 .1 24s0 11 1.4 16.3a8.5 8.5 0 006 6C12.8 47.7 34 47.7 34 47.7s21.2 0 26.5-1.4a8.5 8.5 0 006-6C67.9 35 67.9 24 67.9 24s0-11-1.4-16.3z" fill="#ff0000"/><path d="M45 24L27 14v20z" fill="#fff"/></svg></span>'
            f'</button>')


def cases_destaque():
    out = []
    for c in [c for c in cases if c.get("destaque")][:4]:
        midia = lite_youtube(c["video"], c["titulo"]) if c.get("video") else foto_ou_placeholder(c, "destaque-foto")
        out.append(f"""
<article class="destaque">
  <div class="destaque-midia">{midia}</div>
  <div class="destaque-corpo">
    <div class="case-tags"><span class="tag tag-{c['tipo']}">{TIPOS[c['tipo']]}</span></div>
    <h3>{esc(c['titulo'])}</h3>
    <p class="case-local">{esc(c['cidade'])}/PR · {esc(c.get('segmento', ''))}</p>
    <p>{esc(c['resumo'])}</p>
    {metricas(c)}
    <a class="link-seta" href="/cases/{c['slug']}">Ver case completo</a>
  </div>
</article>""")
    return "\n".join(out)


def cases_filtros():
    cids = sorted({c["cidade"] for c in cases})
    tipos = "".join(f'<button type="button" class="chip" data-filtro-tipo="{k}" aria-pressed="false">{v}</button>' for k, v in TIPOS.items())
    opts = "".join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in cids)
    return f"""
<div class="filtros" role="group" aria-label="Filtrar cases">
  <div class="chips"><button type="button" class="chip" data-filtro-tipo="todos" aria-pressed="true">Todos</button>{tipos}</div>
  <label class="filtro-cidade"><span class="sr">Cidade</span>
    <select data-filtro-cidade><option value="">Todas as cidades</option>{opts}</select>
  </label>
</div>
<p class="filtro-contagem" data-contagem aria-live="polite"></p>"""


def cases_grid(filtro=None):
    lista = [c for c in cases if (filtro is None or filtro(c))]
    return '<div class="cases-grid" data-cases>' + "".join(card_case(c) for c in lista) + "</div>"


def mapa_unidades():
    # projeção simples lat/lng -> caixa 600x380
    lng0, lng1, lat0, lat1 = -53.55, -51.75, -22.72, -23.62
    def xy(lat, lng):
        return (40 + (lng - lng0) / (lng1 - lng0) * 520, 30 + (lat - lat0) / (lat1 - lat0) * 320)
    sede = next(c for c in cidades if c.get("sede"))
    sx, sy = xy(sede["lat"], sede["lng"])
    linhas, pontos = [], []
    for c in cidades:
        x, y = xy(c["lat"], c["lng"])
        if not c.get("sede"):
            linhas.append(f'<path class="mapa-linha" d="M{sx:.0f} {sy:.0f} Q{(sx+x)/2:.0f} {min(sy,y)-60:.0f} {x:.0f} {y:.0f}"/>')
        # posição do rótulo (anchor, dx, dy) para não sobrepor pontos vizinhos
        rot = {"santa-cruz-de-monte-castelo": ("start", -12, 30), "loanda": ("middle", 6, -18)}
        anc, dx, dy = rot.get(c["slug"], ("start", 16, 5))
        nome = c["nome"] if c["slug"] != "santa-cruz-de-monte-castelo" else "Sta. Cruz de Monte Castelo"
        cls = "mapa-ponto sede" if c.get("sede") else "mapa-ponto"
        pontos.append(
            f'<a href="/energia-solar-{c["slug"]}" class="{cls}"><circle class="pulso" cx="{x:.0f}" cy="{y:.0f}" r="10"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{9 if c.get("sede") else 7}"/>'
            f'<text x="{x+dx:.0f}" y="{y+dy:.0f}" text-anchor="{anc}">{esc(nome)}</text></a>')
    return f"""<svg class="mapa" viewBox="0 0 600 380" role="img" aria-label="Mapa das unidades da BGE no noroeste do Paraná: Maringá (sede), Paranavaí, Loanda e Santa Cruz de Monte Castelo">
  <defs><pattern id="pontilhado" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" class="mapa-grid"/></pattern></defs>
  <path class="mapa-pr" d="M30 70 L120 40 L210 60 L300 30 L380 55 L470 40 L580 80 L590 200 L560 300 L470 360 L330 350 L220 370 L120 330 L60 270 L20 180 Z"/>
  <rect width="600" height="380" fill="url(#pontilhado)" opacity=".7"/>
  <text x="300" y="365" class="mapa-rot" text-anchor="middle">NOROESTE DO PARANÁ</text>
  {''.join(linhas)}{''.join(pontos)}
</svg>"""


def unidades_lista():
    out = []
    for c in cidades:
        end = esc(c["endereco"]) if c.get("endereco") else "Atendimento com agendamento — fale pelo WhatsApp"
        selo = '<span class="tag tag-sede">Sede</span>' if c.get("sede") else ""
        out.append(f"""<li><a href="/energia-solar-{c['slug']}"><strong>{esc(c['nome'])} {selo}</strong><span>{end}</span></a></li>""")
    return '<ul class="unidades-lista">' + "".join(out) + "</ul>"


# ---------------------------------------------------------------- JSON-LD

def ld_negocio(area=None, nome_extra=""):
    d = {
        "@context": "https://schema.org",
        "@type": ["LocalBusiness", "Electrician"],
        "@id": site["dominio"] + "/#empresa",
        "name": "BGE Energia" + nome_extra,
        "description": "Energia solar fotovoltaica e engenharia elétrica no noroeste do Paraná.",
        "url": site["dominio"],
        "telephone": "+" + site["whatsapp"],
        "email": site["email"],
        "foundingDate": site["fundacao"],
        "image": site["dominio"] + "/img/og.jpg",
        "address": {"@type": "PostalAddress", "streetAddress": site["endereco"], "addressLocality": site["cidade"],
                    "addressRegion": site["uf"], "postalCode": site["cep"], "addressCountry": "BR"},
        "geo": {"@type": "GeoCoordinates", "latitude": site["lat"], "longitude": site["lng"]},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                       "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                       "opens": "08:00", "closes": "18:00"}],
        "aggregateRating": {"@type": "AggregateRating", "ratingValue": "5.0", "reviewCount": site["google_avaliacoes"], "bestRating": "5"},
        "areaServed": area or [c["nome"] + ", PR" for c in cidades],
        "sameAs": [site["instagram"], site["facebook"], site["linkedin"], site["youtube"]],
    }
    return d


def ld_faq(perguntas):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in perguntas]}


def ld_script(*objs):
    return "\n".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in objs)


def extrair_faq(conteudo):
    """Lê <details class="faq-item"><summary>P</summary><div>R</div></details> do HTML."""
    itens = re.findall(r'<details class="faq-item">\s*<summary>(.*?)</summary>\s*<div[^>]*>(.*?)</div>\s*</details>', conteudo, re.S)
    limpa = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()
    return [(limpa(q), limpa(a)) for q, a in itens]


# ---------------------------------------------------------------- render

def partial(nome):
    return (SRC / "partials" / f"{nome}.html").read_text(encoding="utf-8")


def render(texto, ctx):
    for _ in range(4):
        texto = re.sub(r"\{\{>\s*([\w-]+)\s*\}\}", lambda m: partial(m.group(1)), texto)
    geradores = {
        "cases_destaque": cases_destaque,
        "cases_filtros": cases_filtros,
        "cases_grid": cases_grid,
        "mapa_unidades": mapa_unidades,
        "unidades_lista": unidades_lista,
    }
    def troca(m):
        k = m.group(1)
        if k in ctx:
            return str(ctx[k])
        if k in geradores:
            return geradores[k]()
        raise KeyError(f"variável desconhecida: {{{{{k}}}}}")
    return re.sub(r"\{\{\s*([\w]+)\s*\}\}", troca, texto)


def legal():
    """Só exibe CNPJ/CREA depois de preenchidos em site.json."""
    ok = lambda k: site.get(k) and site[k] != "CONFIRMAR"
    partes = ([f" · CNPJ {site['cnpj']}"] if ok("cnpj") else []) + ([f" · Resp. técnico CREA-PR {site['crea']}"] if ok("crea") else [])
    return {"rodape_legal": "".join(partes), "cnpj_paren": f" (CNPJ {site['cnpj']})" if ok("cnpj") else ""}


def pagina(conteudo, meta, saida):
    ctx = {**site, **meta, "versao": VERSAO, **legal()}
    corpo = render(conteudo, ctx)
    ctx["content"] = corpo
    ctx.setdefault("jsonld", "")
    ctx.setdefault("wa_msg", "Olá! Vim pelo site da BGE e gostaria de um orçamento.")
    final = render(partial("layout"), ctx)
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(final, encoding="utf-8")
    print("  -", saida.relative_to(RAIZ))
    return meta["path"]


def ler_pagina(arq):
    txt = arq.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->", txt, re.S)
    meta = json.loads(m.group(1))
    return txt[m.end():], meta


def main():
    print("Gerando site BGE Energia...")
    caminhos = []

    for arq in sorted((SRC / "pages").glob("*.html")):
        conteudo, meta = ler_pagina(arq)
        lds = []
        if meta.get("ld_negocio"):
            lds.append(ld_negocio())
        if meta.get("ld_faq"):
            lds.append(ld_faq(extrair_faq(conteudo)))
        meta["jsonld"] = ld_script(*lds) if lds else ""
        # /cases tem subpáginas (/cases/<slug>), por isso vira cases/index.html
        destino = {"index": RAIZ / "index.html", "cases": RAIZ / "cases" / "index.html"}.get(arq.stem, RAIZ / f"{arq.stem}.html")
        caminhos.append(pagina(conteudo, meta, destino))

    # páginas de case
    tpl_case = (SRC / "templates" / "case.html").read_text(encoding="utf-8")
    for c in [c for c in cases if c.get("pagina")]:
        ficha = [("Cidade", f'{c["cidade"]}/PR'), ("Segmento", c.get("segmento")), ("Potência", c.get("kwp") and f'{c["kwp"]} kWp'),
                 ("Módulos", c.get("modulos")), ("Inversores", c.get("inversores")),
                 ("Geração estimada", c.get("geracao_mensal") and f'{c["geracao_mensal"]} kWh/mês'),
                 ("Economia", c.get("economia")), ("Conclusão", c.get("data"))]
        ficha_html = "".join(f"<div><dt>{k}</dt><dd>{esc(str(v))}</dd></div>" for k, v in ficha if v)
        servicos = "".join(f"<li>{esc(s)}</li>" for s in c.get("servicos", []))
        midia = lite_youtube(c["video"], c["titulo"]) if c.get("video") else foto_ou_placeholder(c, "case-hero-foto")
        galeria = "".join(f'<img src="/img/cases/{esc(g)}" alt="{esc(c["titulo"])} — foto {i+1}" loading="lazy">' for i, g in enumerate(c.get("galeria", [])))
        depo = ""
        if c.get("depoimento"):
            depo = f'<blockquote class="depoimento"><p>“{esc(c["depoimento"])}”</p><cite>{esc(c.get("depoimento_autor",""))}</cite></blockquote>'
        relacionados = cases_grid(lambda o, c=c: o["slug"] != c["slug"] and o["tipo"] == c["tipo"])
        ctx = {
            "c_titulo": esc(c["titulo"]), "c_cidade": esc(c["cidade"]), "c_tipo": c["tipo"], "c_tipo_nome": TIPOS[c["tipo"]],
            "c_resumo": esc(c["resumo"]), "c_texto": esc(c.get("texto", c["resumo"])), "c_ficha": ficha_html,
            "c_servicos": servicos, "c_midia": midia, "c_galeria": f'<div class="galeria">{galeria}</div>' if galeria else "",
            "c_depoimento": depo, "c_relacionados": relacionados,
        }
        meta = {
            "title": f'{c["titulo"]} — energia solar em {c["cidade"]} | Case BGE Energia',
            "description": c["resumo"][:155],
            "path": f'/cases/{c["slug"]}',
            "wa_msg": f'Olá! Vi o case {c["titulo"]} no site da BGE e quero um projeto parecido.',
        }
        caminhos.append(pagina(render(tpl_case, {**ctx, **site}), meta, RAIZ / "cases" / f'{c["slug"]}.html'))

    # páginas locais (SEO)
    tpl_cid = (SRC / "templates" / "cidade.html").read_text(encoding="utf-8")
    for cid in cidades:
        locais = [c for c in cases if c["cidade"] == cid["nome"]]
        grid = cases_grid(lambda o, n=cid["nome"]: o["cidade"] == n) if locais else ""
        bloco_cases = (f'<section class="secao"><div class="wrap"><p class="sobretitulo">Projetos em {esc(cid["nome"])}</p>'
                       f'<h2>Cases da BGE em {esc(cid["nome"])}</h2>{grid}</div></section>') if locais else ""
        end = (f'<p><strong>Endereço:</strong> {esc(cid["endereco"])}</p>' if cid.get("endereco")
               else "<p>Atendimento com visita técnica agendada. Fale com a gente pelo WhatsApp para marcar.</p>")
        ctx = {"cid_nome": esc(cid["nome"]), "cid_slug": cid["slug"], "cid_intro": esc(cid["intro"]),
               "cid_regiao": esc(cid["regiao"]), "cid_vizinhas": ", ".join(esc(v) for v in cid["vizinhas"]),
               "cid_cases": bloco_cases, "cid_endereco": end}
        conteudo = render(tpl_cid, {**ctx, **site})
        area = [cid["nome"] + ", PR"] + [v + ", PR" for v in cid["vizinhas"]]
        meta = {
            "title": f'Energia solar em {cid["nome"]} – PR | BGE Energia',
            "description": f'Energia solar em {cid["nome"]}/PR: projeto, homologação, instalação e manutenção de sistemas fotovoltaicos residenciais, comerciais e rurais. Simule sua economia.',
            "path": f'/energia-solar-{cid["slug"]}',
            "wa_msg": f'Olá! Sou de {cid["nome"]} e quero um orçamento de energia solar.',
            "jsonld": ld_script(ld_negocio(area=area), ld_faq(extrair_faq(conteudo))),
        }
        caminhos.append(pagina(conteudo, meta, RAIZ / f'energia-solar-{cid["slug"]}.html'))

    # sitemap
    hoje = time.strftime("%Y-%m-%d")
    dom = site["dominio"]
    urls = "".join(f"\n  <url><loc>{dom}{p}</loc><lastmod>{hoje}</lastmod></url>" for p in caminhos if p != "/privacidade")
    (RAIZ / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "\n</urlset>\n", encoding="utf-8")
    (RAIZ / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site['dominio']}/sitemap.xml\n", encoding="utf-8")
    print(f"Pronto: {len(caminhos)} páginas + sitemap.xml")


if __name__ == "__main__":
    main()
