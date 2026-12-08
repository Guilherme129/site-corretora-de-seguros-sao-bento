# -*- coding: utf-8 -*-
"""
Gerador estático do site São Bento Corretora de Seguros (proposta não oficial).

Uso (na pasta do projeto):
    python _build/build.py

O script regera todos os arquivos .html, o sitemap.xml e o robots.txt a partir
dos componentes compartilhados (cabeçalho, rodapé, formulário) e do conteúdo
em _build/content_produtos.py. Não depende de bibliotecas externas.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content_produtos import PRODUTOS, PRODUTOS_POR_SLUG

# =============================================================== CONFIGURAÇÕES
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_URL = "https://saobentocorretoradeseguros.com.br"   # URL definitiva (canonical, sitemap, Open Graph)
PAGES_BASE = "/site-corretora-de-seguros-sao-bento/"     # caminho da demonstração no GitHub Pages (usado só no 404.html). No domínio final, use "/".
INDEXAR = False   # PROPOSTA: mantenha False. Só mude para True após autorização formal para publicação definitiva.
DATA_REVISAO = "2026-12-08"
DATA_REVISAO_BR = "08/12/2026"

EMPRESA = {
    "nome": "São Bento Corretora de Seguros",
    "razao": "São Bento Corretora de Seguros e Soluções Financeiras Ltda.",
    "cnpj": "47.842.529/0001-16",
    "cidade": "Sorocaba - SP",
    "telefone": "(15) 98153-9441",
    "tel_link": "+5515981539441",
    "whatsapp": "5515981539441",
    "email": "adm@saobentocorretoradeseguros.com.br",
    "linkedin": "https://br.linkedin.com/company/s%C3%A3o-bento-corretora-de-seguros",
    "instagram": "https://www.instagram.com/saobentocorretoradeseguros/",   # divulgado no site atual — confirmar antes do sameAs
    "facebook": "https://facebook.com/saobentocorretoradeseguros/",          # divulgado no site atual — confirmar antes do sameAs
    "cotador": "https://saobentocorretora.aggilizador.com.br/",
    "slogan": "Protegendo o seu hoje. Garantindo o seu amanhã.",
}

PARCEIRAS = ["Zurich", "AIG", "Aliro", "Allianz", "Amil", "Argo", "Azul Seguros", "Berkley",
             "Bradesco Seguros", "Chubb", "Essor", "Excelsior", "HDI", "Icatu", "Itaú Seguros",
             "Mapfre", "MSGI", "NotreDame Intermédica", "Porto Seguro", "Pottencial", "Sompo",
             "Suhai", "SulAmérica", "Yelum"]

# Pautas do blog (artigos ainda não publicados — dependem de redação e revisão técnica humana)
PAUTAS = [
    ("O que faz uma corretora de seguros?", "Institucional"),
    ("Como escolher um seguro empresarial?", "Empresas"),
    ("O que é Seguro Garantia?", "Garantias"),
    ("Como funciona o Seguro Garantia para licitações?", "Garantias"),
    ("O que é Seguro Cyber?", "Riscos digitais"),
    ("Quais riscos digitais podem afetar uma empresa?", "Riscos digitais"),
    ("O que é Seguro de Responsabilidade Civil Profissional?", "Responsabilidade civil"),
    ("Qual a diferença entre D&O e E&O?", "Responsabilidade civil"),
    ("Seguro de responsabilidade civil para médicos", "Responsabilidade civil"),
    ("Seguro de responsabilidade civil para engenheiros", "Responsabilidade civil"),
    ("Qual a importância do seguro para máquinas industriais?", "Empresas"),
    ("Como funciona o Seguro de Riscos de Engenharia?", "Obras e engenharia"),
    ("Seguro de vida individual ou empresarial?", "Pessoas"),
    ("Como escolher um plano de saúde empresarial?", "Saúde"),
    ("O que é franquia de seguro?", "Conceitos"),
    ("Como funciona o acionamento de um seguro?", "Conceitos"),
    ("Qual a diferença entre seguro e assistência?", "Conceitos"),
    ("Quais fatores influenciam o preço do seguro auto?", "Veículos"),
    ("Como funciona um consórcio imobiliário?", "Consórcios"),
    ("Como proteger o patrimônio de uma empresa?", "Empresas"),
]

SITEMAP = []   # preenchido durante a geração

def esc(s):
    return html.escape(s, quote=True)

# =============================================================== ÍCONES (SVG inline, sem dependências)
ICONS = {
    "shield": '<path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6l7-3z"/><path d="M9 12l2 2 4-4"/>',
    "building": '<path d="M4 21V5l8-2v18M12 8h8v13M8 8h.01M8 12h.01M8 16h.01M16 12h.01M16 16h.01M2 21h20"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
    "doc": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="1"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "heart": '<path d="M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.5-7 10-7 10z"/>',
    "map": '<path d="M12 21s-6-6.2-6-11a6 6 0 0 1 12 0c0 4.8-6 11-6 11z"/><circle cx="12" cy="10" r="2"/>',
    "search": '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
    "chat": '<path d="M4 5h16v11H8l-4 4z"/>',
    "check": '<path d="M5 12l4 4 10-10"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="M3 7l9 6 9-6"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M17 6l3 3"/>',
}

def icon(name, cls="icon"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[name]}</svg>')

WA_SVG = ('<svg viewBox="0 0 32 32" aria-hidden="true" focusable="false" fill="currentColor"><path d="M16 3C8.8 3 3 8.7 3 15.8c0 2.3.6 4.5 1.8 6.5L3 29l6.9-1.8c1.9 1 4 1.6 6.1 1.6 7.2 0 13-5.7 13-12.8S23.2 3 16 3zm0 23.5c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.1 1.1 1.1-4-.3-.4c-1.1-1.7-1.7-3.6-1.7-5.6C5.2 10 10 5.3 16 5.3S26.8 10 26.8 15.8 22 26.5 16 26.5zm5.9-8c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.8 8.8 0 0 1-4.4-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4s-1.2 1.1-1.2 2.8 1.2 3.2 1.4 3.5 2.4 3.6 5.8 5c2.2.9 3 .9 4.1.8.7-.1 1.9-.8 2.2-1.5s.3-1.3.2-1.5c-.1-.1-.3-.2-.6-.3z"/></svg>')

# =============================================================== UTILIDADES DE CAMINHO
def prefix_for(path):
    """path: caminho da página, ex. '' (home), 'seguros/cyber/'. Retorna prefixo relativo até a raiz."""
    depth = path.count("/")
    return "../" * depth if depth else ""

class Page:
    def __init__(self, path):
        self.path = path
        self.p = prefix_for(path)

    def u(self, target):
        """Link relativo para outra página (target: '' para home, 'seguros/' etc.)."""
        if target == "":
            return self.p or "./"
        return self.p + target

# =============================================================== DADOS ESTRUTURADOS
ORG_ID = SITE_URL + "/#organizacao"

def org_schema():
    return {
        "@type": "InsuranceAgency",
        "@id": ORG_ID,
        "name": EMPRESA["nome"],
        "legalName": EMPRESA["razao"],
        "taxID": EMPRESA["cnpj"],
        "url": SITE_URL + "/",
        "logo": SITE_URL + "/assets/images/logo-sao-bento.png",
        "image": SITE_URL + "/assets/images/og-image.png",
        "slogan": EMPRESA["slogan"],
        "description": "Corretora de seguros em Sorocaba (SP) com atendimento em todo o Brasil: consultoria em gestão de riscos, proteção patrimonial, seguros, planos de saúde, consórcios e soluções financeiras.",
        "telephone": "+55-15-98153-9441",
        "email": EMPRESA["email"],
        "address": {"@type": "PostalAddress", "addressLocality": "Sorocaba", "addressRegion": "SP", "addressCountry": "BR"},
        "areaServed": {"@type": "Country", "name": "Brasil"},
        "sameAs": [EMPRESA["linkedin"]],
        "contactPoint": {
            "@type": "ContactPoint",
            "telephone": "+55-15-98153-9441",
            "email": EMPRESA["email"],
            "contactType": "customer service",
            "areaServed": "BR",
            "availableLanguage": "pt-BR",
        },
    }

def breadcrumb_schema(crumbs):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": SITE_URL + "/" + path}
            for i, (name, path) in enumerate(crumbs)
        ],
    }

def webpage_schema(path, title, desc):
    return {
        "@type": "WebPage",
        "@id": SITE_URL + "/" + path + "#pagina",
        "url": SITE_URL + "/" + path,
        "name": title,
        "description": desc,
        "inLanguage": "pt-BR",
        "isPartOf": {"@id": SITE_URL + "/#site"},
        "publisher": {"@id": ORG_ID},
        "lastReviewed": DATA_REVISAO,
    }

# =============================================================== COMPONENTES
def head(pg, title, desc, schemas, og_type="website"):
    canonical = SITE_URL + "/" + pg.path
    robots = "index, follow" if INDEXAR else "noindex, nofollow"
    graph = json.dumps({"@context": "https://schema.org", "@graph": schemas}, ensure_ascii=False, indent=1)
    csp = ("default-src 'self'; script-src 'self' https://www.googletagmanager.com; "
           "img-src 'self' data: https://www.google-analytics.com https://www.googletagmanager.com; "
           "connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com; "
           "style-src 'self'; font-src 'self'; frame-src https://www.googletagmanager.com; "
           "object-src 'none'; base-uri 'self'; form-action 'self'; upgrade-insecure-requests")
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<!-- PROPOSTA NÃO OFICIAL: noindex em todas as páginas. Remover somente após autorização para publicação definitiva. -->
<meta name="robots" content="{robots}">
<meta name="googlebot" content="{robots}">
<link rel="canonical" href="{esc(canonical)}">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#123353">
<meta name="format-detection" content="telephone=no">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="São Bento Corretora de Seguros">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{SITE_URL}/assets/images/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="São Bento Corretora de Seguros — Protegendo o seu hoje. Garantindo o seu amanhã.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE_URL}/assets/images/og-image.png">
<link rel="icon" href="{pg.u('assets/images/favicon.png')}" type="image/png">
<link rel="apple-touch-icon" href="{pg.u('assets/images/favicon.png')}">
<link rel="stylesheet" href="{pg.u('assets/css/style.css')}">
<script src="{pg.u('assets/js/config.js')}" defer></script>
<script src="{pg.u('assets/js/main.js')}" defer></script>
<script type="application/ld+json">
{graph}
</script>
</head>
"""

NAV = [
    ("Seguros pessoais", "seguros/#pessoas", "seguros/"),
    ("Seguros empresariais", "seguros/#empresas", None),
    ("Planos de saúde", "planos-de-saude/", "planos-de-saude/"),
    ("Consórcios", "consorcios/", "consorcios/"),
    ("Sobre nós", "sobre/", "sobre/"),
    ("Blog", "blog/", "blog/"),
    ("Contato", "contato/", "contato/"),
]

def header(pg):
    items = []
    for label, target, section in NAV:
        cur = ' aria-current="page"' if section and pg.path == section else ""
        items.append(f'<li><a href="{pg.u(target)}"{cur}>{label}</a></li>')
    items.append(f'<li><a class="btn btn-primary" href="{pg.u("cotacao/")}" data-cta="menu_solicitar_cotacao">Solicitar cotação</a></li>')
    return f"""<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
<div class="proposal-bar" role="note">Proposta de modernização <strong>não oficial</strong> — versão demonstrativa, sem vínculo de publicação com o site oficial da empresa.</div>
<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="{pg.u('')}" aria-label="São Bento Corretora de Seguros — página inicial">
      <img src="{pg.u('assets/images/logo-sao-bento.png')}" alt="São Bento Corretora de Seguros" width="107" height="56">
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="main-nav">
      <span class="nav-toggle-bars" aria-hidden="true"></span> Menu
    </button>
    <nav class="main-nav" id="main-nav" aria-label="Menu principal">
      <ul>
        {''.join(items)}
      </ul>
    </nav>
  </div>
</header>
"""

def footer(pg, form_js=False):
    pf = [p for p in PRODUTOS if p["grupo"] in ("pf", "ambos")][:6]
    pj = ["responsabilidade-civil", "responsabilidade-civil-profissional", "rc-diretores-administradores", "garantia", "cyber", "empresarial"]
    pj_links = "".join(f'<li><a href="{pg.u("seguros/" + s + "/")}">{esc(PRODUTOS_POR_SLUG[s].get("nome_curto", PRODUTOS_POR_SLUG[s]["nome"]))}</a></li>' for s in pj)
    pf_links = "".join(f'<li><a href="{pg.u("seguros/" + p["slug"] + "/")}">{esc(p.get("nome_curto", p["nome"]))}</a></li>' for p in pf)
    scripts = f'<script src="{pg.u("assets/js/form.js")}" defer></script>' if form_js else ""
    return f"""
<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-brand">
        <img src="{pg.u('assets/images/logo-sao-bento.png')}" alt="São Bento Corretora de Seguros" width="122" height="64" loading="lazy">
        <p class="footer-slogan">{EMPRESA['slogan']}</p>
        <p>{EMPRESA['razao']}<br>CNPJ {EMPRESA['cnpj']}<br>{EMPRESA['cidade']} · Atendimento em todo o território nacional</p>
        <p class="small">A São Bento atua como <strong>corretora de seguros</strong>, intermediando a contratação junto às seguradoras e operadoras. A empresa não é seguradora. Coberturas, limites, carências, franquias e exclusões dependem da seguradora e das condições contratadas.</p>
      </div>
      <div>
        <h2>Empresas</h2>
        <ul>{pj_links}<li><a href="{pg.u('seguros/#empresas')}">Todos os seguros empresariais</a></li></ul>
      </div>
      <div>
        <h2>Para você</h2>
        <ul>{pf_links}<li><a href="{pg.u('planos-de-saude/')}">Planos de saúde</a></li><li><a href="{pg.u('consorcios/')}">Consórcios</a></li><li><a href="{pg.u('financiamentos/')}">Financiamentos</a></li></ul>
      </div>
      <div>
        <h2>Contato</h2>
        <ul>
          <li><a href="tel:{EMPRESA['tel_link']}">{EMPRESA['telefone']}</a></li>
          <li><a href="https://wa.me/{EMPRESA['whatsapp']}" data-wa rel="noopener" target="_blank">WhatsApp</a></li>
          <li><a href="mailto:{EMPRESA['email']}">{EMPRESA['email']}</a></li>
          <li><a href="{EMPRESA['linkedin']}" rel="noopener" target="_blank">LinkedIn</a></li>
          <li><a href="{EMPRESA['instagram']}" rel="noopener" target="_blank">Instagram</a></li>
          <li><a href="{EMPRESA['facebook']}" rel="noopener" target="_blank">Facebook</a></li>
          <li><a href="{EMPRESA['cotador']}" rel="noopener" target="_blank">Cotador online</a></li>
        </ul>
        <h2 class="mt">Institucional</h2>
        <ul>
          <li><a href="{pg.u('sobre/')}">Sobre nós</a></li>
          <li><a href="{pg.u('blog/')}">Blog</a></li>
          <li><a href="{pg.u('cotacao/')}">Solicitar cotação</a></li>
          <li><a href="{pg.u('contato/')}">Contato</a></li>
        </ul>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© <span data-year>2026</span> {EMPRESA['nome']}. Todos os direitos reservados.</span>
      <span><a href="{pg.u('politica-de-privacidade/')}">Política de privacidade</a> · <a href="{pg.u('politica-de-cookies/')}">Política de cookies</a> · <a href="{pg.u('termos-de-uso/')}">Termos de uso</a> · <button type="button" class="link-button" data-open-cookies>Preferências de cookies</button></span>
    </div>
  </div>
</footer>

<a class="wa-float" href="https://wa.me/{EMPRESA['whatsapp']}" data-wa target="_blank" rel="noopener" aria-label="Falar pelo WhatsApp">{WA_SVG}<span class="wa-label">Falar pelo WhatsApp</span></a>

<div class="cookie-banner" id="cookie-banner" role="dialog" aria-labelledby="cookie-title" aria-live="polite" hidden>
  <h2 id="cookie-title">Privacidade e cookies</h2>
  <p>Usamos armazenamento local essencial para o funcionamento do site. Com a sua permissão, também poderemos usar cookies de análise para entender como o site é utilizado, sem enviar seu nome, telefone ou e-mail. Saiba mais na <a href="{pg.u('politica-de-cookies/')}">Política de cookies</a>.</p>
  <div class="btn-row">
    <button type="button" class="btn btn-primary" data-cookie="accept">Aceitar todos</button>
    <button type="button" class="btn btn-outline" data-cookie="reject">Rejeitar não essenciais</button>
    <button type="button" class="btn btn-outline" data-cookie="prefs">Preferências</button>
  </div>
  <div class="cookie-prefs" id="cookie-prefs" hidden>
    <div class="check"><input type="checkbox" checked disabled id="cookie-essential"><label for="cookie-essential">Essenciais (sempre ativos): guardam sua escolha de privacidade.</label></div>
    <div class="check"><input type="checkbox" id="cookie-analytics"><label for="cookie-analytics">Análise (opcional): estatísticas de uso por meio do Google Analytics ou Google Tag Manager, quando configurados.</label></div>
    <div class="btn-row"><button type="button" class="btn btn-primary" data-cookie="save">Salvar preferências</button></div>
  </div>
</div>
{scripts}
</body>
</html>
"""

def page_hero(pg, crumbs, h1, lead, buttons=""):
    bc = ""
    if crumbs:
        lis = []
        for i, (name, path) in enumerate(crumbs):
            if i == len(crumbs) - 1:
                lis.append(f'<li aria-current="page">{esc(name)}</li>')
            else:
                lis.append(f'<li><a href="{pg.u(path)}">{esc(name)}</a></li>')
        bc = f'<nav class="breadcrumbs" aria-label="Trilha de navegação"><ol>{"".join(lis)}</ol></nav>'
    btns = f'<div class="btn-row">{buttons}</div>' if buttons else ""
    return f"""<section class="page-hero">
  <div class="container">
    {bc}
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    {btns}
  </div>
</section>"""

def photo(cls=""):
    return f'<div class="photo {cls}" role="img" aria-label="Espaço reservado para fotografia">foto aqui</div>'

def cta_band(pg, title="Vamos analisar a sua necessidade?", text="Conte o que você precisa proteger. A São Bento avalia os riscos, compara alternativas e orienta a contratação.", wa_msg=None, cta_label="Solicitar cotação"):
    wa = f' data-wa="{esc(wa_msg)}"' if wa_msg else " data-wa"
    return f"""<section class="cta-band">
  <div class="container cta-inner">
    <div><h2>{title}</h2><p class="lead">{text}</p></div>
    <div class="btn-row">
      <a class="btn btn-light" href="{pg.u('cotacao/')}" data-cta="faixa_cotacao">{esc(cta_label)}</a>
      <a class="btn btn-ghost-light" href="https://wa.me/{EMPRESA['whatsapp']}"{wa} target="_blank" rel="noopener">Falar pelo WhatsApp</a>
    </div>
  </div>
</section>"""

def faq_html(items):
    out = []
    for q, a in items:
        out.append(f'<details><summary>{esc(q)}</summary><div class="faq-a"><p>{esc(a)}</p></div></details>')
    return '<div class="faq">' + "".join(out) + "</div>"

UFS = ["AC","AL","AP","AM","BA","CE","DF","ES","GO","MA","MT","MS","MG","PA","PB","PR","PE","PI","RJ","RN","RS","RO","RR","SC","SP","SE","TO"]

def quote_form(fid, titulo="Solicite sua cotação", preselect=None):
    pf = [p for p in PRODUTOS if p["grupo"] in ("pf", "ambos")]
    pj = [p for p in PRODUTOS if p["grupo"] in ("pj",)]
    def opts(lst):
        return "".join(f'<option value="{esc(p["nome"])}" data-slug="{p["slug"]}"{" selected" if p["slug"] == preselect else ""}>{esc(p["nome"])}</option>' for p in lst)
    outros = [("Plano de saúde", "planos-de-saude"), ("Plano de saúde empresarial", "planos-de-saude-empresarial"),
              ("Consórcio", "consorcios"), ("Financiamento", "financiamentos"), ("Ainda não sei / quero orientação", "orientacao")]
    outros_html = "".join(f'<option value="{esc(n)}" data-slug="{s}"{" selected" if s == preselect else ""}>{esc(n)}</option>' for n, s in outros)
    ufs = "".join(f'<option value="{u}">{u}</option>' for u in UFS)
    return f"""<div class="form-card">
  <h2 class="h3-like">{titulo}</h2>
  <p class="muted small">Campos com * são obrigatórios. Não pedimos CPF, documentos, dados bancários ou informações médicas neste primeiro contato.</p>
  <form id="{fid}" data-quote-form novalidate>
    <div class="form-grid form-grid--2">
      <div class="field span-2"><label for="{fid}-nome">Nome *</label><input id="{fid}-nome" name="nome" type="text" autocomplete="name" required maxlength="120" aria-describedby="{fid}-nome-erro"><span class="field-error" id="{fid}-nome-erro" aria-live="polite"></span></div>
      <div class="field"><label for="{fid}-telefone">Telefone ou WhatsApp *</label><input id="{fid}-telefone" name="telefone" type="tel" inputmode="tel" autocomplete="tel-national" required placeholder="(00) 00000-0000" aria-describedby="{fid}-telefone-erro"><span class="field-error" id="{fid}-telefone-erro" aria-live="polite"></span></div>
      <div class="field"><label for="{fid}-email">E-mail *</label><input id="{fid}-email" name="email" type="email" autocomplete="email" required maxlength="120" aria-describedby="{fid}-email-erro"><span class="field-error" id="{fid}-email-erro" aria-live="polite"></span></div>
      <div class="field"><label for="{fid}-cidade">Cidade *</label><input id="{fid}-cidade" name="cidade" type="text" autocomplete="address-level2" required maxlength="80" aria-describedby="{fid}-cidade-erro"><span class="field-error" id="{fid}-cidade-erro" aria-live="polite"></span></div>
      <div class="field"><label for="{fid}-uf">Estado *</label><select id="{fid}-uf" name="uf" autocomplete="address-level1" required aria-describedby="{fid}-uf-erro"><option value="">Selecione</option>{ufs}</select><span class="field-error" id="{fid}-uf-erro" aria-live="polite"></span></div>
      <fieldset class="field span-2"><legend>Você é *</legend>
        <div class="radio-row">
          <label><input type="radio" name="tipo" value="Pessoa física" required> Pessoa física</label>
          <label><input type="radio" name="tipo" value="Pessoa jurídica"> Pessoa jurídica (empresa)</label>
        </div>
        <span class="field-error" id="{fid}-tipo-erro" aria-live="polite"></span>
      </fieldset>
      <div class="field pj-only" hidden><label for="{fid}-empresa">Nome da empresa *</label><input id="{fid}-empresa" name="empresa" type="text" autocomplete="organization" maxlength="120" data-pj-required aria-describedby="{fid}-empresa-erro"><span class="field-error" id="{fid}-empresa-erro" aria-live="polite"></span></div>
      <div class="field pj-only" hidden><label for="{fid}-segmento">Segmento de atuação <span class="opt">(opcional)</span></label><input id="{fid}-segmento" name="segmento" type="text" maxlength="100" placeholder="Ex.: indústria, clínica, construção"></div>
      <div class="field span-2"><label for="{fid}-produto">Produto ou tipo de seguro de interesse *</label>
        <select id="{fid}-produto" name="produto" required aria-describedby="{fid}-produto-erro">
          <option value="">Selecione</option>
          <optgroup label="Para você e sua família">{opts(pf)}</optgroup>
          <optgroup label="Para empresas">{opts(pj)}</optgroup>
          <optgroup label="Saúde, consórcios e outros">{outros_html}</optgroup>
        </select><span class="field-error" id="{fid}-produto-erro" aria-live="polite"></span></div>
      <div class="field span-2"><label for="{fid}-mensagem">Mensagem <span class="opt">(opcional)</span></label><textarea id="{fid}-mensagem" name="mensagem" maxlength="600" placeholder="Conte brevemente o que deseja proteger."></textarea></div>
      <div class="hp-field" aria-hidden="true"><label for="{fid}-website">Não preencha este campo</label><input id="{fid}-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
      <div class="span-2">
        <div class="check"><input type="checkbox" id="{fid}-lgpd" name="lgpd" required><label for="{fid}-lgpd">Concordo que meus dados sejam usados pela São Bento Corretora para responder a esta solicitação, conforme a <a href="#politica" data-privacy-link>Política de privacidade</a>. *</label></div>
        <span class="field-error" id="{fid}-lgpd-erro" aria-live="polite"></span>
      </div>
    </div>
    <div class="btn-row"><button type="submit" class="btn btn-primary" data-cta="form_enviar_whatsapp">Enviar pelo WhatsApp</button></div>
    <div class="form-status" role="status" aria-live="polite"></div>
    <p class="form-privacy">Como funciona: este formulário não envia dados a nenhum servidor. Ao tocar em “Enviar pelo WhatsApp”, uma mensagem com as informações preenchidas é aberta no WhatsApp oficial da São Bento ({EMPRESA['telefone']}), e o envio só acontece quando você confirma no aplicativo.</p>
  </form>
</div>"""

def fix_privacy_link(htmls, pg):
    return htmls.replace('href="#politica" data-privacy-link', f'href="{pg.u("politica-de-privacidade/")}"')

def write(pg, content):
    out_dir = os.path.join(ROOT, pg.path.replace("/", os.sep))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    SITEMAP.append(pg.path)

def body_open(wa_msg=None, product=None):
    attrs = ""
    if wa_msg:
        attrs += f' data-wa-msg="{esc(wa_msg)}"'
    if product:
        attrs += f' data-product="{esc(product)}"'
    return f"<body{attrs}>\n"

def link_produto(pg, slug):
    p = PRODUTOS_POR_SLUG[slug]
    return f'<a href="{pg.u("seguros/" + slug + "/")}">{esc(p.get("nome_curto", p["nome"]))}</a>'

def pauta_link(pg, n):
    t, _ = PAUTAS[n - 1]
    return f'<a href="{pg.u("blog/")}#pauta-{n}">{esc(t)}</a> <span class="muted small">(artigo em produção)</span>'

# =============================================================== HOME
def build_home():
    pg = Page("")
    title = "Corretora de Seguros em Sorocaba | São Bento Corretora de Seguros"
    desc = "Corretora de seguros em Sorocaba com atendimento em todo o Brasil. Seguros empresariais, responsabilidade civil, garantia, cyber, vida, planos de saúde e consórcios."
    schemas = [
        org_schema(),
        {"@type": "WebSite", "@id": SITE_URL + "/#site", "url": SITE_URL + "/", "name": EMPRESA["nome"], "inLanguage": "pt-BR", "publisher": {"@id": ORG_ID}},
        webpage_schema("", title, desc),
    ]
    especialidades = [
        ("responsabilidade-civil", "shield", "Responsabilidade Civil", "Geral, profissional (E&amp;O) e para diretores e administradores (D&amp;O)."),
        ("garantia", "doc", "Seguro Garantia", "Garantias para licitações, contratos públicos e privados e processos judiciais."),
        ("cyber", "lock", "Seguro Cyber", "Resposta a incidentes digitais, vazamento de dados e interrupção de sistemas."),
        ("empresarial", "building", "Seguro Empresarial", "Proteção para prédio, conteúdo, estoques e operação da empresa."),
        ("vida", "user", "Seguro de Vida", "Proteção financeira para a família, individual ou em grupo para empresas."),
        (None, "heart", "Planos de Saúde", "Planos individuais, familiares e empresariais, com orientação na escolha."),
    ]
    cards = []
    for slug, ic, nome, txt in especialidades:
        href = pg.u("seguros/" + slug + "/") if slug else pg.u("planos-de-saude/")
        cards.append(f'<article class="card">{icon(ic)}<h3>{nome}</h3><p>{txt}</p><a class="card-link" href="{href}">Conhecer {nome}</a></article>')
    perfis = [
        ("familia", "Quero proteger minha família", "Proteção para a sua família", ["vida", "auto", "moto", "viagem", "fianca-locaticia"], [("Planos de saúde", "planos-de-saude/")]),
        ("empresa", "Quero proteger minha empresa", "Proteção para a sua empresa", ["empresarial", "responsabilidade-civil", "cyber", "garantia", "vida-em-grupo"], [("Plano de saúde empresarial", "planos-de-saude/empresarial/")]),
        ("profissao", "Quero proteger minha atividade profissional", "Proteção para a sua atividade profissional", ["responsabilidade-civil-profissional", "rc-diretores-administradores", "equipamentos-portateis", "cyber"], []),
        ("patrimonio", "Quero proteger meu patrimônio", "Proteção para o seu patrimônio", ["empresarial", "grandes-riscos", "maquinas-e-equipamentos", "obras", "riscos-de-engenharia", "equipamentos-portateis"], []),
        ("saude", "Quero contratar um plano de saúde", "Planos de saúde", [], [("Planos de saúde individuais e familiares", "planos-de-saude/"), ("Plano de saúde empresarial", "planos-de-saude/empresarial/")]),
        ("consorcio", "Quero adquirir um bem por consórcio", "Consórcios e financiamentos", [], [("Consórcios de imóveis e veículos", "consorcios/"), ("Soluções em financiamentos", "financiamentos/")]),
    ]
    tabs, panels = [], []
    for i, (pid, label, h, slugs, extra) in enumerate(perfis):
        tabs.append(f'<button type="button" role="tab" id="tab-{pid}" aria-controls="painel-{pid}" aria-selected="{"true" if i == 0 else "false"}">{label}</button>')
        links = [f'<li>{link_produto(pg, s)}</li>' for s in slugs] + [f'<li><a href="{pg.u(t)}">{esc(n)}</a></li>' for n, t in extra]
        panels.append(f'<div class="profile-panel" role="tabpanel" id="painel-{pid}" aria-labelledby="tab-{pid}" tabindex="0"><h3>{h}</h3><p class="muted">Soluções que costumam fazer sentido neste perfil. A indicação final depende da análise da sua necessidade.</p><ul>{"".join(links)}</ul></div>')
    partners = "".join(f"<li>{esc(n)}</li>" for n in PARCEIRAS)
    posts = []
    for n in (1, 8, 5):
        t, cat = PAUTAS[n - 1]
        posts.append(f'<article class="card card--photo post-card">{photo("photo--wide")}<div class="card-body"><span class="tag">{esc(cat)}</span><h3>{esc(t)}</h3><p class="meta">Artigo em produção · aguardando revisão técnica</p><a class="card-link" href="{pg.u("blog/")}#pauta-{n}">Ver pauta no blog</a></div></article>')
    faq = [
        ("Qual a diferença entre corretora e seguradora?", "A seguradora é a empresa que assume o risco e paga as indenizações previstas na apólice. A corretora, como a São Bento, intermedeia a contratação: analisa a necessidade do cliente, compara alternativas entre seguradoras e orienta durante a contratação."),
        ("A São Bento atende fora de Sorocaba?", "Sim. A corretora está localizada em Sorocaba (SP) e atende em todo o território nacional."),
        ("Quais seguros a São Bento oferece?", "Seguros para pessoas e empresas, com especialização em responsabilidade civil (geral, E&O e D&O), seguro garantia, seguro cyber e grandes riscos, além de seguro empresarial, vida, auto, viagem, planos de saúde, consórcios e soluções em financiamentos."),
        ("Quanto custa um seguro?", "O preço depende do tipo de seguro, das coberturas e limites escolhidos e do perfil do risco. Por isso, a São Bento não divulga valores sem uma análise. Solicite uma cotação para receber propostas compatíveis com a sua necessidade."),
        ("As coberturas são iguais em todas as seguradoras?", "Não. Coberturas, limites, carências, franquias e exclusões variam conforme a seguradora e o produto contratado. A corretora ajuda a comparar essas diferenças antes da contratação."),
    ]
    body = f"""{head(pg, title, desc, schemas)}{body_open("Olá! Gostaria de falar com um especialista da São Bento Corretora de Seguros.")}{header(pg)}
<main id="conteudo">
<section class="hero">
  <div class="container hero-grid">
    <div class="hero-text">
      <span class="eyebrow">Consultoria em gestão de riscos</span>
      <h1>Corretora de seguros em Sorocaba com atendimento em todo o Brasil</h1>
      <p class="lead">Proteção para sua família, seu patrimônio e sua empresa, com orientação especializada e soluções adequadas às suas necessidades.</p>
      <div class="btn-row">
        <a class="btn btn-primary" href="{pg.u('cotacao/')}" data-cta="hero_solicitar_cotacao">Solicitar minha cotação</a>
        <a class="btn btn-ghost-light" href="{pg.u('seguros/')}" data-cta="hero_conhecer_solucoes">Conhecer nossas soluções</a>
      </div>
      <p class="hero-note">Prefere simular online? Use o <a href="{EMPRESA['cotador']}" target="_blank" rel="noopener">cotador da São Bento</a>.</p>
    </div>
    <div>{photo("photo--portrait")}</div>
  </div>
</section>

<section class="section section--soft" aria-labelledby="credibilidade-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Por que a São Bento</span><h2 id="credibilidade-titulo">Seguro é contrato, responsabilidade e cenário de risco</h2><p class="lead">Por isso, cada indicação começa pela análise do que você precisa proteger.</p></div>
    <ul class="trust-list">
      <li>{icon("map")}<div><strong>Atendimento nacional</strong><span>Base em Sorocaba (SP) e atendimento em todo o território nacional.</span></div></li>
      <li>{icon("search")}<div><strong>Análise individualizada de riscos</strong><span>Entendimento da atividade, do patrimônio e das responsabilidades antes da proposta.</span></div></li>
      <li>{icon("chat")}<div><strong>Orientação especializada</strong><span>Explicação clara de coberturas, limites, franquias e exclusões.</span></div></li>
      <li>{icon("building")}<div><strong>Soluções para pessoas e empresas</strong><span>Do seguro de vida da família aos seguros de grandes riscos.</span></div></li>
      <li>{icon("check")}<div><strong>Acompanhamento na contratação</strong><span>Apoio no preenchimento, na comparação de propostas e na emissão.</span></div></li>
    </ul>
  </div>
</section>

<section class="section" aria-labelledby="especialidades-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Especialidades</span><h2 id="especialidades-titulo">Soluções em destaque</h2><p class="lead">A São Bento tem especialização em responsabilidade civil, garantias, riscos cibernéticos e grandes riscos, sem deixar de lado a proteção de pessoas e famílias.</p></div>
    <div class="grid grid--3">{"".join(cards)}</div>
    <p class="mt-2"><a class="btn btn-outline" href="{pg.u('seguros/')}">Ver todos os seguros</a></p>
  </div>
</section>

<section class="section section--soft" aria-labelledby="perfil-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Soluções por perfil</span><h2 id="perfil-titulo">O que você quer proteger?</h2></div>
    <div class="profile-tabs" role="tablist" aria-label="Escolha seu perfil" data-profile-tabs>{"".join(tabs)}</div>
    {"".join(panels)}
  </div>
</section>

<section class="section" aria-labelledby="sobre-titulo">
  <div class="container split">
    <div>
      <span class="eyebrow">Quem somos</span>
      <h2 id="sobre-titulo">Consultoria em gestão de riscos e soluções financeiras integradas</h2>
      <p>Na São Bento Corretora de Seguros, seguro é muito mais do que um valor anual. São contratos, responsabilidades e cenários de risco que exigem análise criteriosa e conhecimento técnico.</p>
      <p>A corretora reúne experiência no mercado financeiro e em gestão empresarial para diagnosticar riscos, avaliar necessidades específicas e estruturar proteções sob medida, em seguros, planos de saúde, consórcios e financiamentos.</p>
      <a class="btn btn-outline" href="{pg.u('sobre/')}">Conhecer a São Bento</a>
    </div>
    <div class="photo-stack">{photo("photo--wide")}{photo("photo--square")}{photo("photo--square")}</div>
  </div>
</section>

<section class="section section--soft" aria-labelledby="equipe-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Equipe</span><h2 id="equipe-titulo">Quem conduz o seu atendimento</h2></div>
    <div class="team-grid">
      <article class="person">{photo("photo--portrait")}<div class="person-body"><h3>Juliana Paula</h3><ul><li>Formada em Administração, com MBA em Economia e Negócios pela UFSCar e especialização (lato sensu) em Economia.</li><li>Mais de 10 anos de experiência em um grande banco, sendo 8 deles em cargos de gerência.</li><li>Especializações em investimentos e em seguros de grandes riscos.</li></ul></div></article>
      <article class="person">{photo("photo--portrait")}<div class="person-body"><h3>Jorge Muratorio</h3><ul><li>Bacharel em Direito.</li><li>Atuou por 10 anos na produção de grandes eventos corporativos.</li><li>Há mais de uma década lidera uma holding multissetorial, com foco em operações corporativas complexas e estruturadas.</li></ul></div></article>
    </div>
    <p class="mt-2"><a href="{pg.u('sobre/')}#equipe">Ver a apresentação completa da equipe</a></p>
  </div>
</section>

<section class="section" aria-labelledby="parceiras-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Seguradoras parceiras</span><h2 id="parceiras-titulo">Alternativas em diversas seguradoras e operadoras</h2><p class="lead">Trabalhar com várias instituições permite comparar propostas de acordo com o seu perfil.</p></div>
    <ul class="partners">{partners}</ul>
  </div>
</section>

<section class="section section--navy" aria-labelledby="como-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Como funciona</span><h2 id="como-titulo">Contratação com orientação do início ao fim</h2></div>
    <ol class="steps">
      <li><strong>Entendimento das necessidades</strong><span>Conversa para entender você, sua família ou sua empresa.</span></li>
      <li><strong>Análise de riscos e alternativas</strong><span>Levantamento dos riscos e das coberturas possíveis.</span></li>
      <li><strong>Apresentação das propostas</strong><span>Comparação clara entre seguradoras, coberturas e condições.</span></li>
      <li><strong>Orientação para contratação</strong><span>Apoio no preenchimento e na emissão da apólice.</span></li>
      <li><strong>Acompanhamento</strong><span>Suporte conforme os serviços efetivamente contratados.</span></li>
    </ol>
  </div>
</section>

<section class="section" aria-labelledby="conteudo-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Conteúdo especializado</span><h2 id="conteudo-titulo">Para entender antes de contratar</h2><p class="lead">Artigos em produção, que serão publicados após revisão técnica.</p></div>
    <div class="grid grid--3">{"".join(posts)}</div>
  </div>
</section>

<section class="section section--soft" aria-labelledby="faq-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Perguntas frequentes</span><h2 id="faq-titulo">Dúvidas comuns</h2></div>
    {faq_html(faq)}
  </div>
</section>

<section class="section" aria-labelledby="cotacao-titulo" id="cotacao">
  <div class="container split">
    <div>
      <span class="eyebrow">Solicitação de cotação</span>
      <h2 id="cotacao-titulo">Fale com um especialista</h2>
      <p>Preencha o formulário e envie suas informações pelo WhatsApp oficial da São Bento. Se preferir, fale diretamente pelos canais abaixo.</p>
      <ul class="contact-list">
        <li>{icon("phone")}<div><strong>Telefone e WhatsApp</strong><a href="tel:{EMPRESA['tel_link']}">{EMPRESA['telefone']}</a></div></li>
        <li>{icon("mail")}<div><strong>E-mail</strong><a href="mailto:{EMPRESA['email']}">{EMPRESA['email']}</a></div></li>
        <li>{icon("key")}<div><strong>Cotador online</strong><a href="{EMPRESA['cotador']}" target="_blank" rel="noopener">Simular no cotador da São Bento</a></div></li>
      </ul>
    </div>
    {quote_form("form-home")}
  </div>
</section>
</main>
{footer(pg, form_js=True)}"""
    write(pg, fix_privacy_link(body, pg))

# =============================================================== PRODUTO
def build_produto(p):
    pg = Page("seguros/" + p["slug"] + "/")
    nome = p["nome"]
    crumbs = [("Início", ""), ("Seguros", "seguros/"), (p.get("nome_curto", nome), pg.path)]
    schemas = [
        org_schema(),
        webpage_schema(pg.path, p["title"], p["desc"]),
        breadcrumb_schema(crumbs),
        {"@type": "Service", "name": nome, "serviceType": nome, "description": p["resumo"], "url": SITE_URL + "/" + pg.path,
         "provider": {"@id": ORG_ID}, "areaServed": {"@type": "Country", "name": "Brasil"}, "category": p["categoria"]},
    ]
    li = lambda lst: "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in lst) + "</ul>"
    extras = ""
    toc = [("o-que-e", "O que é"), ("para-quem", "Para quem é indicado"), ("situacoes", "Exemplos de situações"), ("coberturas", "Possíveis coberturas")]
    for h, txt, anchor in p.get("extras", []):
        extras += f'<h2 id="{anchor}">{esc(h)}</h2><p>{esc(txt)}</p>'
        toc.append((anchor, h))
    toc += [("limitacoes", "Limitações e exclusões"), ("preco", "O que influencia o preço"), ("contratacao", "Como contratar"), ("perguntas", "Perguntas frequentes")]
    toc_html = '<nav class="toc" aria-label="Nesta página"><h2>Nesta página</h2><ol>' + "".join(f'<li><a href="#{a}">{esc(t)}</a></li>' for a, t in toc) + "</ol></nav>"
    cotador = ""
    if p.get("cotador"):
        cotador = f'<p>Você também pode fazer uma simulação no <a href="{EMPRESA["cotador"]}" target="_blank" rel="noopener">cotador online da São Bento</a>.</p>'
    saude = f'<p>Também é possível oferecer <a href="{pg.u("planos-de-saude/empresarial/")}">plano de saúde empresarial</a> como benefício complementar.</p>' if p.get("saude_link") else ""
    artigos = "<ul>" + "".join(f"<li>{pauta_link(pg, n)}</li>" for n in p["blog"]) + "</ul>"
    rel = "".join(f"<li>{link_produto(pg, s)}</li>" for s in p["relacionados"])
    faq = [(q, a) for q, a in p["faq"]]
    cotacao_href = pg.u("cotacao/") + "?produto=" + p["slug"]
    body = f"""{head(pg, p['title'], p['desc'], schemas)}{body_open(p['wa'], nome)}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, esc(p['h1']), esc(p['resumo']), f'<a class="btn btn-primary" href="{cotacao_href}" data-cta="hero_produto_cotacao">{esc(p["cta"])}</a><a class="btn btn-ghost-light" href="https://wa.me/{EMPRESA["whatsapp"]}" data-wa target="_blank" rel="noopener">Falar com um especialista</a>')}
<div class="section">
  <div class="container content-layout">
    <article class="prose">
      {photo("photo--wide")}
      {toc_html}
      <h2 id="o-que-e">O que é o {esc(nome)}</h2>
      {''.join(f'<p>{esc(x)}</p>' for x in p['intro'])}
      <h2 id="para-quem">Para quem é indicado</h2>
      {li(p['publico'])}
      <h2 id="situacoes">Exemplos de situações em que pode ser útil</h2>
      {li(p['situacoes'])}
      <p class="muted small">Exemplos ilustrativos. A cobertura de cada caso depende das condições da apólice contratada e da análise da seguradora.</p>
      <h2 id="coberturas">Possíveis coberturas</h2>
      {li(p['coberturas'])}
      <div class="notice"><p><strong>Importante:</strong> coberturas, limites, carências, franquias e exclusões dependem da seguradora e das condições contratadas. Consulte sempre as condições gerais e particulares da apólice.</p></div>
      {extras}
      <h2 id="limitacoes">Limitações e exclusões relevantes</h2>
      {li(p['limitacoes'])}
      <h2 id="preco">O que influencia o preço</h2>
      {li(p['preco'])}
      <h2 id="contratacao">Como funciona a contratação</h2>
      <p>{esc(p['contratacao'])}</p>
      {cotador}{saude}
      <p><a class="btn btn-primary" href="{cotacao_href}" data-cta="corpo_produto_cotacao">{esc(p['cta'])}</a></p>
      <h2 id="perguntas">Perguntas frequentes</h2>
      {faq_html(faq)}
      <h2 id="artigos">Artigos relacionados</h2>
      {artigos}
      <p class="review-meta">Conteúdo elaborado em {DATA_REVISAO_BR}. Revisão técnica: pendente de aprovação pela São Bento Corretora de Seguros. Texto informativo, que não substitui a leitura das condições da apólice.</p>
    </article>
    <aside>
      <div class="aside-sticky">
        <div class="aside-box">
          <h2>Cotação de {esc(p.get('nome_curto', nome))}</h2>
          <p class="muted small">Receba orientação para comparar alternativas entre seguradoras.</p>
          <a class="btn btn-primary" href="{cotacao_href}" data-cta="aside_produto_cotacao">Solicitar cotação</a>
          <a class="btn btn-whatsapp" href="https://wa.me/{EMPRESA['whatsapp']}" data-wa target="_blank" rel="noopener">Falar pelo WhatsApp</a>
        </div>
        <div class="aside-box">
          <h2>Soluções relacionadas</h2>
          <ul>{rel}<li><a href="{pg.u('seguros/')}">Todos os seguros</a></li></ul>
        </div>
      </div>
    </aside>
  </div>
</div>
{cta_band(pg, wa_msg=p['wa'], cta_label=p['cta'])}
</main>
{footer(pg)}"""
    write(pg, body)

# =============================================================== HUB SEGUROS
def build_seguros():
    pg = Page("seguros/")
    title = "Seguros para pessoas e empresas | São Bento Corretora de Seguros"
    desc = "Conheça os seguros intermediados pela São Bento Corretora: responsabilidade civil, garantia, cyber, empresarial, vida, auto e mais, em todo o Brasil."
    crumbs = [("Início", ""), ("Seguros", "seguros/")]
    schemas = [org_schema(), webpage_schema(pg.path, title, desc), breadcrumb_schema(crumbs)]
    def card(p):
        return (f'<article class="card"><span class="tag">{esc(p["categoria"])}</span><h3>{esc(p.get("nome_curto", p["nome"]))}</h3>'
                f'<p>{esc(p["resumo"])}</p><a class="card-link" href="{pg.u("seguros/" + p["slug"] + "/")}">Saiba mais<span class="visually-hidden"> sobre {esc(p["nome"])}</span></a></article>')
    pf = [p for p in PRODUTOS if p["grupo"] in ("pf", "ambos")]
    pj = [p for p in PRODUTOS if p["grupo"] in ("pj", "ambos")]
    especial = ["responsabilidade-civil-profissional", "responsabilidade-civil", "rc-diretores-administradores", "garantia", "cyber", "grandes-riscos"]
    esp_cards = "".join(card(PRODUTOS_POR_SLUG[s]) for s in especial)
    pj_rest = "".join(card(p) for p in pj if p["slug"] not in especial)
    body = f"""{head(pg, title, desc, schemas)}{body_open()}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, "Seguros para pessoas e empresas", "Soluções organizadas por público e por tipo de risco. Escolha o que deseja proteger e conheça cada modalidade antes de solicitar sua cotação.", f'<a class="btn btn-primary" href="{pg.u("cotacao/")}" data-cta="hub_cotacao">Solicitar cotação</a><a class="btn btn-ghost-light" href="#empresas">Ver seguros empresariais</a>')}
<section class="section" id="pessoas" aria-labelledby="pf-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Pessoas físicas</span><h2 id="pf-titulo">Para você e sua família</h2><p class="lead">Proteção para a vida, a renda, os veículos, as viagens e os bens que acompanham você.</p></div>
    <div class="grid grid--3">{''.join(card(p) for p in pf)}<article class="card"><span class="tag">Saúde</span><h3>Planos de saúde</h3><p>Planos individuais e familiares, com orientação sobre rede, carências e modalidades.</p><a class="card-link" href="{pg.u('planos-de-saude/')}">Saiba mais<span class="visually-hidden"> sobre planos de saúde</span></a></article></div>
  </div>
</section>
<section class="section section--soft" id="empresas" aria-labelledby="pj-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Empresas</span><h2 id="pj-titulo">Seguros empresariais</h2><p class="lead">Da pequena empresa à indústria: patrimônio, responsabilidades, contratos, riscos digitais e benefícios para colaboradores.</p></div>
    <h3 class="mt-1">Especialidades da corretora</h3>
    <div class="grid grid--3">{esp_cards}</div>
    <h3 class="mt-2">Outras soluções para empresas</h3>
    <div class="grid grid--3">{pj_rest}<article class="card"><span class="tag">Benefícios</span><h3>Plano de saúde empresarial</h3><p>Plano de saúde para colaboradores e sócios, para pequenas, médias e grandes empresas.</p><a class="card-link" href="{pg.u('planos-de-saude/empresarial/')}">Saiba mais<span class="visually-hidden"> sobre plano de saúde empresarial</span></a></article></div>
  </div>
</section>
<section class="section" aria-labelledby="aviso-titulo">
  <div class="container prose">
    <h2 id="aviso-titulo">Como ler as informações destas páginas</h2>
    <p>As descrições têm caráter informativo e mostram, de forma geral, como cada modalidade costuma funcionar no mercado. Coberturas, limites, carências, franquias e exclusões dependem da seguradora e das condições contratadas. A São Bento atua como corretora de seguros e não é seguradora.</p>
  </div>
</section>
{cta_band(pg)}
</main>
{footer(pg)}"""
    write(pg, body)

# =============================================================== SOBRE
def build_sobre():
    pg = Page("sobre/")
    title = "Sobre a São Bento Corretora de Seguros | Sorocaba - SP"
    desc = "Conheça a São Bento Corretora de Seguros: consultoria em gestão de riscos, proteção patrimonial e soluções financeiras, com sede em Sorocaba e atendimento nacional."
    crumbs = [("Início", ""), ("Sobre nós", "sobre/")]
    pessoas = [
        {"@type": "Person", "name": "Juliana Paula", "worksFor": {"@id": ORG_ID},
         "alumniOf": {"@type": "CollegeOrUniversity", "name": "Universidade Federal de São Carlos (UFSCar)"}},
        {"@type": "Person", "name": "Jorge Muratorio", "worksFor": {"@id": ORG_ID}},
    ]
    schemas = [org_schema(), {**webpage_schema(pg.path, title, desc), "@type": "AboutPage"}, breadcrumb_schema(crumbs)] + pessoas
    body = f"""{head(pg, title, desc, schemas)}{body_open()}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, "Sobre a São Bento Corretora de Seguros", "Consultoria especializada em gestão de riscos, proteção patrimonial e soluções financeiras integradas.")}
<section class="section">
  <div class="container split">
    <div>
      <span class="eyebrow">Nossa abordagem</span>
      <h2>Seguro é muito mais do que um valor anual</h2>
      <p>Na São Bento Corretora de Seguros, acreditamos que seguros são contratos, responsabilidades e cenários de risco que exigem análise criteriosa e conhecimento técnico.</p>
      <p>Somente um profissional preparado é capaz de oferecer a assessoria necessária para proteger o que você construiu com tanto esforço. É com esse olhar que a corretora atende pessoas, famílias e empresas de diferentes portes.</p>
      <p>A união das trajetórias dos responsáveis permite:</p>
      <ul>
        <li>diagnosticar riscos com precisão;</li>
        <li>avaliar necessidades específicas;</li>
        <li>estruturar seguros personalizados;</li>
        <li>buscar uma proteção sólida e estratégica;</li>
        <li>oferecer soluções em seguros, planos de saúde, consórcios e financiamentos.</li>
      </ul>
    </div>
    <div class="photo-stack">{photo("photo--wide")}{photo("photo--square")}{photo("photo--square")}</div>
  </div>
</section>
<section class="section section--soft" id="equipe" aria-labelledby="equipe-titulo">
  <div class="container">
    <div class="section-head"><span class="eyebrow">Equipe</span><h2 id="equipe-titulo">Responsáveis</h2><p class="lead">Informações conforme a apresentação institucional da empresa.</p></div>
    <div class="team-grid">
      <article class="person">{photo("photo--portrait")}<div class="person-body"><h3>Juliana Paula</h3>
        <ul>
          <li>Formação em Administração.</li>
          <li>MBA em Economia e Negócios pela UFSCar.</li>
          <li>Especialização (lato sensu) em Economia.</li>
          <li>Mais de 10 anos de experiência em um grande banco, sendo 8 deles em cargos de gerência.</li>
          <li>Especializações em investimentos e em seguros de grandes riscos.</li>
        </ul></div></article>
      <article class="person">{photo("photo--portrait")}<div class="person-body"><h3>Jorge Muratorio</h3>
        <ul>
          <li>Bacharel em Direito.</li>
          <li>Atuou por 10 anos na produção de grandes eventos corporativos.</li>
          <li>Há mais de uma década lidera uma holding multissetorial, com foco em operações corporativas complexas e estruturadas.</li>
        </ul></div></article>
    </div>
  </div>
</section>
<section class="section">
  <div class="container prose">
    <h2>Identificação da empresa</h2>
    <ul>
      <li><strong>Nome comercial:</strong> {EMPRESA['nome']}</li>
      <li><strong>Razão social:</strong> {EMPRESA['razao']}</li>
      <li><strong>CNPJ:</strong> {EMPRESA['cnpj']}</li>
      <li><strong>Localização:</strong> {EMPRESA['cidade']}</li>
      <li><strong>Abrangência:</strong> atendimento em todo o território nacional</li>
      <li><strong>Contato:</strong> <a href="tel:{EMPRESA['tel_link']}">{EMPRESA['telefone']}</a> · <a href="mailto:{EMPRESA['email']}">{EMPRESA['email']}</a></li>
    </ul>
    <h2>Corretora, não seguradora</h2>
    <p>A São Bento atua como corretora de seguros: analisa necessidades, apresenta alternativas de diferentes seguradoras e operadoras e orienta a contratação. A responsabilidade pelo pagamento de indenizações e pela prestação dos serviços cobertos é da seguradora ou operadora contratada, de acordo com a apólice ou o contrato.</p>
    <p>Para verificar a regularidade de corretores e seguradoras, consulte os canais oficiais da <a href="https://www.gov.br/susep/" target="_blank" rel="noopener">Superintendência de Seguros Privados (SUSEP)</a>. Para planos de saúde, consulte a <a href="https://www.gov.br/ans/" target="_blank" rel="noopener">Agência Nacional de Saúde Suplementar (ANS)</a>.</p>
  </div>
</section>
{cta_band(pg)}
</main>
{footer(pg)}"""
    write(pg, body)

# =============================================================== PLANOS DE SAÚDE
def build_saude():
    pg = Page("planos-de-saude/")
    title = "Planos de Saúde e Seguro Saúde | São Bento Corretora de Seguros"
    desc = "Planos de saúde e seguro saúde individuais, familiares e empresariais, com orientação na escolha de rede, carências e coparticipação. Solicite sua cotação."
    crumbs = [("Início", ""), ("Planos de saúde", "planos-de-saude/")]
    schemas = [org_schema(), webpage_schema(pg.path, title, desc), breadcrumb_schema(crumbs),
               {"@type": "Service", "name": "Planos de saúde e seguro saúde", "provider": {"@id": ORG_ID}, "areaServed": {"@type": "Country", "name": "Brasil"}, "url": SITE_URL + "/" + pg.path}]
    faq = [
        ("Plano de saúde e seguro saúde são a mesma coisa?", "Os dois são produtos de saúde suplementar regulados pela ANS. O seguro saúde é oferecido por seguradoras especializadas em saúde e costuma prever reembolso de despesas com profissionais de livre escolha, além da rede referenciada. Os planos podem ter rede própria ou credenciada. As regras dependem de cada produto."),
        ("Existe carência no plano de saúde?", "Os contratos podem prever carências, dentro dos prazos máximos estabelecidos pela legislação e pela regulamentação da ANS. Em alguns casos, como em determinados planos coletivos ou portabilidade, as regras podem ser diferentes."),
        ("O que é coparticipação?", "É uma modalidade em que o beneficiário paga uma parte do valor de alguns procedimentos utilizados, além da mensalidade. Costuma reduzir a mensalidade, mas exige atenção ao uso."),
        ("Posso trocar de plano sem cumprir novas carências?", "A portabilidade de carências é um direito regulamentado pela ANS, com requisitos específicos. A corretora pode ajudar a verificar se o seu caso se enquadra."),
    ]
    body = f"""{head(pg, title, desc, schemas)}{body_open("Olá! Gostaria de receber informações sobre planos de saúde.", "Planos de saúde")}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, "Planos de saúde e seguro saúde", "Orientação para escolher o plano mais adequado para você, sua família ou sua empresa, comparando rede, abrangência e condições.", f'<a class="btn btn-primary" href="{pg.u("cotacao/")}?produto=planos-de-saude" data-cta="saude_cotacao">Solicitar cotação de plano de saúde</a><a class="btn btn-ghost-light" href="{pg.u("planos-de-saude/empresarial/")}">Plano para empresas</a>')}
<div class="section">
  <div class="container content-layout">
    <article class="prose">
      {photo("photo--wide")}
      <h2>Como escolher um plano de saúde</h2>
      <p>Escolher um plano de saúde vai além de comparar mensalidades. É preciso avaliar a rede de hospitais, laboratórios e médicos, a abrangência geográfica, o tipo de acomodação, a existência de coparticipação e as regras de reembolso.</p>
      <p>A São Bento compara alternativas entre operadoras e seguradoras de saúde e explica as diferenças antes da contratação.</p>
      <h2>Modalidades de contratação</h2>
      <h3>Individual ou familiar</h3>
      <p>Contratado diretamente pela pessoa, para si e seus dependentes. A disponibilidade desse tipo de plano varia conforme a operadora e a região.</p>
      <h3>Coletivo por adesão</h3>
      <p>Contratado por meio de entidades de classe, sindicatos ou associações profissionais às quais o beneficiário esteja vinculado.</p>
      <h3>Coletivo empresarial</h3>
      <p>Contratado pela empresa para sócios, colaboradores e dependentes. Saiba mais na página de <a href="{pg.u('planos-de-saude/empresarial/')}">plano de saúde empresarial</a>.</p>
      <h2>Seguro saúde</h2>
      <p>O seguro saúde é oferecido por seguradoras especializadas em saúde e também é regulado pela ANS. Uma de suas características é a possibilidade de reembolso de despesas com profissionais e serviços de livre escolha, conforme os limites do produto.</p>
      <h2>O que influencia o preço</h2>
      <ul><li>Faixa etária dos beneficiários.</li><li>Rede credenciada e abrangência (municipal, estadual, nacional).</li><li>Tipo de acomodação (enfermaria ou apartamento).</li><li>Coparticipação e regras de reembolso.</li><li>Modalidade de contratação.</li></ul>
      <div class="notice"><p><strong>Importante:</strong> coberturas, carências, rede e reajustes seguem o contrato de cada operadora e a regulamentação da <a href="https://www.gov.br/ans/" target="_blank" rel="noopener">ANS</a>. Não solicitamos informações médicas no primeiro contato; a declaração de saúde, quando exigida, é feita na proposta da operadora.</p></div>
      <h2>Perguntas frequentes</h2>
      {faq_html(faq)}
      <h2>Artigos relacionados</h2>
      <ul><li>{pauta_link(pg, 14)}</li></ul>
      <p class="review-meta">Conteúdo elaborado em {DATA_REVISAO_BR}. Revisão técnica: pendente de aprovação pela São Bento Corretora de Seguros.</p>
    </article>
    <aside><div class="aside-sticky">
      <div class="aside-box"><h2>Cotação de plano de saúde</h2><p class="muted small">Compare operadoras com orientação especializada.</p><a class="btn btn-primary" href="{pg.u('cotacao/')}?produto=planos-de-saude">Solicitar cotação</a><a class="btn btn-whatsapp" href="https://wa.me/{EMPRESA['whatsapp']}" data-wa target="_blank" rel="noopener">Falar pelo WhatsApp</a></div>
      <div class="aside-box"><h2>Relacionados</h2><ul><li><a href="{pg.u('planos-de-saude/empresarial/')}">Plano de saúde empresarial</a></li><li>{link_produto(pg, 'vida')}</li><li>{link_produto(pg, 'vida-em-grupo')}</li></ul></div>
    </div></aside>
  </div>
</div>
{cta_band(pg, wa_msg="Olá! Gostaria de receber informações sobre planos de saúde.")}
</main>
{footer(pg)}"""
    write(pg, body)

def build_saude_empresarial():
    pg = Page("planos-de-saude/empresarial/")
    title = "Plano de Saúde Empresarial para PMEs e grandes empresas | São Bento"
    desc = "Plano de saúde empresarial para pequenas, médias e grandes empresas. Compare operadoras, rede e coparticipação com a São Bento Corretora. Solicite cotação."
    crumbs = [("Início", ""), ("Planos de saúde", "planos-de-saude/"), ("Empresarial", "planos-de-saude/empresarial/")]
    wa = "Olá! Gostaria de solicitar uma cotação de plano de saúde empresarial."
    schemas = [org_schema(), webpage_schema(pg.path, title, desc), breadcrumb_schema(crumbs),
               {"@type": "Service", "name": "Plano de saúde empresarial", "provider": {"@id": ORG_ID}, "areaServed": {"@type": "Country", "name": "Brasil"}, "url": SITE_URL + "/" + pg.path}]
    faq = [
        ("Empresa pequena pode contratar plano de saúde empresarial?", "Sim. Há produtos voltados a pequenas e médias empresas. O número mínimo de vidas e as regras de aceitação são definidos por cada operadora."),
        ("Os colaboradores precisam pagar parte do plano?", "Depende da política da empresa. O plano pode ser custeado integralmente pela empresa ou ter participação dos colaboradores, observando as regras aplicáveis."),
        ("Dependentes podem ser incluídos?", "Em geral, sim, conforme as regras de elegibilidade do contrato."),
    ]
    body = f"""{head(pg, title, desc, schemas)}{body_open(wa, "Plano de saúde empresarial")}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, "Plano de saúde empresarial", "Benefício valorizado por colaboradores, com alternativas para pequenas, médias e grandes empresas.", f'<a class="btn btn-primary" href="{pg.u("cotacao/")}?produto=planos-de-saude-empresarial" data-cta="saude_emp_cotacao">Solicitar cotação para minha empresa</a>')}
<div class="section">
  <div class="container content-layout">
    <article class="prose">
      {photo("photo--wide")}
      <h2>Por que oferecer plano de saúde aos colaboradores</h2>
      <p>O plano de saúde está entre os benefícios mais valorizados por profissionais e pode contribuir para a atração e a retenção de talentos. Para sócios e diretores, também é uma forma de acessar planos coletivos com condições próprias.</p>
      <h2>Para quem é indicado</h2>
      <ul><li>Pequenas e médias empresas (planos PME).</li><li>Grandes empresas e indústrias.</li><li>Empresas que desejam revisar o plano atual, a rede ou os custos.</li></ul>
      <h2>Pontos para avaliar</h2>
      <ul><li>Rede credenciada próxima aos colaboradores.</li><li>Abrangência regional ou nacional.</li><li>Acomodação e coparticipação.</li><li>Regras de inclusão de dependentes e de novos colaboradores.</li><li>Política de reajuste prevista no contrato.</li></ul>
      <h2>Como funciona a cotação</h2>
      <p>Para cotar, a empresa normalmente informa o CNPJ, o número de beneficiários e suas faixas etárias e a região de atendimento desejada. A São Bento compara as alternativas e acompanha a implantação.</p>
      <div class="notice"><p>Carências, coberturas e reajustes seguem o contrato de cada operadora e a regulamentação da <a href="https://www.gov.br/ans/" target="_blank" rel="noopener">ANS</a>.</p></div>
      <h2>Perguntas frequentes</h2>
      {faq_html(faq)}
      <h2>Artigos relacionados</h2>
      <ul><li>{pauta_link(pg, 14)}</li><li>{pauta_link(pg, 13)}</li></ul>
      <p class="review-meta">Conteúdo elaborado em {DATA_REVISAO_BR}. Revisão técnica: pendente de aprovação pela São Bento Corretora de Seguros.</p>
    </article>
    <aside><div class="aside-sticky">
      <div class="aside-box"><h2>Cotação empresarial</h2><a class="btn btn-primary" href="{pg.u('cotacao/')}?produto=planos-de-saude-empresarial">Solicitar cotação</a><a class="btn btn-whatsapp" href="https://wa.me/{EMPRESA['whatsapp']}" data-wa target="_blank" rel="noopener">Falar pelo WhatsApp</a></div>
      <div class="aside-box"><h2>Relacionados</h2><ul><li>{link_produto(pg, 'vida-em-grupo')}</li><li>{link_produto(pg, 'empresarial')}</li><li><a href="{pg.u('planos-de-saude/')}">Planos de saúde</a></li></ul></div>
    </div></aside>
  </div>
</div>
{cta_band(pg, wa_msg=wa)}
</main>
{footer(pg)}"""
    write(pg, body)

# =============================================================== CONSÓRCIOS
def build_consorcios():
    pg = Page("consorcios/")
    title = "Consórcio de Imóveis e Veículos | São Bento Corretora de Seguros"
    desc = "Consórcio de imóveis e de veículos com orientação da São Bento Corretora. Entenda carta de crédito, contemplação, lances e taxas antes de contratar."
    crumbs = [("Início", ""), ("Consórcios", "consorcios/")]
    wa = "Olá! Gostaria de receber informações sobre consórcio."
    schemas = [org_schema(), webpage_schema(pg.path, title, desc), breadcrumb_schema(crumbs),
               {"@type": "Service", "name": "Consórcios", "provider": {"@id": ORG_ID}, "areaServed": {"@type": "Country", "name": "Brasil"}, "url": SITE_URL + "/" + pg.path}]
    faq = [
        ("Consórcio tem juros?", "O consórcio não cobra juros como um financiamento, mas tem custos como taxa de administração e, conforme o grupo, fundo de reserva e seguro. Esses custos devem ser considerados na comparação."),
        ("Quando recebo a carta de crédito?", "Após a contemplação, por sorteio ou lance, e a aprovação das garantias exigidas pela administradora."),
        ("Quem administra o consórcio?", "Administradoras de consórcio autorizadas e fiscalizadas pelo Banco Central do Brasil. A São Bento orienta na escolha e na contratação."),
    ]
    body = f"""{head(pg, title, desc, schemas)}{body_open(wa, "Consórcios")}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, "Consórcio de imóveis e veículos", "Uma forma planejada de adquirir bens, sem juros de financiamento, com orientação para escolher o grupo e a carta de crédito adequados.", f'<a class="btn btn-primary" href="{pg.u("cotacao/")}?produto=consorcios" data-cta="consorcio_cotacao">Conhecer minhas opções</a>')}
<div class="section">
  <div class="container content-layout">
    <article class="prose">
      {photo("photo--wide")}
      <h2>Como funciona o consórcio</h2>
      <p>O consórcio reúne pessoas ou empresas em um grupo, administrado por uma administradora autorizada pelo Banco Central, para formar uma poupança comum destinada à aquisição de bens ou serviços. Mensalmente, participantes são contemplados por sorteio ou lance e recebem uma carta de crédito.</p>
      <h2 id="imoveis">Consórcio de imóveis</h2>
      <p>Pode ser usado para comprar imóvel residencial ou comercial, terreno, construir ou reformar, conforme as regras do grupo. É uma alternativa para quem pode planejar a aquisição e quer evitar os juros de um financiamento.</p>
      <h2 id="veiculos">Consórcio de veículos</h2>
      <p>Permite adquirir carros, motos, caminhões e outros veículos. Empresas também usam o consórcio para renovar frotas e equipamentos de forma planejada.</p>
      <h2>Custos a considerar</h2>
      <ul><li>Taxa de administração.</li><li>Fundo de reserva, quando previsto.</li><li>Seguro, quando exigido pelo grupo.</li><li>Reajuste da carta de crédito conforme o índice do contrato.</li></ul>
      <div class="notice"><p>As condições variam conforme a administradora e o grupo. Leia o contrato e o regulamento antes de aderir. Informações oficiais estão disponíveis no site do <a href="https://www.bcb.gov.br/" target="_blank" rel="noopener">Banco Central do Brasil</a>.</p></div>
      <h2>Perguntas frequentes</h2>
      {faq_html(faq)}
      <h2>Artigos relacionados</h2>
      <ul><li>{pauta_link(pg, 19)}</li></ul>
      <p class="review-meta">Conteúdo elaborado em {DATA_REVISAO_BR}. Revisão técnica: pendente de aprovação pela São Bento Corretora de Seguros.</p>
    </article>
    <aside><div class="aside-sticky">
      <div class="aside-box"><h2>Simule seu consórcio</h2><a class="btn btn-primary" href="{pg.u('cotacao/')}?produto=consorcios">Conhecer minhas opções</a><a class="btn btn-whatsapp" href="https://wa.me/{EMPRESA['whatsapp']}" data-wa target="_blank" rel="noopener">Falar pelo WhatsApp</a></div>
      <div class="aside-box"><h2>Relacionados</h2><ul><li><a href="{pg.u('financiamentos/')}">Soluções em financiamentos</a></li><li>{link_produto(pg, 'auto')}</li><li>{link_produto(pg, 'fianca-locaticia')}</li></ul></div>
    </div></aside>
  </div>
</div>
{cta_band(pg, wa_msg=wa, cta_label="Conhecer minhas opções")}
</main>
{footer(pg)}"""
    write(pg, body)

def build_financiamentos():
    pg = Page("financiamentos/")
    title = "Soluções em Financiamentos | São Bento Corretora de Seguros"
    desc = "Orientação em soluções de financiamento para pessoas e empresas, com comparação entre financiamento e consórcio. Fale com a São Bento Corretora."
    crumbs = [("Início", ""), ("Financiamentos", "financiamentos/")]
    wa = "Olá! Gostaria de receber informações sobre soluções em financiamentos."
    schemas = [org_schema(), webpage_schema(pg.path, title, desc), breadcrumb_schema(crumbs)]
    body = f"""{head(pg, title, desc, schemas)}{body_open(wa, "Financiamentos")}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, "Soluções em financiamentos", "Orientação para escolher o caminho mais adequado para adquirir um bem ou viabilizar um projeto, comparando alternativas com transparência.", f'<a class="btn btn-primary" href="{pg.u("cotacao/")}?produto=financiamentos" data-cta="financiamento_cotacao">Falar com um especialista</a>')}
<div class="section">
  <div class="container content-layout">
    <article class="prose">
      {photo("photo--wide")}
      <h2>Como a São Bento pode ajudar</h2>
      <p>A São Bento oferece soluções financeiras integradas aos seus serviços de seguros. A experiência da equipe no setor bancário ajuda a entender a necessidade do cliente e a comparar alternativas antes da decisão.</p>
      <p>As operações de crédito são realizadas por instituições financeiras autorizadas e estão sujeitas à análise e à aprovação de cada instituição.</p>
      <h2>Financiamento ou consórcio?</h2>
      <ul>
        <li><strong>Financiamento:</strong> permite usar o bem imediatamente após a aprovação do crédito, com pagamento de juros e encargos ao longo do contrato.</li>
        <li><strong><a href="{pg.u('consorcios/')}">Consórcio</a>:</strong> não tem juros de financiamento, mas o bem só é adquirido após a contemplação, por sorteio ou lance, e há taxa de administração.</li>
      </ul>
      <p>A escolha depende da urgência, da capacidade de pagamento e do planejamento de cada pessoa ou empresa.</p>
      <h2>Proteção do bem adquirido</h2>
      <p>Imóveis, veículos e máquinas adquiridos por financiamento podem exigir seguro. Conheça o {link_produto(pg, 'auto')}, o {link_produto(pg, 'maquinas-e-equipamentos')} e o {link_produto(pg, 'empresarial')}.</p>
      <div class="notice"><p>Taxas, prazos e condições dependem da instituição financeira e da análise de crédito. Nenhuma aprovação é garantida.</p></div>
      <p class="review-meta">Conteúdo elaborado em {DATA_REVISAO_BR}. Revisão técnica: pendente de aprovação pela São Bento Corretora de Seguros.</p>
    </article>
    <aside><div class="aside-sticky">
      <div class="aside-box"><h2>Fale com um especialista</h2><a class="btn btn-primary" href="{pg.u('cotacao/')}?produto=financiamentos">Solicitar contato</a><a class="btn btn-whatsapp" href="https://wa.me/{EMPRESA['whatsapp']}" data-wa target="_blank" rel="noopener">Falar pelo WhatsApp</a></div>
    </div></aside>
  </div>
</div>
{cta_band(pg, wa_msg=wa)}
</main>
{footer(pg)}"""
    write(pg, body)

# =============================================================== BLOG
def build_blog():
    pg = Page("blog/")
    title = "Blog São Bento Corretora | Seguros, riscos e proteção patrimonial"
    desc = "Conteúdos sobre seguros, gestão de riscos, planos de saúde e consórcios para pessoas e empresas, produzidos com revisão técnica pela São Bento Corretora."
    crumbs = [("Início", ""), ("Blog", "blog/")]
    schemas = [org_schema(), {**webpage_schema(pg.path, title, desc), "@type": "CollectionPage"}, breadcrumb_schema(crumbs)]
    cards = []
    for i, (t, cat) in enumerate(PAUTAS, start=1):
        cards.append(f'<article class="card card--photo post-card" id="pauta-{i}">{photo("photo--wide")}<div class="card-body"><span class="tag">{esc(cat)}</span><h3>{esc(t)}</h3><p class="meta">Pauta {i} · em produção · aguardando redação e revisão técnica</p></div></article>')
    body = f"""{head(pg, title, desc, schemas)}{body_open()}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, "Blog da São Bento Corretora", "Conteúdo especializado para entender seguros, riscos e proteção patrimonial antes de contratar.")}
<section class="section">
  <div class="container">
    <div class="notice"><p><strong>Em preparação.</strong> Os artigos abaixo são pautas planejadas. Cada texto será publicado somente após redação original, revisão técnica humana e indicação de autor ou revisor, com data real de publicação e fontes oficiais (como SUSEP, ANS e documentos das seguradoras).</p></div>
    <div class="grid grid--3">{''.join(cards)}</div>
  </div>
</section>
{cta_band(pg)}
</main>
{footer(pg)}"""
    write(pg, body)

# =============================================================== COTAÇÃO / CONTATO
def build_cotacao():
    pg = Page("cotacao/")
    title = "Solicitar Cotação de Seguro | São Bento Corretora de Seguros"
    desc = "Solicite sua cotação de seguro, plano de saúde ou consórcio com a São Bento Corretora. Atendimento em todo o Brasil por WhatsApp, telefone e e-mail."
    crumbs = [("Início", ""), ("Cotação", "cotacao/")]
    schemas = [org_schema(), webpage_schema(pg.path, title, desc), breadcrumb_schema(crumbs)]
    body = f"""{head(pg, title, desc, schemas)}{body_open("Olá! Gostaria de solicitar uma cotação.")}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, "Solicitar cotação", "Conte o que você precisa proteger. Um especialista analisa as informações e retorna com orientações e alternativas.")}
<section class="section">
  <div class="container split">
    {quote_form("form-cotacao", "Dados para a cotação")}
    <div>
      <h2>O que acontece depois</h2>
      <ol>
        <li>Você envia a mensagem preparada pelo WhatsApp oficial.</li>
        <li>A São Bento entra em contato para entender a necessidade e, se for o caso, pedir informações complementares.</li>
        <li>As alternativas disponíveis são apresentadas e comparadas com você.</li>
      </ol>
      <h2>Prefere simular online?</h2>
      <p>Para alguns produtos, você pode usar o cotador online já utilizado pela São Bento.</p>
      <p><a class="btn btn-outline" href="{EMPRESA['cotador']}" target="_blank" rel="noopener">Acessar o cotador online</a></p>
      <h2>Outros canais</h2>
      <ul class="contact-list">
        <li>{icon("phone")}<div><strong>Telefone e WhatsApp</strong><a href="tel:{EMPRESA['tel_link']}">{EMPRESA['telefone']}</a></div></li>
        <li>{icon("mail")}<div><strong>E-mail</strong><a href="mailto:{EMPRESA['email']}">{EMPRESA['email']}</a></div></li>
      </ul>
    </div>
  </div>
</section>
</main>
{footer(pg, form_js=True)}"""
    body = body.replace('<script src="../assets/js/form.js" defer></script>', '<script src="../assets/js/form.js" defer></script>')
    write(pg, fix_privacy_link(body, pg))

def build_contato():
    pg = Page("contato/")
    title = "Contato | São Bento Corretora de Seguros em Sorocaba - SP"
    desc = "Fale com a São Bento Corretora de Seguros pelo WhatsApp (15) 98153-9441 ou pelo e-mail adm@saobentocorretoradeseguros.com.br. Atendimento em todo o Brasil."
    crumbs = [("Início", ""), ("Contato", "contato/")]
    schemas = [org_schema(), {**webpage_schema(pg.path, title, desc), "@type": "ContactPage"}, breadcrumb_schema(crumbs)]
    body = f"""{head(pg, title, desc, schemas)}{body_open()}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, "Contato", "Atendimento a partir de Sorocaba (SP) para todo o território nacional.")}
<section class="section">
  <div class="container split">
    <div>
      <h2>Canais oficiais</h2>
      <ul class="contact-list">
        <li>{icon("phone")}<div><strong>Telefone</strong><a href="tel:{EMPRESA['tel_link']}">{EMPRESA['telefone']}</a></div></li>
        <li>{icon("chat")}<div><strong>WhatsApp</strong><a href="https://wa.me/{EMPRESA['whatsapp']}" data-wa target="_blank" rel="noopener">Falar pelo WhatsApp</a></div></li>
        <li>{icon("mail")}<div><strong>E-mail</strong><a href="mailto:{EMPRESA['email']}">{EMPRESA['email']}</a></div></li>
        <li>{icon("map")}<div><strong>Localização</strong>{EMPRESA['cidade']} · atendimento em todo o Brasil</div></li>
        <li>{icon("building")}<div><strong>LinkedIn</strong><a href="{EMPRESA['linkedin']}" target="_blank" rel="noopener">Página da empresa</a></div></li>
      </ul>
      <h2 class="mt-2">Privacidade e dados pessoais</h2>
      <p>Solicitações de titulares de dados pessoais (acesso, correção, exclusão e demais direitos previstos na LGPD) podem ser enviadas para <a href="mailto:{EMPRESA['email']}">{EMPRESA['email']}</a>. Veja a <a href="{pg.u('politica-de-privacidade/')}">Política de privacidade</a>.</p>
    </div>
    {quote_form("form-contato", "Envie sua mensagem")}
  </div>
</section>
</main>
{footer(pg, form_js=True)}"""
    write(pg, fix_privacy_link(body, pg))

# =============================================================== PÁGINAS LEGAIS (minutas)
MINUTA = '<div class="notice"><p><strong>Minuta para revisão.</strong> Este texto é um modelo inicial preparado para a proposta de modernização e ainda não foi revisado juridicamente nem aprovado pela empresa. Não deve ser considerado documento oficial.</p></div>'

def build_legal(path, title, desc, h1, sections):
    pg = Page(path)
    crumbs = [("Início", ""), (h1, path)]
    schemas = [org_schema(), webpage_schema(path, title, desc), breadcrumb_schema(crumbs)]
    content = "".join(f"<h2>{h}</h2>{t}" for h, t in sections)
    body = f"""{head(pg, title, desc, schemas)}{body_open()}{header(pg)}
<main id="conteudo">
{page_hero(pg, crumbs, h1, f"Versão de {DATA_REVISAO_BR}.")}
<section class="section"><div class="container prose">{MINUTA}{content}</div></section>
</main>
{footer(pg)}"""
    write(pg, body.replace("{PRIV}", pg.u("politica-de-privacidade/")).replace("{COOK}", pg.u("politica-de-cookies/")))

def build_legais():
    e = EMPRESA
    build_legal("politica-de-privacidade/", "Política de Privacidade | São Bento Corretora de Seguros",
        "Saiba como a São Bento Corretora de Seguros trata dados pessoais coletados pelo site, em conformidade com a LGPD.", "Política de privacidade", [
        ("1. Quem é o controlador", f"<p>{e['razao']}, inscrita no CNPJ {e['cnpj']}, com atuação a partir de Sorocaba (SP). Contato para assuntos de privacidade: <a href=\"mailto:{e['email']}\">{e['email']}</a>.</p>"),
        ("2. Quais dados podem ser tratados", "<ul><li>Dados informados voluntariamente no formulário de cotação ou contato: nome, telefone, e-mail, cidade, estado, perfil (pessoa física ou jurídica), produto de interesse, nome e segmento da empresa e mensagem.</li><li>Dados de navegação, somente se você autorizar cookies de análise.</li></ul><p>No primeiro contato, não solicitamos CPF, documentos, dados bancários nem informações médicas.</p>"),
        ("3. Como o formulário funciona", f"<p>O formulário do site não envia dados a servidores. Ele prepara uma mensagem que é aberta no WhatsApp oficial da empresa ({e['telefone']}) e só é enviada quando você confirma no aplicativo. O tratamento dos dados pelo WhatsApp também segue as políticas do próprio aplicativo.</p>"),
        ("4. Finalidades", "<ul><li>Responder solicitações de cotação, contato e informações.</li><li>Apresentar alternativas de seguros, planos de saúde, consórcios e financiamentos solicitadas por você.</li><li>Cumprir obrigações legais e regulatórias.</li><li>Com consentimento, gerar estatísticas agregadas de uso do site.</li></ul>"),
        ("5. Bases legais", "<p>Os dados são tratados com base nas hipóteses previstas na Lei Geral de Proteção de Dados (Lei nº 13.709/2018), como procedimentos preliminares relacionados a contrato a pedido do titular, consentimento, cumprimento de obrigação legal ou regulatória e legítimo interesse, conforme o caso.</p>"),
        ("6. Compartilhamento", "<p>Quando necessário para a cotação ou contratação solicitada, dados podem ser compartilhados com seguradoras, operadoras de saúde, administradoras de consórcio e instituições financeiras. Não vendemos dados pessoais.</p>"),
        ("7. Armazenamento e segurança", "<p>Os dados são mantidos pelo tempo necessário para as finalidades informadas e para o cumprimento de obrigações legais, com medidas de segurança compatíveis.</p>"),
        ("8. Direitos do titular", f"<p>Você pode solicitar confirmação de tratamento, acesso, correção, anonimização, portabilidade, eliminação, informação sobre compartilhamento e revogação do consentimento, pelo e-mail <a href=\"mailto:{e['email']}\">{e['email']}</a>.</p>"),
        ("9. Cookies", "<p>Consulte a <a href=\"{COOK}\">Política de cookies</a>. Você pode alterar suas preferências a qualquer momento pelo link “Preferências de cookies” no rodapé.</p>"),
        ("10. Atualizações", "<p>Esta política pode ser atualizada. A data da versão vigente é indicada no topo da página.</p>"),
    ])
    build_legal("politica-de-cookies/", "Política de Cookies | São Bento Corretora de Seguros",
        "Entenda quais cookies e tecnologias de armazenamento o site da São Bento Corretora pode utilizar e como gerenciar suas preferências.", "Política de cookies", [
        ("1. O que são cookies", "<p>Cookies e tecnologias semelhantes, como o armazenamento local do navegador, são pequenos registros que permitem ao site lembrar escolhas e, quando autorizado, medir o uso das páginas.</p>"),
        ("2. Essenciais", "<p>Usamos o armazenamento local do navegador para guardar a sua escolha de privacidade. Esse registro é necessário para respeitar sua decisão e não identifica você.</p>"),
        ("3. Análise (opcionais)", "<p>Se você autorizar, o site poderá carregar o Google Tag Manager ou o Google Analytics 4 para gerar estatísticas de uso, como páginas visitadas e cliques em botões. Nenhum nome, telefone ou e-mail informado no formulário é enviado a essas ferramentas. Sem o seu consentimento, essas ferramentas não são carregadas.</p>"),
        ("4. Como gerenciar", "<p>Você pode aceitar, rejeitar ou alterar as preferências a qualquer momento pelo link “Preferências de cookies” no rodapé, além de limpar os dados pelo seu navegador.</p>"),
        ("5. Mais informações", "<p>Veja também a <a href=\"{PRIV}\">Política de privacidade</a>.</p>"),
    ])
    build_legal("termos-de-uso/", "Termos de Uso | São Bento Corretora de Seguros",
        "Condições de uso do site da São Bento Corretora de Seguros, natureza informativa do conteúdo e papel da empresa como corretora.", "Termos de uso", [
        ("1. Sobre o site", f"<p>Este site apresenta os serviços da {e['razao']} (CNPJ {e['cnpj']}), corretora de seguros. A empresa intermedeia contratações e não é seguradora, operadora de saúde, administradora de consórcio ou instituição financeira.</p>"),
        ("2. Natureza das informações", "<p>Os conteúdos têm caráter informativo e geral. Coberturas, limites, carências, franquias, exclusões, preços e condições dependem da seguradora ou instituição e das condições efetivamente contratadas. Nenhuma informação do site constitui proposta, promessa de cobertura ou garantia de aprovação.</p>"),
        ("3. Cotações", "<p>Solicitações de cotação estão sujeitas à análise das seguradoras e instituições. Valores só são informados após essa análise.</p>"),
        ("4. Links externos", "<p>O site pode conter links para serviços de terceiros, como WhatsApp, LinkedIn e o cotador online. Esses serviços têm termos e políticas próprios.</p>"),
        ("5. Propriedade intelectual", "<p>Marca, logotipo e conteúdos pertencem aos respectivos titulares e não podem ser reproduzidos sem autorização.</p>"),
        ("6. Privacidade", "<p>O tratamento de dados pessoais segue a <a href=\"{PRIV}\">Política de privacidade</a>.</p>"),
    ])

# =============================================================== 404, SITEMAP, ROBOTS
def build_404():
    pg = Page("")  # links relativos à raiz, resolvidos pela tag <base>
    title = "Página não encontrada | São Bento Corretora de Seguros"
    desc = "A página procurada não foi encontrada. Acesse os seguros, planos de saúde e canais de contato da São Bento Corretora."
    h = head(pg, title, desc, [org_schema()]).replace("<head>\n", f'<head>\n<base href="{PAGES_BASE}">\n', 1)
    h = h.replace('<meta name="robots" content="noindex, nofollow">', '<meta name="robots" content="noindex">') if INDEXAR else h
    body = f"""{h}{body_open()}{header(pg)}
<main id="conteudo">
<section class="section error-page">
  <div class="container">
    <span class="eyebrow">Erro 404</span>
    <h1>Página não encontrada</h1>
    <p class="lead center">O endereço pode ter mudado ou não existe mais. Veja alguns caminhos úteis:</p>
    <div class="btn-row">
      <a class="btn btn-primary" href="./">Página inicial</a>
      <a class="btn btn-outline" href="seguros/">Seguros</a>
      <a class="btn btn-outline" href="cotacao/">Solicitar cotação</a>
      <a class="btn btn-outline" href="contato/">Contato</a>
    </div>
  </div>
</section>
</main>
{footer(pg)}"""
    with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(body)

def build_sitemap():
    prio = {"": "1.0", "seguros/": "0.9", "cotacao/": "0.8"}
    urls = []
    for path in SITEMAP:
        pr = prio.get(path, "0.6" if path.startswith(("politica", "termos")) else "0.8")
        urls.append(f"  <url>\n    <loc>{SITE_URL}/{path}</loc>\n    <lastmod>{DATA_REVISAO}</lastmod>\n    <priority>{pr}</priority>\n  </url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<!-- URLs definitivas (domínio oficial). Atualizado por _build/build.py -->\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(xml)
    if INDEXAR:
        robots = f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"
    else:
        robots = ("# PROPOSTA NÃO OFICIAL — fase de demonstração.\n"
                  "# A proteção contra indexação é feita pela meta tag robots \"noindex, nofollow\" em TODAS as páginas.\n"
                  "# O rastreamento fica liberado de propósito: se fosse bloqueado aqui, os buscadores não leriam o noindex.\n"
                  "# Na publicação definitiva, troque INDEXAR para True em _build/build.py e rode o gerador novamente.\n"
                  "User-agent: *\nAllow: /\n\n"
                  f"# Sitemap: {SITE_URL}/sitemap.xml   (habilitar somente na publicação definitiva)\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(robots)

# =============================================================== EXECUÇÃO
if __name__ == "__main__":
    build_home()
    build_seguros()
    for p in PRODUTOS:
        build_produto(p)
    build_saude()
    build_saude_empresarial()
    build_consorcios()
    build_financiamentos()
    build_sobre()
    build_blog()
    build_cotacao()
    build_contato()
    build_legais()
    build_404()
    build_sitemap()
    print(f"{len(SITEMAP)} páginas geradas + 404.html, sitemap.xml e robots.txt")
