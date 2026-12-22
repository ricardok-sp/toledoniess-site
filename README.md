# toledoniess-site

Versão estática do site da Toledo Niess Advocacia, copiada de https://ricardokahn.wixsite.com/toledoniess em 22/12/2026.

- Prévia (noindex): https://ricardok-sp.github.io/toledoniess-site/
- O site oficial continua no Wix. Nada aqui altera o DNS de toledoniess.com.br.

## Como funciona

`build.py` (só biblioteca padrão do Python) junta `content/` e `static/` em `dist/`. O `dist/` não vai para o Git: a cada push na `main`, `.github/workflows/previa.yml` gera e publica a prévia.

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

- **Textos literais**, inclusive erros de digitação do original. Corrigir é decisão do escritório.
- **Mesmos caminhos do Wix** (`/post/usucapião-em-cartório`, `/artigos/categories/...`), cada um como pasta com `index.html`.
- **noindex por meta tag**, sem bloquear no robots.txt: o buscador precisa ler a página para ver o noindex. O canonical só sai com `--indexar`.
- **Formulário trocado** por WhatsApp, telefone e e-mail.
- **Fontes**: Anton (a mesma do original) e Barlow, ambas OFL, em `static/fonts/`. A Barlow substitui a DIN Next, que é licenciada.
- **Mapa**: incorporação do Google Maps, sem chave de API.
