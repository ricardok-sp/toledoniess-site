# toledoniess-site

Versão estática do site da Toledo Niess Advocacia, copiada de https://ricardokahn.wixsite.com/toledoniess em 22/12/2026.

- Produção: https://www.toledoniess.com.br (desde 22/12/2026; o endereço sem www e o antigo ricardok-sp.github.io/toledoniess-site redirecionam para ele).
- DNS no Registro.br: raiz com os 4 A do GitHub Pages (185.199.108–111.153), `www` CNAME `ricardok-sp.github.io`, TXT `_github-pages-challenge-ricardok-sp` de verificação do domínio. Os MX (e-mail no Google) não fazem parte do site e não devem ser mexidos.
- O Wix deixou de servir o domínio.

## Como funciona

`build.py` (só biblioteca padrão do Python) junta `content/` e `static/` em `dist/`. O `dist/` não vai para o Git: a cada push na `main`, `.github/workflows/previa.yml` gera e publica o site em produção (indexável, com canonical).

```
python3 build.py                                   # prévia: base /toledoniess-site/, noindex
python3 build.py --base / --origem https://www.toledoniess.com.br --indexar   # produção
```

| O quê | Onde |
|---|---|
| Textos das páginas e dos posts | `content/**/*.html` |
| Dados dos posts (título, data, categorias, ordem) | `content/blog.json` |
| Visual | `static/site.css` |
| Menu do celular (único JavaScript) | `static/site.js` |
| Títulos, descriptions, menu e montagem | `build.py` |

Nos fragmentos, `{{base}}` vira o prefixo do site e `class="gap"` marca a linha em branco que havia antes do parágrafo no original.

## Decisões

- **Textos do original**, com correções autorizadas por Ricardo em 22/12/2026: erros de digitação, links trocados, organizador e datas reais (ver histórico do Git). Reorganizar não muda texto: as áreas de O Escritório viram `<details>` montados pelo `build.py` a partir dos mesmos fragmentos.
- **Linha "Atuação" dos advogados** (`FOCO` no `build.py`) é derivada do currículo e dos livros de cada um; confirmar com o escritório antes da produção.
- **Endereços extintos** (`redirecionar` em `content/blog.json`) viram página com refresh, canonical e noindex, fora do sitemap. Hoje: a categoria duplicada `pensão-alimentícia-1`.
- **Dados estruturados** (schema.org `LegalService` na home, advogados e contato, com áreas em `knowsAbout` e `hasMap`; advogados como `Person`; cada post como `Article` com o escritório de autor). Sem coordenadas: o OpenStreetMap só localiza a avenida, não o número 3300, e a localização exata vem do Perfil da Empresa no Google.
- **Páginas por assunto** (`/areas/<slug>/`, lista `ASSUNTOS` no `build.py`): Família e Sucessões, Internacional, Eleitoral, Trabalho, Pessoas com Deficiência, Civil e Imobiliário. Só texto já existente: cada página junta os itens de O Escritório daquele assunto, os advogados pela linha "Atuação", os livros e os artigos das categorias ligadas; dados `Service`. Em O Escritório, o item aberto ganha o link "Página de …". Item listado em `ASSUNTOS` que não exista em O Escritório quebra o build (sem página vazia). Perguntas frequentes por assunto dependem de texto do escritório.
- **SEO**: títulos com o assunto primeiro e a marca no fim, até ~67 caracteres; `robots.txt` com o sitemap só no build `--indexar`; imagem de compartilhamento `og.jpg` (1200×630, foto do topo + logo) e `og.png` quadrado como logo.
- **Ano do rodapé** sai do build; o workflow roda em 1º de janeiro para atualizá-lo.
- **Mesmos caminhos do Wix** (`/post/usucapião-em-cartório`, `/artigos/categories/...`), cada um como pasta com `index.html`.
- **noindex por meta tag**, sem bloquear no robots.txt: o buscador precisa ler a página para ver o noindex. O canonical só sai com `--indexar`.
- **Formulário trocado** por WhatsApp, telefone e e-mail.
- **Fontes**: Jost (títulos) e Source Sans 3 (texto), ambas OFL e variáveis, em `static/fonts/` (22/12/2026). Substituíram Anton e Barlow (herdadas do Wix) por uma leitura mais leve, coerente com "advocacia humanizada"; a Jost é da família geométrica do "TOLEDO NIESS" do logo. A Cormorant Garamond foi testada e recusada (fina e solene demais).
- **Mapa**: incorporação do Google Maps, sem chave de API.
