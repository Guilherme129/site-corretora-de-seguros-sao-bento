# Checklist de publicação — São Bento Corretora de Seguros

> Proposta de modernização **não oficial**. Nada deve ser publicado no domínio da empresa, nem o `noindex` removido, sem autorização formal da São Bento Corretora de Seguros.

## 1. Autorizações

- [ ] Autorização formal para a publicação definitiva do novo site.
- [ ] Autorização de uso do logotipo original (baixado de `saobentologobranco.png` do site atual).
- [ ] Logotipo em versão colorida/escura para fundos claros e para o `logo` dos dados estruturados (hoje só existe a versão branca).
- [ ] Autorização para uso de logotipos das seguradoras parceiras (hoje aparecem apenas os nomes, em texto).
- [ ] Fotografias reais autorizadas para todos os espaços “foto aqui” (hero, institucional, equipe, produtos, capas do blog).
- [ ] Autorização para alterar domínio, DNS e hospedagem (não alterar registros MX).

## 2. Informações que dependem de confirmação

- [ ] **Registro SUSEP da corretora:** consultar em fonte oficial (SUSEP) e informar o número correto. Nenhum número foi incluído no site.
- [ ] **Instagram:** o site atual linka `instagram.com/saobentocorretoradeseguros/`. Confirmar que é o perfil oficial (e não homônimo) antes de incluí-lo em `sameAs`. Hoje está apenas no rodapé.
- [ ] **Facebook:** o site atual linka `facebook.com/saobentocorretoradeseguros/`. Confirmar se está ativo e é oficial.
- [ ] **Seguradoras parceiras:** confirmar se as 24 parcerias apresentadas no site atual continuam vigentes (Zurich, AIG, Aliro, Allianz, Amil, Argo, Azul Seguros, Berkley, Bradesco Seguros, Chubb, Essor, Excelsior, HDI, Icatu, Itaú Seguros, Mapfre, MSGI, NotreDame Intermédica, Porto Seguro, Pottencial, Sompo, Suhai, SulAmérica, Yelum).
- [ ] **Juliana Paula:** confirmar situação atual das certificações CPA-10, CPA-20 e SUSEP (não foram exibidas no novo site até a confirmação), cargo/função na empresa e autorização para publicar a biografia.
- [ ] **Jorge Muratorio:** confirmar cargo/função e autorização para publicar a biografia. Nenhum título, registro ou especialização além do informado foi atribuído.
- [ ] **Endereço comercial:** confirmar se haverá endereço público. Hoje o site e os dados estruturados mostram apenas “Sorocaba - SP”.
- [ ] **Soluções em financiamentos:** confirmar quais modalidades e instituições a empresa efetivamente oferece, para detalhar a página `/financiamentos/`.
- [ ] **Consórcios:** confirmar administradoras parceiras e tipos de consórcio oferecidos (imóveis, veículos, outros).
- [ ] **Planos de saúde:** confirmar operadoras e modalidades efetivamente comercializadas.
- [ ] **Serviços de acompanhamento pós-venda** (renovação, sinistros) efetivamente prestados, para ajustar a etapa 5 de “Como funciona”.
- [ ] **Cotador externo** (`saobentocorretora.aggilizador.com.br`): confirmar que segue ativo e quais produtos ele cota (hoje indicado em auto e moto).
- [ ] **Responsável pela revisão técnica** das páginas de produto e dos artigos (nome e qualificação a exibir).
- [ ] **Encarregado de dados (DPO)** e canal oficial para titulares de dados (hoje: e-mail geral).

## 3. Conteúdo

- [ ] Revisão técnica de todas as páginas de produto (coberturas, limitações, fatores de preço, FAQs).
- [ ] Revisão jurídica da Política de privacidade, Política de cookies e Termos de uso (hoje marcadas como minuta).
- [ ] Redação, revisão e publicação dos artigos do blog (20 pautas), com autor, datas reais e fontes oficiais.
- [ ] Remover a faixa “Proposta de modernização não oficial” e os avisos de minuta somente após aprovação.
- [ ] Atualizar `DATA_REVISAO` em `_build/build.py` quando o conteúdo for aprovado.

## 4. Configurações técnicas para o lançamento

- [ ] `INDEXAR = True` e `PAGES_BASE = "/"` em `_build/build.py`; rodar `python _build/build.py`.
- [ ] Remover `X-Robots-Tag` do `.htaccess`.
- [ ] Backup completo do WordPress atual (arquivos, banco e configurações do Yoast).
- [ ] Exportar do Search Console a lista de URLs indexadas e conferir os redirecionamentos 301.
- [ ] Certificado HTTPS ativo e redirecionamento http → https.
- [ ] IDs reais de GA4 ou GTM em `assets/js/config.js` (não inventar).
- [ ] Verificação no Google Search Console e no Bing Webmaster Tools; envio do `sitemap.xml`.
- [ ] Perfil da Empresa no Google com nome, telefone e site consistentes.
- [ ] Fontes locais Manrope e Inter em `assets/fonts/` (opcional).
- [ ] Se houver backend de formulário: credenciais só no servidor, limite de requisições, validação no servidor e atualização da CSP.

## 5. Testes a realizar antes da publicação definitiva

Nenhum teste automatizado foi executado nesta etapa.

**Funcionalidade**
- [ ] Todos os links internos e externos; breadcrumbs; âncoras do sumário.
- [ ] Menu mobile (abrir, fechar, tecla Esc) e “Soluções por perfil” (clique e setas do teclado).
- [ ] Formulário: validações, máscara de telefone, campos de empresa, pré-seleção via `?produto=`, abertura do WhatsApp com a mensagem correta em celular e desktop.
- [ ] Botão flutuante de WhatsApp com a mensagem de cada página.
- [ ] Banner de cookies: aceitar, rejeitar, preferências e reabertura pelo rodapé.
- [ ] Página 404 no servidor final.

**Segurança**
- [ ] Cabeçalhos (CSP, HSTS, X-Content-Type-Options, Referrer-Policy, X-Frame-Options) em securityheaders.com.
- [ ] Nenhuma credencial ou chave no código público.
- [ ] Tentativas de XSS nos campos do formulário (os textos são sanitizados antes de compor a mensagem).

**Acessibilidade (WCAG 2.2 AA)**
- [ ] Navegação completa por teclado e foco visível.
- [ ] Leitor de tela (NVDA ou VoiceOver) em menu, abas, FAQ e formulário.
- [ ] Contraste com as cores finais e as fotos reais.
- [ ] Zoom de 200% e ausência de rolagem horizontal em 320 px.
- [ ] Preferência por movimento reduzido.

**Performance**
- [ ] Lighthouse (meta: acima de 90 em desempenho, acessibilidade, boas práticas e SEO) e PageSpeed Insights em celular.
- [ ] Core Web Vitals: LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1, especialmente após inserir as fotos reais.
- [ ] Imagens em WebP/AVIF com dimensões explícitas e lazy loading abaixo da dobra.

**SEO**
- [ ] Title, description, H1 e canonical únicos (ver `SEO.md`).
- [ ] Dados estruturados no Teste de Resultados Avançados e no validador do Schema.org.
- [ ] `robots.txt`, `sitemap.xml` e redirecionamentos 301 no servidor final.
- [ ] Prévia de compartilhamento (Open Graph) em WhatsApp e LinkedIn.
- [ ] Em dispositivos reais: Android, iPhone, tablet, notebook e monitor desktop.
