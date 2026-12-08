# São Bento Corretora de Seguros — proposta de modernização do site

> **Proposta não oficial.** Versão demonstrativa, com `noindex, nofollow` em todas as páginas. Não substitui o site oficial (https://saobentocorretoradeseguros.com.br/) e não deve ser publicada no domínio da empresa sem autorização formal.

Site institucional multipágina, estático (HTML5, CSS3 e JavaScript puro), mobile-first, sem bibliotecas externas.

## Estrutura

```
index.html                     Página inicial
sobre/  seguros/  seguros/<produto>/  planos-de-saude/  planos-de-saude/empresarial/
consorcios/  financiamentos/  blog/  cotacao/  contato/
politica-de-privacidade/  politica-de-cookies/  termos-de-uso/
404.html  sitemap.xml  robots.txt  .htaccess
assets/css/style.css           Estilos e variáveis da identidade visual
assets/js/config.js            WhatsApp, cotador externo, IDs de Analytics/GTM
assets/js/main.js              Menu, cookies, WhatsApp por página, eventos
assets/js/form.js              Formulário de cotação (encaminha ao WhatsApp)
assets/images/                 Logotipo, favicon, imagem Open Graph
assets/fonts/                  Fontes locais (opcional, ver LEIA-ME.txt)
_build/build.py                Gerador das páginas (cabeçalho, rodapé, formulário, SEO)
_build/content_produtos.py     Conteúdo das 17 páginas de seguros
SEO.md                         Palavras-chave, titles, descriptions, links, redirecionamentos
CHECKLIST-PUBLICACAO.md        Pendências de confirmação e testes antes de publicar
```

## Como executar

As páginas usam URLs amigáveis (pastas com `index.html`), por isso abra com um servidor local:

```
cd "site corretora de seguros São Bento"
python -m http.server 8000
```

Acesse http://localhost:8000.

## Como editar os conteúdos

O HTML é gerado a partir de componentes reutilizáveis. **Edite os arquivos em `_build/` e rode o gerador**, em vez de alterar cada página à mão:

```
python _build/build.py
```

- **Informações comerciais** (telefone, e-mail, CNPJ, redes, cotador): dicionário `EMPRESA` em `_build/build.py` e `assets/js/config.js`.
- **Produtos**: `_build/content_produtos.py`. Cada produto tem title, description, H1, CTA, mensagem de WhatsApp, coberturas, limitações, fatores de preço, perguntas frequentes e links relacionados.
- **Páginas institucionais** (home, sobre, saúde, consórcios, financiamentos, blog, legais): funções `build_*` em `_build/build.py`.
- **Seguradoras parceiras**: lista `PARCEIRAS` em `_build/build.py`.
- **Cores e fontes**: variáveis no topo de `assets/css/style.css` (`--c-brand`, `--c-navy` etc.). Os azuis `#246CCC`, `#0FA4FF` e `#223CB2` foram identificados no CSS do site oficial.

## Como adicionar imagens

Os espaços de fotografia mostram apenas “foto aqui” (`<div class="photo ...">`). Para substituir:

1. Salve a imagem em `assets/images/` em WebP ou AVIF, com a largura de exibição (ex.: 1200 px).
2. Troque o `<div class="photo ...">foto aqui</div>` por:
   `<img src="assets/images/nome.webp" alt="Descrição real da foto" width="1200" height="675" loading="lazy">`
   (use o caminho relativo da página; não use `loading="lazy"` na foto principal do topo).
3. Para mudar em todas as páginas de uma vez, altere a função `photo()` em `_build/build.py`.

Use somente fotografias autorizadas pela empresa. Não use imagens de bancos ou geradas por IA. Logotipos de seguradoras só com autorização (hoje os nomes aparecem como texto).

## Como publicar novas páginas

1. Crie uma função `build_nova_pagina()` em `_build/build.py` (copie uma existente) ou um novo item em `PRODUTOS`.
2. Defina title, description, H1 únicos, breadcrumbs e links internos.
3. Rode `python _build/build.py`: a página entra no `sitemap.xml` automaticamente.
4. Inclua um link para ela em pelo menos uma página relacionada.

Artigos do blog: siga o modelo de pauta em `blog/` e publique somente após revisão técnica humana, com autor/revisor, data real e fontes oficiais. Use o tipo `BlogPosting` nos dados estruturados.

## Como configurar o Analytics

1. Em `assets/js/config.js`, preencha **apenas um** dos campos: `gtmId` (Google Tag Manager) ou `ga4Id` (Google Analytics 4).
2. As ferramentas só carregam depois que o visitante aceita cookies de análise.
3. Eventos já implementados (nenhum envia nome, telefone ou e-mail):
   `whatsapp_click`, `phone_click`, `email_click`, `quote_start`, `quote_whatsapp_opened`, `external_quoter_click`, `product_view`, `cta_click`, `page_context` (UTMs).
4. Parâmetros UTM (`utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`) são guardados na sessão e enviados no `page_context`.
5. Search Console e Bing Webmaster Tools: verifique o domínio por DNS (registro TXT) ou adicione a meta tag de verificação no `head()` de `_build/build.py`. **Não altere registros MX.**

## Como configurar o formulário

Sem backend autorizado, o formulário **não envia dados a servidores**: ele valida os campos, monta a mensagem e abre o WhatsApp oficial (5515981539441). A confirmação exibida deixa claro que o envio só ocorre quando o visitante confirma no WhatsApp.

Proteções: validação, máscara de telefone, campo-isca (honeypot), tempo mínimo de preenchimento, intervalo entre envios e limpeza de caracteres.

Para enviar por e-mail no futuro, use um backend próprio ou serviço autorizado, com as credenciais **no servidor** (nunca no JavaScript), limitação de requisições e validação também no servidor. Atualize `form-action` na Content Security Policy.

## Como conectar o domínio (somente após autorização)

1. Faça backup completo do WordPress atual (arquivos e banco de dados).
2. Publique os arquivos na hospedagem e ative o `.htaccess` (HTTPS, 301 e cabeçalhos de segurança).
3. Em `_build/build.py`, mude `INDEXAR = True` e `PAGES_BASE = "/"`; rode o gerador. Remova o `X-Robots-Tag` do `.htaccess` e a faixa de “proposta não oficial” (função `header()`).
4. Não altere DNS, MX ou hospedagem sem autorização explícita da empresa.
5. Envie o `sitemap.xml` no Search Console e monitore cobertura e erros 404.

## Como atualizar o sitemap

O `sitemap.xml` é gerado pelo `python _build/build.py` com as URLs definitivas (`SITE_URL`). Atualize `DATA_REVISAO` quando o conteúdo mudar.

## Visualização no GitHub Pages

Se o GitHub Pages estiver ativo, a demonstração fica em `https://guilherme129.github.io/site-corretora-de-seguros-sao-bento/`. O `404.html` usa `<base href>` com esse caminho (`PAGES_BASE`).
