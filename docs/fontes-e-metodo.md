# Fontes e método

## Fontes públicas (sem chave)

| Fonte | O que fornece | Acesso |
|---|---|---|
| **Compras.gov.br — Dados Abertos** (SIASG) | Catálogos CATMAT/CATSER, pesquisa de preços praticados, itens e resultados de contratações Lei 14.133, atas de registro de preços, contratos | API REST pública em dadosabertos.compras.gov.br, sem chave, com limite de chamadas por IP |
| **PNCP** — Portal Nacional de Contratações Públicas (Lei nº 14.133/2021) | Contratações de todas as esferas: itens, resultados/vencedores, atas, contratos | API pública de consulta em pncp.gov.br/api/consulta, sem cadastro nem chave, paginada |
| **dados.gov.br** | Catálogo nacional dos conjuntos acima, com metadados e licenças | Busca pública |

Base legal: Lei de Acesso à Informação (Lei nº 12.527/2011) e Política de
Dados Abertos do Poder Executivo federal (Decreto nº 8.777/2016): livre
utilização e cruzamento, creditando a fonte.

## Receita de coleta (snapshot datado)

1. Escolha um recorte declarado: itens de catálogo de alto volume, janela
   (ex.: 12 meses móveis), esfera/UF se houver.
2. Colete com educação: páginas limitadas, pausa entre chamadas,
   User-Agent identificado, cache local. Nunca contorne limite ou bloqueio.
3. Grave o snapshot com `fonte`, `janela` e `coletado_em` preenchidos —
   número sem procedência não entra no radar.
4. Normalize (`normalizar`) e analise (`analisar`). Guarde o snapshot
   junto do relatório: qualquer pessoa deve poder refazer o cálculo.

Nesta versão não há coletor automático: os endpoints de itens/preços das
duas APIs mudam de formato com alguma frequência, e um coletor errado em
silêncio é pior que nenhum coletor. O contrato estável é o snapshot.

## Método estatístico

- **Agrupamento:** (código de catálogo, unidade de medida). Descrição é
  exibida para conferência humana, mas não agrupa — texto livre varia.
- **Régua robusta:** mediana, p25, p75, p90, MAD e IQR. A média não é
  usada: um único preço extremo a arrastaria e esconderia o próprio sinal.
- **Preço acima:** razão ≥ 1,5× a mediana **e** (fora da cerca de Tukey
  p75 + 1,5×IQR **ou** z robusto de Iglewicz–Hoaglin > 3,5). As duas
  condições juntas reduzem alarme em item naturalmente disperso.
- **Preço abaixo:** razão ≤ 0,5× a mediana. Não é "bom negócio"
  automático: pode ser especificação inferior, erro de registro ou preço
  inexequível.
- **Dispersão alta:** IQR/mediana > 0,8 sinaliza o item, não uma compra:
  a régua única não se sustenta e o recorte precisa ser refinado
  (especificação, região, quantidade) antes de julgar qualquer preço.
- **Órgão acima:** mediana do órgão (3+ compras) ≥ 1,5× a mediana geral
  do item. Padrão sistemático merece olhar; compra isolada, nem sempre.
- **Amostra mínima:** 8 registros por item para qualquer sinal
  (configurável). Abaixo disso, só a distribuição é mostrada, marcada
  como amostra pequena.

Limiares são escolhas de triagem, não constantes da natureza: estão
expostos na CLI (`--min-amostra`, `--limiar-alto`) e devem ser declarados
junto de qualquer resultado publicado.

## O que o método não faz

Não ajusta por faixa de quantidade, não corrige inflação dentro da
janela, não lê especificação em texto livre e não estima "sobrepreço" em
reais. Cada uma dessas camadas pode vir depois, com método publicado —
nunca como ajuste silencioso.
