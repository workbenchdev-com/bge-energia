# Site BGE Energia

Site estático (HTML/CSS/JS), gerado por um script Python simples, pronto pra Vercel.

## Como editar

1. Edite os arquivos em `_src/`:
   - `site.json` → telefone, e-mail, endereço, CNPJ, CREA, links
   - `cases.json` → projetos (aparecem em /cases; os marcados com `"destaque": true` vão para a home)
   - `cidades.json` → páginas de SEO local (/energia-solar-<cidade>)
   - `pages/*.html` → textos de cada página · `templates/` → modelo de case e de cidade
2. Rode `python build.py` (gera os `.html` na raiz e o `sitemap.xml`)
3. Rode `python serve.py` e abra http://localhost:5520 para conferir

Parâmetros do simulador e IDs do Google Analytics/Meta Pixel ficam no topo de `js/main.js` (`CONFIG`).

## Imagens

Já aplicadas: logo oficial (`img/marca/`, versão colorida gerada a partir da branca), engenheiro no topo da home e no Sobre, foto do financiamento (sem os dados de GPS do arquivo original), banner da família (serviço residencial), Platio Solar (`img/platio/`), logos de clientes (`img/clientes/`, recortados do print do site antigo) e imagem de compartilhamento `img/og.jpg`.

Fotos de obras em `img/cases/` (campo `"foto"` no `cases.json`) e nos serviços comercial, rural, usinas e O&M.

Ainda com ilustração no lugar de foto:
- cases Sicoob Unicoob (usa vídeo), Fazenda Solar Arapongas e B&B Hamburgueria
- serviço de eletropostos (`_src/pages/servicos.html`)
- fotos dos sócios/equipe (`_src/pages/sobre.html`)

## Pendências com o cliente (seção 3 do roteiro)

- [ ] Logo em vetor (SVG/AI) — a atual vem de um PNG de 197×72, fica levemente suave em telas retina
- [ ] Nome na marca: BGE Energia ou BGE Engenharia (usado: **BGE Energia**)
- [ ] Números: usados os do Instagram (60 mil+ módulos, 1.100+ projetos, R$ 20 mi+ de economia). Confirmar
- [ ] WhatsApp principal: usado **(44) 99836-9907**
- [ ] Endereço/contato das unidades de Paranavaí, Loanda e Santa Cruz de Monte Castelo
- [ ] CNPJ e CREA do responsável técnico (aparecem no rodapé só depois de preenchidos em `site.json`)
- [ ] Dados técnicos dos cases (kWp, módulos, geração, economia, data) + autorização de uso de nomes e logos
- [ ] Depoimentos reais (texto do Reinan e avaliações do Google, com autorização)
- [ ] Cidade da unidade do Burger King (está como Maringá)
- [ ] Tarifa média e R$/kWp usados nas propostas (simulador)
- [ ] Confirmar afirmações: visita técnica gratuita, instalação residencial em 1 a 3 dias, prazo total de 30 a 60 dias
- [ ] Nome de 2 logos de clientes: `cliente-r2c1.png` (alt provisório "Cliente BGE") e `cliente-r6c1.png` (alt "Pousada Fazenda Guarita" — conferir)
- [ ] Acesso ao DNS de bge.eng.br para a publicação
