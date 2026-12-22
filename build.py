#!/usr/bin/env python3
"""Gera o site estático em dist/ a partir de content/ e static/. Só biblioteca padrão.

Prévia (padrão): python3 build.py
Produção:        python3 build.py --base / --origem https://www.toledoniess.com.br --indexar
"""
import argparse
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent
CONTENT = RAIZ / "content"
SAIDA = RAIZ / "dist"

MARCA = "Toledo Niess Advocacia e Consultoria Jurídica"
EMAIL = "advocacia@toledoniess.com.br"
ASSUNTO = quote("Contato através do website toledoniess.com.br")
WHATSAPP = "https://api.whatsapp.com/send?phone=5511916652932"
TELEFONE = "+551150929141"
ENDERECO = {"rua": "Av. Vereador José Diniz, 3300, cj. 407", "bairro": "Campo Belo", "cidade": "São Paulo", "uf": "SP"}
SOCIAIS = ["http://www.facebook.com/toledoniess", "https://www.instagram.com/toledoniess/"]
MAPA = "https://maps.google.com/maps?q=" + quote("Av. Vereador José Diniz, 3300 - Campo Belo, São Paulo - SP") + "&z=15&hl=pt-BR&output=embed"

MENU = [("escritorio", "O ESCRITÓRIO"), ("advogados", "ADVOGADOS"), ("artigos", "ARTIGOS"), ("livros", "LIVROS"), ("contato", "CONTATO")]

ADVOGADOS = [
    ("andrea-kahn", "Dra. Andréa Patrícia Toledo Távora Niess Kahn", "Sócia - OAB/SP 221.337", "Dra. Andréa Kahn", 540, 739),
    ("luciana-souza", "Dra. Luciana Toledo Niess de Souza", "Sócia - OAB/SP 195.377", "Dra. Luciana Souza", 369, 434),
    ("lucy-niess", "Dra. Lucy Toledo das Dores Niess", "Sócia - OAB/SP 33.882", "Dra. Lucy Niess", 210, 280),
    ("pedro-niess", "Dr. Pedro Henrique Távora Niess", "Sócio - OAB/SP 33.697", "Dr. Pedro Niess", 920, 1320),
]

# Uma linha por advogado: áreas tiradas do próprio currículo e dos livros de cada um.
FOCO = {
    "andrea-kahn": "Direito Internacional, de Família, Eleitoral e das Pessoas com Deficiência",
    "luciana-souza": "Direito Internacional, Eleitoral, Ambiental e das Pessoas com Deficiência",
    "lucy-niess": "Direito do Trabalho, Civil e Empresarial",
    "pedro-niess": "Direito Eleitoral, Civil e Processual Civil",
}

# Ícones de traço fino (desenho no estilo Lucide, licença ISC), herdam a cor do texto.
ICONES = {
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "instagram": '<rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
    "whatsapp": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/><path d="M9.5 9.5c0 3 2 5 5 5l1-1.2-1.8-.9-.8.8c-.9-.4-1.7-1.2-2.1-2.1l.8-.8-.9-1.8z"/>',
    "telefone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "email": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
}


def icone(nome, tamanho=24):
    return (f'<svg class="icone" viewBox="0 0 24 24" width="{tamanho}" height="{tamanho}" fill="none" stroke="currentColor" '
            f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONES[nome]}</svg>')


# Frase de abertura de cada advogado, tirada do próprio currículo. Proposta: confirmar com o escritório.
ABERTURA = {
    "andrea-kahn": "Doutora pela PUC-SP, com formação na escola da Ordem dos Advogados de Paris, Andréa acompanha de perto questões de família, casos que atravessam fronteiras e a defesa dos direitos das pessoas com deficiência.",
    "luciana-souza": "Doutora pela PUC-SP e professora por muitos anos, Luciana une o direito internacional, eleitoral e ambiental a uma visão humanista do Direito, tema do grupo de pesquisa que fundou.",
    "lucy-niess": "Com a experiência de Auditora-Fiscal do Trabalho e de professora na USP e na PUC-SP, Lucy orienta pessoas e empresas para que as relações de trabalho sejam justas e seguras para os dois lados.",
    "pedro-niess": "Subprocurador-Geral da República aposentado e professor de Direito por cerca de 40 anos, Pedro traz ao escritório a experiência de quem conheceu o processo civil e o eleitoral por dentro.",
}

# Colunas da página de livros, na ordem do original.
LIVROS = [
    [
        ("ordem-publica", "Ordem Pública e Homologação de Decisão Estrangeira no Brasil (2019)"),
        ("alimentos", "Alimentos (2004)"),
        ("comentarios-dudh", "Comentários à Declaração Universal dos Direitos Humanos (2011)"),
    ],
    [
        ("direito-eleitoral", "Direito Eleitoral (2016)"),
        ("pessoas-portadoras", "Pessoas portadoras de deficiência no direito brasileiro (2003)"),
        ("direito-ambiental", "Direito Ambiental - Vol. 2 (2015)"),
    ],
]

# Editora, ano, ISBN e onde comprar; conferidos em 22/12/2026 (links com status 200).
EDICAO = {
    "ordem-publica": ("Edipro", "2019", "978-85-7283-973-0", "https://edipro.com.br/livro/ordem-publica-e-homologacao-de-decisao-estrangeira-no-brasil/", "Ver na editora"),
    "alimentos": ("Editora RCS", "2004", None, None, None),
    "comentarios-dudh": ("Conceito Editorial", "2011", "978-85-7874-226-3", "https://www.amazon.com.br/dp/8578742265", "Ver na Amazon"),
    "direito-eleitoral": ("Edipro", "2016", "978-85-7283-909-9", "https://edipro.com.br/livro/direito-eleitoral/", "Ver na editora"),
    "pessoas-portadoras": ("Editora Juarez de Oliveira", "2003", "978-85-7453-375-9", "https://www.amazon.com.br/dp/8574533750", "Ver na Amazon"),
    "direito-ambiental": ("Embrapa", "2015", "978-85-7035-424-2", "https://www.amazon.com.br/dp/857035424X", "Ver na Amazon"),
}

AREAS = [
    ("pessoasfsicas", "pessoas", "Para pessoas físicas", "icone-pessoas"),
    ("empresas", "empresas", "Para empresas", "icone-empresas"),
    ("eleitoral", "eleitoral", "Para partidos, candidatos,<br>pré-candidatos e coligações", "icone-eleitoral"),
    ("assessoria", "assessoria", "Assessoria e conciliações", "icone-assessoria"),
]

ATUACAO = [
    ("pessoasfsicas", "pessoas", "Para<br>pessoas físicas", "icone-pessoas"),
    ("empresas", "empresas", "Para<br>empresas", "icone-empresas"),
    ("eleitoral", "eleitoral", "Para partidos políticos,<br>pré-candidatos, candidatos e coligações", "icone-eleitoral"),
    ("assessoria", "assessoria", "Assessoria e conciliações", "icone-assessoria"),
]

# Páginas por assunto (/areas/<slug>/), montadas só com os itens de O Escritório (fragmento, termo).
# Advogados pela linha "Atuação" (FOCO) de cada um; livros e categorias de artigos ligados ao assunto.
ASSUNTOS = [
    ("familia-e-sucessoes", "Família e Sucessões", "Advogados de Família e Sucessões em São Paulo",
     [("pessoas", "família"), ("pessoas", "sucessões")],
     ["andrea-kahn"], ["alimentos"], ["direito-de-família", "pensão-alimentícia"]),
    ("direito-internacional", "Direito Internacional", "Direito Internacional e sentença estrangeira em SP",
     [("pessoas", "internacional")],
     ["andrea-kahn", "luciana-souza"], ["ordem-publica", "comentarios-dudh"], ["direito-internacional"]),
    ("direito-eleitoral", "Direito Eleitoral", "Advogados de Direito Eleitoral em São Paulo",
     [("eleitoral", "eleitoral")],
     ["andrea-kahn", "luciana-souza", "pedro-niess"], ["direito-eleitoral"], []),
    ("direito-do-trabalho", "Direito do Trabalho", "Advogados de Direito do Trabalho em São Paulo",
     [("pessoas", "trabalhista"), ("empresas", "trabalhista")],
     ["lucy-niess"], [], ["direito-do-trabalho", "gestante"]),
    ("pessoas-com-deficiencia", "Direitos das Pessoas com Deficiência", "Direitos da pessoa com deficiência: advogados em SP",
     [("pessoas", "pessoas com deficiência"), ("empresas", "pessoas com deficiência")],
     ["andrea-kahn", "luciana-souza"], ["pessoas-portadoras"], []),
    ("civil-e-imobiliario", "Direito Civil e Imobiliário", "Advogados de Direito Civil e Imobiliário em São Paulo",
     [("pessoas", "cível"), ("pessoas", "imobiliário"), ("pessoas", "consumidor"), ("empresas", "cível"), ("empresas", "empresarial")],
     ["lucy-niess", "pedro-niess"], [], ["direito-imobiliário"]),
]
PUBLICO = {"pessoas": "para pessoas físicas", "empresas": "para empresas", "eleitoral": "", "assessoria": ""}
ASSUNTO_DO_ITEM = {(arq, termo): slug for slug, _, _, itens, *_ in ASSUNTOS for arq, termo in itens}

BLOG = json.loads((CONTENT / "blog.json").read_text(encoding="utf-8"))
POSTS = {p["slug"]: p for p in BLOG["posts"]}
CATEGORIAS = {c["slug"]: c["nome"] for c in BLOG["categorias"]}

esc = html.escape


class Site:
    def __init__(self, base, origem, indexar):
        self.base = "/" + base.strip("/") + "/" if base.strip("/") else "/"
        self.origem = origem.rstrip("/")
        self.indexar = indexar
        self.caminhos = []

    def url(self, caminho=""):
        """URL interna a partir de um caminho legível ('post/usucapião-em-cartório')."""
        return self.base + (quote(caminho) + "/" if caminho else "")

    def img(self, nome):
        return f"{self.base}img/{nome}"

    def fragmento(self, nome):
        texto = (CONTENT / f"{nome}.html").read_text(encoding="utf-8")
        return texto.replace("{{base}}", self.base)

    def gravar(self, caminho, titulo, descricao, corpo, ativo=None, whatsapp=False, tipo="website", imagem="og.jpg", arquivo=None, dados=None):
        absoluta = self.origem + self.url(caminho)
        meta = [] if arquivo else [
            f'<meta property="og:type" content="{tipo}">',
            f'<meta property="og:site_name" content="{MARCA}">',
            '<meta property="og:locale" content="pt_BR">',
            f'<meta property="og:title" content="{esc(titulo)}">',
            f'<meta property="og:description" content="{esc(descricao)}">',
            f'<meta property="og:url" content="{absoluta}">',
            f'<meta property="og:image" content="{self.origem}{self.img(imagem)}">',
        ]
        if dados:
            meta.append('<script type="application/ld+json">' + json.dumps(dados, ensure_ascii=False).replace("</", "<\\/") + "</script>")
        if not self.indexar or arquivo:
            meta.insert(0, '<meta name="robots" content="noindex,nofollow">')
        else:
            meta.insert(0, f'<link rel="canonical" href="{absoluta}">')
        itens = "\n".join(
            f'        <li><a href="{self.url(c)}"{" class=\"ativo\"" if c == ativo else ""}{" aria-current=\"page\"" if c == caminho else ""}>{t}</a></li>'
            for c, t in MENU
        )
        flutuante = (
            f'<a class="whats" href="{WHATSAPP}" target="_blank" rel="noopener">'
            f'<img src="{self.img("whatsapp.webp")}" alt="Envie uma mensagem pelo WhatsApp" width="55" height="55"></a>\n'
            if whatsapp else ""
        )
        pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(descricao)}">
{chr(10).join(meta)}
<link rel="icon" type="image/png" href="{self.img("favicon.png")}">
<link rel="preload" href="{self.base}fonts/jost.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{self.base}site.css">
<script src="{self.base}site.js" defer></script>
</head>
<body id="topo">
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
<header class="cabecalho">
  <div class="cabecalho-caixa">
    <a class="logo" href="{self.url()}"><img src="{self.img("logo-branco.webp")}" alt="Toledo Niess Advocacia Humanizada" width="250" height="51"></a>
    <button class="menu-botao" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menu"><span></span><span></span><span></span></button>
    <nav id="menu" class="menu" aria-label="Principal">
      <ul>
{itens}
      </ul>
    </nav>
  </div>
</header>
<main id="conteudo">
{corpo.strip()}
</main>
{flutuante}<footer class="rodape">
  <a href="#topo"><svg viewBox="0 0 30 18" width="30" height="18" aria-hidden="true"><path d="M2 16 15 3l13 13" fill="none" stroke="currentColor" stroke-width="3"/></svg>VOLTAR AO TOPO</a>
  <p>©2022–{date.today().year} por Toledo Niess</p>
</footer>
</body>
</html>
"""
        destino = SAIDA / arquivo if arquivo else SAIDA / caminho / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        with open(destino, "w", encoding="utf-8", newline="\n") as f:
            f.write(pagina)
        if not arquivo:
            self.caminhos.append(caminho)

    # --- blocos ---

    def faixa(self, titulo, nivel="h1"):
        return f"""<div class="faixa">
  <img src="{self.img("tn.webp")}" alt="" width="86" height="51">
  <{nivel}>{titulo}</{nivel}>
</div>"""

    def sociais(self, cor):
        return f"""<div class="sociais">
  <a href="http://www.facebook.com/toledoniess" target="_blank" rel="noopener" aria-label="Facebook">{icone("facebook", 28)}</a>
  <a href="https://www.instagram.com/toledoniess/" target="_blank" rel="noopener" aria-label="Instagram">{icone("instagram", 28)}</a>
</div>"""

    def canais(self):
        """Ocupa o lugar do formulário do Wix."""
        return f"""<div class="canais">
  <a href="{WHATSAPP}" target="_blank" rel="noopener">{icone("whatsapp")}<span><strong>WhatsApp</strong> (011) 91665-2932</span></a>
  <a href="tel:+551150929141">{icone("telefone")}<span><strong>Telefone</strong> (011) 5092-9141</span></a>
  <a href="mailto:{EMAIL}?subject={ASSUNTO}">{icone("email")}<span><strong>Email</strong> {EMAIL}</span></a>
</div>"""

    def ancoras(self, itens):
        return '<nav class="ancoras" aria-label="Nesta página">\n' + "\n".join(
            f'  <a href="#{i}"><span>{t}</span></a>' for i, t in itens) + "\n</nav>"

    def autor(self, post):
        return f"""<div class="autor">
  <img src="{self.img("autor.webp")}" alt="" width="32" height="32">
  <p><span>{BLOG["autor"]}</span> <span><time datetime="{post["iso"]}">{post["data"]}</time> • {post["leitura"]}</span></p>
</div>"""

    def barra(self, atual):
        def link(slug, nome):
            marca = ' aria-current="page"' if slug == atual else ""
            return f'<a href="{self.url("artigos" + (f"/categories/{slug}" if slug else ""))}"{marca}>{nome}</a>'
        cats = [("", "Todos os posts")] + list(CATEGORIAS.items())
        return f"""<nav class="barra" aria-label="Categorias">
  {" ".join(link(*c) for c in cats[:4])}
  <details><summary>Mais</summary><div>{" ".join(link(*c) for c in cats[4:])}</div></details>
</nav>"""

    def cartao(self, p, nivel="h2"):
        return f"""<article class="cartao">
  <a href="{self.url("post/" + p["slug"])}" tabindex="-1" aria-hidden="true"><img src="{self.img(f"post-{p['arquivo']}.webp")}" alt="" width="291" height="218" loading="lazy"></a>
  <div>
    {self.autor(p)}
    <{nivel}><a href="{self.url("post/" + p["slug"])}">{esc(p["titulo"])}</a></{nivel}>
    <p>{esc(p["resumo"], quote=False)}</p>
  </div>
</article>"""

    def organizacao(self, com_pessoas=False):
        """Dados estruturados (schema.org) do escritório; com_pessoas acrescenta os advogados."""
        dados = {
            "@context": "https://schema.org",
            "@type": "LegalService",
            "@id": self.origem + self.url() + "#escritorio",
            "name": MARCA,
            "url": self.origem + self.url(),
            "logo": self.origem + self.img("og.png"),
            "image": self.origem + self.img("og.jpg"),
            "telephone": TELEFONE,
            "email": EMAIL,
            "address": {"@type": "PostalAddress", "streetAddress": ENDERECO["rua"] + " - " + ENDERECO["bairro"],
                        "addressLocality": ENDERECO["cidade"], "addressRegion": ENDERECO["uf"], "addressCountry": "BR"},
            "description": "Escritório familiar de advocacia e consultoria jurídica no Campo Belo, São Paulo. Atendimento somente com hora marcada.",
            "hasMap": "https://www.google.com/maps/search/?api=1&query=" + quote(MARCA + ", " + ENDERECO["rua"] + ", São Paulo"),
            "knowsAbout": ["Direito de Família", "Sucessões", "Direito Internacional", "Homologação de sentença estrangeira",
                           "Direito Eleitoral", "Direito do Trabalho", "Direito Civil", "Direito Imobiliário",
                           "Direito do Consumidor", "Direito Previdenciário", "Direitos das Pessoas com Deficiência", "Conciliação"],
            "areaServed": "BR",
            "sameAs": SOCIAIS,
        }
        if com_pessoas:
            dados["employee"] = [
                {"@type": "Person", "name": nome.split(" ", 1)[1].title().replace(" Das ", " das ").replace(" De ", " de "),
                 "jobTitle": oab.title().replace("Oab/Sp", "OAB/SP"), "url": self.origem + self.url("advogados") + "#" + slug,
                 "image": self.origem + self.img(slug + ".webp")}
                for slug, nome, oab, *_ in ADVOGADOS]
        return dados

    def artigo(self, p):
        """Dados estruturados (schema.org Article) de um post; autor e editor são o escritório."""
        escritorio = {"@id": self.origem + self.url() + "#escritorio"}
        return {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": p["titulo"],
            "description": p["descricao"],
            "datePublished": p["iso"],
            "image": self.origem + self.img(f"post-{p['arquivo']}.webp"),
            "mainEntityOfPage": self.origem + self.url("post/" + p["slug"]),
            "author": {"@type": "Organization", "name": MARCA, **escritorio},
            "publisher": {"@type": "Organization", "name": MARCA, "logo": self.origem + self.img("og.png"), **escritorio},
            "inLanguage": "pt-BR",
        }

    def edicao(self, slug):
        editora, ano, isbn, link, rotulo = EDICAO[slug]
        dados = f"<span>{editora}, {ano}" + (f" · ISBN {isbn}" if isbn else "") + "</span>"
        compra = f' <a class="comprar" href="{link}" target="_blank" rel="noopener">{rotulo}</a>' if link else ""
        return f'<p class="edicao">{dados}{compra}</p>'

    def itens(self, arq):
        """Itens (termo, texto) de um fragmento de O Escritório, na ordem; mesmo recorte do colapsaveis."""
        fragmento = self.fragmento("escritorio/" + arq)
        return [(m.group(1).strip().rstrip("-").strip(), re.sub(r"^\s*-\s*", "", m.group(2)).strip())
                for m in re.finditer(r"<li>\s*<strong>(.*?)</strong>(.*?)</li>", fragmento, re.S)]

    def colapsaveis(self, fragmento, arq=None):
        """Cada <li><strong>termo</strong> - texto</li> vira um <details> com o termo como título. Texto inalterado.
        Com arq, o item que tem página por assunto ganha um link para ela."""
        nomes = {s: n for s, n, *_ in ASSUNTOS}
        def item(m):
            termo = m.group(1).strip().rstrip("-").strip()
            texto = re.sub(r"^\s*-\s*", "", m.group(2)).strip()
            slug = ASSUNTO_DO_ITEM.get((arq, termo))
            mais = f'<p class="mais"><a href="{self.url("areas/" + slug)}">Página de {nomes[slug]}</a></p>' if slug else ""
            return f'<details><summary>{termo[:1].upper() + termo[1:]}</summary><p>{texto}</p>{mais}</details>'
        saida, n = re.subn(r"<li>\s*<strong>(.*?)</strong>(.*?)</li>", item, fragmento, flags=re.S)
        assert n and "<li>" not in saida, fragmento[:80]
        if n == 1:
            saida = saida.replace("<details>", "<details open>")
        return re.sub(r"</?ul[^>]*>\n?", "", saida)

    # --- páginas ---

    def home(self):
        itens = "\n".join(f"""<div class="item">
  <a href="{self.url("escritorio")}#{ancora}"><img src="{self.img(icone + ".webp")}" alt="" width="160" height="160" loading="lazy">
  <h3>{titulo}</h3></a>
  <div class="texto">{self.fragmento("home/atuacao-" + arq)}</div>
</div>""" for ancora, arq, titulo, icone in ATUACAO)
        corpo = f"""<section class="hero">
  <h1><img src="{self.img("logo-cartao.webp")}" alt="{MARCA}" width="170" height="118"></h1>
  <p class="lema">Advocacia humanizada: confiança, fidelidade e respeito</p>
  <p class="hora">Atendimento apenas com hora marcada</p>
  <div class="acoes">
    <a class="botao" href="{WHATSAPP}" target="_blank" rel="noopener">Agendar pelo WhatsApp</a>
    <a class="botao-claro" href="{self.url("contato")}">Outros contatos</a>
  </div>
</section>
<section class="filosofia">
  <img src="{self.img("tn.webp")}" alt="" width="86" height="51">
  <h2>Nossa filosofia</h2>
  {self.fragmento("home/filosofia")}
</section>
<section class="atuacao">
  <img src="{self.img("tn.webp")}" alt="" width="86" height="51">
  <h2>Atuação</h2>
  <div class="itens">
{itens}
  </div>
  <a class="botao-contorno" href="{self.url("escritorio")}">Mais sobre o escritório</a>
</section>
<section class="fale">
  <div class="caixa">
    <h2>Fale conosco</h2>
    <div class="duas">
      <div class="dados">{self.fragmento("home/contato")}</div>
      {self.canais()}
    </div>
    {self.sociais("branco")}
  </div>
</section>"""
        self.gravar("", "Toledo Niess Advocacia | Família, Internacional e Eleitoral em SP",
                    "Escritório familiar no Campo Belo, São Paulo: Família e Sucessões, Internacional, Eleitoral, Trabalhista e Pessoas com Deficiência. Atendimento com hora marcada.",
                    corpo, whatsapp=True, dados=self.organizacao())

    def escritorio(self):
        areas = "\n".join(f"""<section id="{ancora}" class="area">
  <div class="area-titulo">
  <img src="{self.img(icone + ".webp")}" alt="" width="150" height="150" loading="lazy">
  <h3>{titulo}</h3></div>
  <div class="itens-area">{self.colapsaveis(self.fragmento("escritorio/" + arq), arq)}</div>
</section>""" for ancora, arq, titulo, icone in AREAS)
        corpo = f"""<div class="faixa faixa-logo"><img src="{self.img("logo-horizontal.webp")}" alt="Toledo Niess Advocacia Humanizada" width="791" height="156"></div>
<div class="caixa escritorio">
<section id="o-escritorio" class="linha">
  <div><h1>O escritório</h1><p class="sub">Ambiente familiar e de confiança</p></div>
  <div>{self.fragmento("escritorio/escritorio")}</div>
</section>
<section class="linha">
  <div><h2>Áreas de atuação</h2><p class="sub">Ampla abrangência - apoio integral ao cliente</p></div>
  <div>{self.fragmento("escritorio/areas")}</div>
</section>
{areas}
<section id="satisfacao" class="linha">
  <div><h2>Satisfação</h2><p class="sub">Clientes satisfeitos sempre</p></div>
  <div>{self.fragmento("escritorio/satisfacao")}</div>
</section>
</div>
{self.ancoras([("o-escritorio", "O Escritório"), ("pessoasfsicas", "Pessoas Físicas"), ("empresas", "Empresas"), ("eleitoral", "Eleitoral"), ("assessoria", "Assessoria"), ("satisfacao", "Satisfação")])}"""
        self.gravar("escritorio", "Áreas de atuação: Família, Internacional e Eleitoral | Toledo Niess",
                    "Conheça o escritório Toledo Niess e suas áreas de atuação para pessoas físicas, empresas, partidos e candidatos, além de assessoria e conciliação.",
                    corpo, "escritorio")

    def advogados(self):
        blocos = "\n".join(f"""<section id="{slug}" class="advogado">
  <img src="{self.img(slug + ".webp")}" alt="{curto}" width="{larg}" height="{alt}"{' class="pequena"' if larg < 300 else ''}{' loading="lazy"' if i else ''}>
  <div>
    <h2>{nome}</h2>
    <p class="oab">{oab}</p>
    <p class="abertura">{ABERTURA[slug]}</p>
    <p class="foco"><strong>Atuação:</strong> {FOCO[slug]}</p>
    <div class="curriculo">{self.fragmento("advogados/" + slug)}</div>
    <a class="botao" href="{self.url("contato")}">Fale comigo</a>
  </div>
</section>""" for i, (slug, nome, oab, curto, larg, alt) in enumerate(ADVOGADOS))
        corpo = f"""{self.faixa("Advogados")}
<div class="caixa advogados">
{blocos}
</div>
{self.ancoras([(a[0], a[3]) for a in ADVOGADOS])}"""
        self.gravar("advogados", "Advogados: Andréa Kahn, Luciana Souza, Lucy e Pedro Niess",
                    "Formação e atuação de Andréa Patrícia Toledo Távora Niess Kahn, Luciana Toledo Niess de Souza, Lucy Toledo das Dores Niess e Pedro Henrique Távora Niess.",
                    corpo, "advogados", dados=self.organizacao(com_pessoas=True))

    def livros(self):
        colunas = "\n".join('<div class="coluna">\n' + "\n".join(f"""<article class="livro" id="{slug}">
  <h2>{titulo}</h2>
  <img src="{self.img(f"livro-{slug}.webp")}" alt="Capa do livro {titulo}" width="319" height="349" loading="lazy">
  {self.edicao(slug)}
  <div>{self.fragmento("livros/" + slug)}</div>
</article>""" for slug, titulo in coluna) + "\n</div>" for coluna in LIVROS)
        self.gravar("livros", "Livros de Direito publicados pelos advogados | Toledo Niess",
                    "Livros publicados pelos advogados do escritório Toledo Niess: Direito Internacional, Eleitoral, Ambiental, Direitos Humanos, alimentos e pessoas com deficiência.",
                    f'{self.faixa("Livros publicados")}\n<div class="caixa livros">\n{colunas}\n</div>', "livros", whatsapp=True)

    def assunto(self, slug, nome, titulo, itens, advogados, livros, categorias):
        textos = {arq: dict(self.itens(arq)) for arq in {a for a, _ in itens}}
        blocos = []
        for arq, termo in itens:
            texto = textos[arq][termo]  # KeyError aqui = item de ASSUNTOS que não existe em O Escritório
            rotulo = (termo[:1].upper() + termo[1:] + (" " + PUBLICO[arq] if PUBLICO[arq] else "")).strip()
            blocos.append(f'<section class="item-assunto">\n  <h2>{rotulo}</h2>\n  <p>{texto[:1].upper() + texto[1:]}</p>\n</section>')
        pessoas = {a[0]: a for a in ADVOGADOS}
        quem = "\n".join(f'  <li><a href="{self.url("advogados")}#{s}">{pessoas[s][1]}</a> <span>{pessoas[s][2]}</span></li>' for s in advogados)
        titulos_livros = {s: t for coluna in LIVROS for s, t in coluna}
        lista_livros = "\n".join(f'  <li><a href="{self.url("livros")}#{s}">{titulos_livros[s]}</a></li>' for s in livros)
        posts = [p for p in BLOG["posts"] if set(p["categorias"]) & set(categorias)]
        lista_posts = "\n".join(f'  <li><a href="{self.url("post/" + p["slug"])}">{esc(p["titulo"])}</a></li>' for p in posts)
        extras = ""
        if lista_livros:
            extras += f'<section class="ligados"><h2>Livros</h2><ul>\n{lista_livros}\n</ul></section>\n'
        if lista_posts:
            extras += f'<section class="ligados"><h2>Artigos</h2><ul>\n{lista_posts}\n</ul></section>\n'
        corpo = f"""{self.faixa(nome)}
<div class="caixa assunto">
{chr(10).join(blocos)}
<section class="ligados"><h2>Quem atende</h2><ul>
{quem}
</ul></section>
{extras}<div class="acoes-assunto">
  <a class="botao" href="{WHATSAPP}" target="_blank" rel="noopener">Agendar pelo WhatsApp</a>
  <a class="botao-contorno" href="{self.url("escritorio")}">Todas as áreas de atuação</a>
</div>
</div>"""
        primeiro = re.sub(r"<[^>]+>", "", textos[itens[0][0]][itens[0][1]])
        descricao = f"{nome} no escritório Toledo Niess, Campo Belo, São Paulo: {primeiro}"
        if len(descricao) > 158:
            descricao = descricao[:155].rsplit(" ", 1)[0].rstrip(",;:") + "…"
        dados = {
            "@context": "https://schema.org",
            "@type": "Service",
            "name": nome,
            "serviceType": nome,
            "url": self.origem + self.url("areas/" + slug),
            "provider": {"@id": self.origem + self.url() + "#escritorio", "@type": "LegalService", "name": MARCA},
            "areaServed": {"@type": "City", "name": "São Paulo"},
        }
        self.gravar("areas/" + slug, f"{titulo} | Toledo Niess", descricao, corpo, "escritorio", whatsapp=True, dados=dados)

    def contato(self):
        corpo = f"""{self.faixa("Contato")}
<div class="caixa contato">
  <div>
    <h2>Conte com a experiência de nossa equipe. Entre em contato agora mesmo.</h2>
    <div class="dados">{self.fragmento("contato/dados")}</div>
    {self.sociais("cinza")}
  </div>
  <div>
    <iframe src="{esc(MAPA)}" title="Mapa: {MARCA}" width="460" height="209" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
    {self.canais()}
  </div>
</div>"""
        self.gravar("contato", "Contato: advogados no Campo Belo, São Paulo | Toledo Niess",
                    "Fale com o escritório Toledo Niess por WhatsApp, telefone ou e-mail. Av. Vereador José Diniz, 3300, cj. 407, Campo Belo, São Paulo. Atendimento com hora marcada.",
                    corpo, "contato", whatsapp=True, dados=self.organizacao())

    def listagem(self, caminho, titulo, descricao, atual, posts):
        corpo = f"""{self.faixa("Artigos")}
<div class="caixa blog">
{self.barra(atual)}
<div class="grade">
{chr(10).join(self.cartao(p) for p in posts)}
</div>
</div>"""
        self.gravar(caminho, titulo, descricao, corpo, "artigos", whatsapp=True)

    def post(self, p):
        cats = "\n".join(f'  <li><a href="{self.url("artigos/categories/" + c)}">{CATEGORIAS[c]}</a></li>' for c in p["categorias"])
        atualizado = f'<p class="atualizado">Atualizado: {p["atualizado"]}</p>' if p["atualizado"] else ""
        recentes = ""
        if p["recentes"]:
            recentes = f"""<section class="recentes">
<header><h2>Posts recentes</h2><a href="{self.url("artigos")}">Ver tudo</a></header>
<div class="grade">
{chr(10).join(self.cartao(POSTS[s], "h3") for s in p["recentes"])}
</div>
</section>"""
        link = quote(self.origem + self.url("post/" + p["slug"]), safe="")
        corpo = f"""<div class="caixa blog">
{self.barra(None)}
<article class="post">
{self.autor(p)}
<h1>{esc(p["titulo"])}</h1>
{atualizado}
<div class="corpo">
{self.fragmento("posts/" + p["arquivo"])}</div>
<footer>
<p class="partilhar">Compartilhar:
  <a href="https://www.facebook.com/sharer/sharer.php?u={link}" target="_blank" rel="noopener">Facebook</a>
  <a href="https://twitter.com/intent/tweet?url={link}" target="_blank" rel="noopener">X</a>
  <a href="https://www.linkedin.com/sharing/share-offsite/?url={link}" target="_blank" rel="noopener">LinkedIn</a></p>
<ul class="categorias">
{cats}
</ul>
</footer>
</article>
{recentes}
</div>"""
        self.gravar("post/" + p["slug"], f"{p['titulo']} | Toledo Niess", p["descricao"], corpo, tipo="article", imagem=f"post-{p['arquivo']}.webp", dados=self.artigo(p))

    def nao_encontrada(self):
        corpo = f"""{self.faixa("Página não encontrada")}
<div class="caixa vazio">
  <p>O endereço que você abriu não existe ou mudou de lugar.</p>
  <a class="botao-contorno" href="{self.url()}">Ir para a página inicial</a>
</div>"""
        self.gravar("", f"Página não encontrada | {MARCA}", "O endereço que você abriu não existe ou mudou de lugar.", corpo, arquivo="404.html")

    def redirecionamentos(self):
        """Endereços antigos que deixaram de existir; fora do sitemap."""
        for velho, novo in BLOG.get("redirecionar", {}).items():
            destino = self.url(novo)
            pasta = SAIDA / velho
            pasta.mkdir(parents=True, exist_ok=True)
            with open(pasta / "index.html", "w", encoding="utf-8", newline="\n") as f:
                f.write(f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Página movida</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{self.origem}{destino}">
<meta http-equiv="refresh" content="0; url={destino}"></head>
<body><p>Esta página mudou para <a href="{destino}">{destino}</a>.</p></body></html>
''')

    def sitemap(self):
        linhas = "\n".join(f"  <url><loc>{self.origem}{self.url(c)}</loc></url>" for c in self.caminhos)
        with open(SAIDA / "sitemap.xml", "w", encoding="utf-8", newline="\n") as f:
            f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{linhas}\n</urlset>\n')

    def robots(self):
        linhas = ["User-agent: *", "Allow: /"]
        if self.indexar:
            linhas.append(f"Sitemap: {self.origem}{self.url()}sitemap.xml")
        (SAIDA / "robots.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    def gerar(self):
        if SAIDA.exists():
            shutil.rmtree(SAIDA)
        shutil.copytree(RAIZ / "static", SAIDA)
        self.home()
        self.escritorio()
        for a in ASSUNTOS:
            self.assunto(*a)
        self.advogados()
        self.livros()
        self.contato()
        self.listagem("artigos", "Artigos de Direito de Família, Trabalho e Internacional | Toledo Niess",
                      "Artigos do escritório Toledo Niess sobre Direito de Família, do Trabalho, Imobiliário e Internacional.",
                      "", BLOG["posts"])
        for slug, nome in CATEGORIAS.items():
            posts = [p for p in BLOG["posts"] if slug in p["categorias"]]
            self.listagem(f"artigos/categories/{slug}", f"{nome}: artigos | Toledo Niess",
                          f"{nome}: artigos do escritório Toledo Niess. " + "; ".join(p["titulo"] for p in posts) + ".", slug, posts)
        for p in BLOG["posts"]:
            self.post(p)
        self.nao_encontrada()
        self.redirecionamentos()
        self.sitemap()
        self.robots()
        sobra = [f for f in SAIDA.rglob("*.html") if re.search(r"\{\{|wixsite|wixstatic|parastorage", f.read_text(encoding="utf-8"))]
        assert not sobra, sobra
        print(f"{len(self.caminhos)} páginas + 404 em {SAIDA} (base {self.base}, {'indexável' if self.indexar else 'noindex'})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="/toledoniess-site/")
    ap.add_argument("--origem", default="https://ricardok-sp.github.io")
    ap.add_argument("--indexar", action="store_true", help="publica sem noindex e com canonical")
    a = ap.parse_args()
    Site(a.base, a.origem, a.indexar).gerar()
