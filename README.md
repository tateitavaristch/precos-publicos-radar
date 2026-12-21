# precos-publicos-radar

**Preços Públicos Radar — radar de preços praticados em compras públicas.**
Para cada item de catálogo (CATMAT/CATSER), mostra a distribuição dos
preços que o poder público realmente pagou — mediana, quartis, dispersão,
recortes por UF e por órgão — e sinaliza compras com preço fora da curva
comparável. Cada sinal sai com evidência e **explicações legítimas
possíveis**: a saída é uma **fila de revisão humana**, nunca uma acusação
nem um número único de "sobrepreço".

> **English summary:** Public-price radar for Brazilian government
> purchases. From procurement-item snapshots compatible with PNCP /
> Compras.gov.br open data (public, no API key), it computes robust price
> distributions per catalog item (CATMAT/CATSER + unit of measure) —
> median, quartiles, MAD, dispersion, breakdowns by state and agency —
> and emits explainable signals for prices far from the comparable
> distribution, each with evidence and plausible legitimate explanations.
> Human review only, no verdicts, legal entities and public bodies only,
> no personal data. Standard-library Python, offline example included.
> MIT license.

## O contexto: o preço de referência existe, mas está espalhado

Toda compra pública brasileira nasce de uma pesquisa de preços, e desde a
Lei nº 14.133/2021 as contratações são publicadas no **PNCP** (Portal
Nacional de Contratações Públicas), enquanto o **Compras.gov.br Dados
Abertos** expõe catálogos CATMAT/CATSER, preços praticados, atas de
registro de preços e itens homologados — APIs públicas, sem chave. Ou
seja: o que cada órgão pagou pelo mesmo item de catálogo é dado aberto.

O problema é de leitura, não de acesso. Preço praticado é dado ruidoso:
quantidade, logística regional, urgência, especificação e serviços
embutidos movem o preço sem que nada esteja errado — e um código de
catálogo genérico pode reunir produtos bem diferentes. Comparar com a
média ingênua, ou apontar "sobrepreço" a partir de um único número,
produz falso alarme e injustiça. O que falta é a distribuição comparável,
com estatística robusta e ressalvas explícitas: é isso que este radar
entrega, para quem pesquisa preço, audita ou escreve sobre dinheiro
público.

É o método do **GovHub** (Ipea + UnB) em miniatura, do lado de fora:
snapshot datado com fonte e janela declaradas (bronze), normalização com
chaves conformadas — código de catálogo, unidade, CNPJ de órgão e
fornecedor (prata) — e distribuições com fila de sinais (ouro). Só o que
qualquer cidadão acessa; nenhum dado pessoal.

## O que a ferramenta faz

1. **Normaliza** registros de itens (nomes canônicos ou apelidos frequentes
   das bases públicas, como `valorUnitarioHomologado`), descartando
   qualquer campo fora do esquema e registros sem código, unidade ou
   preço positivo — sem os três, não há comparação honesta.
2. **Agrupa só comparável com comparável:** código de catálogo **e**
   unidade de medida. Resma não se mistura com caixa; mês de serviço não
   se mistura com hora.
3. **Calcula a distribuição robusta** por item: n, mínimo, p25, mediana,
   p75, p90, máximo, MAD, IQR e dispersão (IQR/mediana), com mediana por
   UF. Mediana e quartis, não média: um preço extremo não arrasta a régua.
4. **Emite 4 sinais explicáveis**, só com amostra mínima (padrão: 8
   registros do item; abaixo disso, mostra a distribuição e cala):

| Sinal | Padrão sinalizado |
|---|---|
| `preco-acima-da-distribuicao` | preço ≥ 1,5× a mediana e fora da cerca de Tukey (p75 + 1,5×IQR) ou com z robusto > 3,5 |
| `preco-abaixo-da-distribuicao` | preço ≤ 0,5× a mediana (especificação diversa, escala — ou preço inexequível a conferir) |
| `dispersao-alta-do-item` | IQR/mediana > 0,8: o próprio item é heterogêneo demais para uma régua única |
| `orgao-acima-da-mediana` | órgão com 3+ compras do item e mediana própria ≥ 1,5× a mediana geral |

Cada sinal traz o registro (preço, quantidade, órgão, UF, data, id para
abrir a fonte), a distribuição de comparação, a razão sobre a mediana e
as explicações legítimas possíveis — especificação superior, quantidade
pequena, logística regional, urgência, serviços embutidos, erro de
registro. Quem conclui é o humano.

## Glossário curto

- **PNCP** — Portal Nacional de Contratações Públicas (Lei 14.133/2021):
  onde editais, resultados, atas e contratos são publicados.
- **CATMAT / CATSER** — catálogos federais de materiais e de serviços do
  Compras.gov.br; o código é a chave que torna preços comparáveis.
- **Preço praticado** — preço efetivamente homologado/contratado, não o
  estimado no edital.
- **Ata de registro de preços** — registro de preços de fornecedores para
  compras futuras; fonte rica de preços comparáveis.
- **Mediana / quartis (p25, p75) / p90** — posição central e faixas da
  distribuição; resistem a valores extremos, ao contrário da média.
- **MAD** — desvio absoluto mediano; base do z robusto de
  Iglewicz–Hoaglin para medir distância da mediana sem inflar com outliers.
- **IQR** — intervalo interquartil (p75 − p25); IQR/mediana mede dispersão
  relativa do item.
- **Medallion** — bronze (coleta crua datada), prata (normalizado), ouro
  (produto); método do GovHub aplicado aqui em miniatura.

## Exemplo (sintético, declarado)

`examples/snapshot-exemplo.json` é **sintético**: 67 registros gerados
para exemplo e testes, com estrutura compatível com PNCP/Compras.gov.br,
janela declarada de novembro de 2026, CNPJs fictícios e outliers plantados
e declarados no próprio arquivo. Nenhum registro real.

```
PYTHONPATH=src python -m precos_publicos_radar analisar examples/snapshot-exemplo.json
```

Resultado: **67 registros, 4 itens, 11 sinais** — o outlier plantado a
2,61× a mediana, o órgão fictício sistematicamente acima da mediana, o
serviço com dispersão alta (IQR/mediana ≈ 1,01) e preços abaixo da
distribuição; o item com só 6 registros mostra a distribuição sem gerar
sinal, como deve ser. A saída completa está em
[`examples/radar-exemplo.md`](examples/radar-exemplo.md).

## Como rodar

Requer Python 3.10+, **sem dependências** (só biblioteca padrão), offline.

```
# analisar um snapshot (Markdown ou JSON)
PYTHONPATH=src python -m precos_publicos_radar analisar snapshot.json
PYTHONPATH=src python -m precos_publicos_radar analisar snapshot.json --formato json
PYTHONPATH=src python -m precos_publicos_radar analisar snapshot.json --item CODIGO --min-amostra 12 --limiar-alto 2.0

# normalizar registros brutos exportados das bases públicas
PYTHONPATH=src python -m precos_publicos_radar normalizar bruto.json --saida snapshot.json --fonte "PNCP/Compras.gov.br Dados Abertos, coleta de AAAA-MM-DD"
```

Formato do snapshot: objeto com `fonte`, `janela`, `coletado_em` e
`registros` (cada um com `codigo_item`, `unidade_medida`,
`preco_unitario` e, quando houver, `descricao_item`, `quantidade`,
`data`, `orgao_cnpj`, `orgao_nome`, `uf`, `fornecedor_cnpj`,
`id_registro`). Fontes reais e receita de coleta em
[`docs/fontes-e-metodo.md`](docs/fontes-e-metodo.md).

## Testes

```
python -m unittest discover -s tests -v
```

15 testes sobre casos sintéticos e o snapshot de exemplo — estatística
robusta, normalização que descarta campos fora do esquema (inclusive
dados pessoais), um caso por sinal, amostra pequena sem sinal, unidades
que não se misturam e a CLI — sem rede.

## Limites declarados

- **Sinal não é acusação, e não há número de "sobrepreço".** Falso
  positivo é esperado: especificação, quantidade, logística, urgência e
  serviços embutidos explicam boa parte dos preços fora da curva. Cada
  sinal lista essas explicações; a conclusão exige ler o registro
  original, o edital e a ata.
- **Mesmo código ≠ mesmo produto.** CATMAT/CATSER genérico reúne
  especificações diferentes; o sinal de dispersão alta existe justamente
  para avisar quando a régua única não se sustenta. Confira sempre a
  descrição do item.
- **Amostra e janela mandam.** Sem amostra mínima não há sinal; recorte
  parcial (uma UF, um mês, uma modalidade) enviesa a distribuição.
  Declare fonte, janela e data de coleta em todo snapshot.
- **Preço sem contexto de quantidade é meia informação.** O relatório
  mostra a quantidade do registro sinalizado, mas não ajusta a régua por
  faixa de quantidade nesta versão.
- **Erro da fonte vira sinal.** Unidade trocada ou valor digitado errado
  na origem aparece como preço fora da curva — é também um uso legítimo:
  fila de qualidade do registro.
- **Sem coleta automática nesta versão.** O radar analisa snapshots; a
  receita de coleta nas APIs públicas (sem chave, coleta educada) está em
  `docs/fontes-e-metodo.md`. Nada aqui contorna limite de API.
- Só pessoas jurídicas e órgãos (CNPJ) e agregados; nenhum dado pessoal
  é coletado, guardado ou exibido — a normalização descarta campos fora
  do esquema.

## Licença

MIT. Dados: bases abertas federais (Lei de Acesso à Informação e Política
de Dados Abertos), com crédito às fontes em cada snapshot.
