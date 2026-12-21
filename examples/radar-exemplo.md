# Radar de preços públicos — fila de revisão humana

Fonte: SINTETICO - gerado para exemplo e testes, estrutura compativel com PNCP/Compras.gov.br Dados Abertos; nenhum registro real, CNPJs ficticios · janela ['2026-11-01', '2026-11-30'] · coletado em 2026-12-21.

Registros analisados: **67** · itens de catálogo: **4** · sinais: **11**

> Sinal não é acusação. Cada sinal pede leitura do registro original e traz explicações legítimas possíveis.

## Distribuição de preços por item

| Item | Unidade | n | Mínimo | p25 | Mediana | p75 | p90 | Máximo | Dispersão (IQR/mediana) |
|---|---|---|---|---|---|---|---|---|---|
| EXEMPLO-CATMAT-001 — Papel A4 75g (item sintetico de exemplo) | RESMA | 23 | R$ 21,08 | R$ 23,49 | R$ 23,74 | R$ 25,77 | R$ 26,97 | R$ 61,90 | 0.0958 |
| ↳ por UF | BA: n=3, mediana R$ 23,59, DF: n=5, mediana R$ 24,28, MG: n=4, mediana R$ 23,61, RJ: n=4, mediana R$ 25,11, RS: n=3, mediana R$ 24,49, SP: n=4, mediana R$ 23,00 | | | | | | | | |
| EXEMPLO-CATMAT-002 — Cartucho de toner (item sintetico de exemplo) | UNIDADE | 22 | R$ 62,00 | R$ 167,49 | R$ 179,57 | R$ 193,63 | R$ 289,72 | R$ 325,00 | 0.1456 |
| ↳ por UF | AM: n=3, mediana R$ 310,00, BA: n=3, mediana R$ 194,19, DF: n=3, mediana R$ 175,53, MG: n=3, mediana R$ 186,39, RJ: n=3, mediana R$ 171,54, RS: n=3, mediana R$ 173,02, SP: n=4, mediana R$ 170,71 | | | | | | | | |
| EXEMPLO-CATMAT-004 — Cadeira de escritorio (item sintetico de exemplo) (amostra pequena: sem sinais) | UNIDADE | 6 | R$ 495,12 | R$ 580,09 | R$ 652,46 | R$ 683,33 | R$ 693,72 | R$ 694,87 | 0.1582 |
| ↳ por UF | BA: n=1, mediana R$ 655,63, DF: n=1, mediana R$ 557,02, MG: n=1, mediana R$ 649,28, RJ: n=1, mediana R$ 692,56, RS: n=1, mediana R$ 495,12, SP: n=1, mediana R$ 694,87 | | | | | | | | |
| EXEMPLO-CATSER-003 — Limpeza predial mensal (servico sintetico de exemplo) | MES | 16 | R$ 3.825,00 | R$ 4.568,75 | R$ 9.137,50 | R$ 13.812,50 | R$ 15.300,00 | R$ 16.150,00 | 1.0116 |
| ↳ por UF | BA: n=2, mediana R$ 9.987,50, DF: n=3, mediana R$ 4.250,00, MG: n=3, mediana R$ 12.750,00, RJ: n=3, mediana R$ 4.250,00, RS: n=2, mediana R$ 14.450,00, SP: n=3, mediana R$ 13.600,00 | | | | | | | | |

## Sinais para revisão humana

### 1. [alta] Preço 2.61x a mediana do item EXEMPLO-CATMAT-001 (RESMA)
- Regra: `preco-acima-da-distribuicao`
- Registro: preço R$ 61,90, quantidade 10, órgão Orgao Exemplo Alfa (11000000000100), UF DF, data 2026-11-20, id SINTETICO-OUTLIER-ALTO
- Comparação: mediana R$ 23,74, p75 R$ 25,77, n=23, razão 2.607x, z robusto 21.27
- Explicações legítimas possíveis: especificação superior ou acessórios incluídos apesar do mesmo código de catálogo; quantidade pequena, sem ganho de escala; logística regional ou entrega em local remoto; urgência da compra ou prazo curto de entrega; garantia, instalação, treinamento ou serviços embutidos no preço; erro de registro na fonte (unidade, quantidade ou valor).
- Ação: revisão humana do registro original; sinal não é acusação.

### 2. [media] Item EXEMPLO-CATSER-003 (MES) com dispersão alta de preços
- Regra: `dispersao-alta-do-item`
- Distribuição: mediana R$ 9.137,50, IQR R$ 9.243,75, dispersão 1.0116, n=16
- Explicações legítimas possíveis: código de catálogo genérico reunindo especificações diferentes; unidades de medida ou embalagens inconsistentes entre registros; diferenças regionais e de quantidade entre as compras; mudança de preço ao longo da janela analisada.
- Ação: revisão humana do registro original; sinal não é acusação.

### 3. [media] Órgão 99000000000100 com mediana 1.73x a do item EXEMPLO-CATMAT-002
- Regra: `orgao-acima-da-mediana`
- Órgão Orgao Exemplo Omega (99000000000100): 3 compras, mediana do órgão R$ 310,00 contra R$ 179,57 do item (n=22), razão 1.726x
- Explicações legítimas possíveis: perfil de compra do órgão (quantidades menores, urgências, região); especificações sistematicamente superiores; amostra pequena ou janela curta para o órgão; serviços embutidos recorrentes nas compras do órgão.
- Ação: revisão humana do registro original; sinal não é acusação.

### 4. [media] Preço 1.66x a mediana do item EXEMPLO-CATMAT-002 (UNIDADE)
- Regra: `preco-acima-da-distribuicao`
- Registro: preço R$ 298,00, quantidade 20, órgão Orgao Exemplo Omega (99000000000100), UF AM, data 2026-11-24, id SINTETICO-ORGAO-ALTO-3
- Comparação: mediana R$ 179,57, p75 R$ 193,63, n=22, razão 1.66x, z robusto 5.95
- Explicações legítimas possíveis: especificação superior ou acessórios incluídos apesar do mesmo código de catálogo; quantidade pequena, sem ganho de escala; logística regional ou entrega em local remoto; urgência da compra ou prazo curto de entrega; garantia, instalação, treinamento ou serviços embutidos no preço; erro de registro na fonte (unidade, quantidade ou valor).
- Ação: revisão humana do registro original; sinal não é acusação.

### 5. [media] Preço 1.73x a mediana do item EXEMPLO-CATMAT-002 (UNIDADE)
- Regra: `preco-acima-da-distribuicao`
- Registro: preço R$ 310,00, quantidade 20, órgão Orgao Exemplo Omega (99000000000100), UF AM, data 2026-11-22, id SINTETICO-ORGAO-ALTO-1
- Comparação: mediana R$ 179,57, p75 R$ 193,63, n=22, razão 1.726x, z robusto 6.55
- Explicações legítimas possíveis: especificação superior ou acessórios incluídos apesar do mesmo código de catálogo; quantidade pequena, sem ganho de escala; logística regional ou entrega em local remoto; urgência da compra ou prazo curto de entrega; garantia, instalação, treinamento ou serviços embutidos no preço; erro de registro na fonte (unidade, quantidade ou valor).
- Ação: revisão humana do registro original; sinal não é acusação.

### 6. [media] Preço 1.81x a mediana do item EXEMPLO-CATMAT-002 (UNIDADE)
- Regra: `preco-acima-da-distribuicao`
- Registro: preço R$ 325,00, quantidade 20, órgão Orgao Exemplo Omega (99000000000100), UF AM, data 2026-11-23, id SINTETICO-ORGAO-ALTO-2
- Comparação: mediana R$ 179,57, p75 R$ 193,63, n=22, razão 1.81x, z robusto 7.31
- Explicações legítimas possíveis: especificação superior ou acessórios incluídos apesar do mesmo código de catálogo; quantidade pequena, sem ganho de escala; logística regional ou entrega em local remoto; urgência da compra ou prazo curto de entrega; garantia, instalação, treinamento ou serviços embutidos no preço; erro de registro na fonte (unidade, quantidade ou valor).
- Ação: revisão humana do registro original; sinal não é acusação.

### 7. [baixa] Preço 0.35x a mediana do item EXEMPLO-CATMAT-002 (UNIDADE)
- Regra: `preco-abaixo-da-distribuicao`
- Registro: preço R$ 62,00, quantidade 500, órgão Orgao Exemplo Beta (22000000000100), UF SP, data 2026-11-21, id SINTETICO-OUTLIER-BAIXO
- Comparação: mediana R$ 179,57, p75 R$ 193,63, n=22, razão 0.345x, z robusto -5.91
- Explicações legítimas possíveis: especificação inferior apesar do mesmo código de catálogo; quantidade muito grande, com ganho de escala; saldo de estoque, promoção ou estratégia comercial do fornecedor; erro de registro na fonte (unidade, quantidade ou valor); preço inexequível que merece conferência da entrega.
- Ação: revisão humana do registro original; sinal não é acusação.

### 8. [baixa] Preço 0.42x a mediana do item EXEMPLO-CATSER-003 (MES)
- Regra: `preco-abaixo-da-distribuicao`
- Registro: preço R$ 3.825,00, quantidade 10, órgão Orgao Exemplo Alfa (11000000000100), UF DF, data 2026-11-01, id SINTETICO-0041
- Comparação: mediana R$ 9.137,50, p75 R$ 13.812,50, n=16, razão 0.419x, z robusto -0.77
- Explicações legítimas possíveis: especificação inferior apesar do mesmo código de catálogo; quantidade muito grande, com ganho de escala; saldo de estoque, promoção ou estratégia comercial do fornecedor; erro de registro na fonte (unidade, quantidade ou valor); preço inexequível que merece conferência da entrega.
- Ação: revisão humana do registro original; sinal não é acusação.

### 9. [baixa] Preço 0.42x a mediana do item EXEMPLO-CATSER-003 (MES)
- Regra: `preco-abaixo-da-distribuicao`
- Registro: preço R$ 3.825,00, quantidade 50, órgão Orgao Exemplo Gama (33000000000100), UF RJ, data 2026-11-09, id SINTETICO-0049
- Comparação: mediana R$ 9.137,50, p75 R$ 13.812,50, n=16, razão 0.419x, z robusto -0.77
- Explicações legítimas possíveis: especificação inferior apesar do mesmo código de catálogo; quantidade muito grande, com ganho de escala; saldo de estoque, promoção ou estratégia comercial do fornecedor; erro de registro na fonte (unidade, quantidade ou valor); preço inexequível que merece conferência da entrega.
- Ação: revisão humana do registro original; sinal não é acusação.

### 10. [baixa] Preço 0.47x a mediana do item EXEMPLO-CATSER-003 (MES)
- Regra: `preco-abaixo-da-distribuicao`
- Registro: preço R$ 4.250,00, quantidade 200, órgão Orgao Exemplo Alfa (11000000000100), UF DF, data 2026-11-07, id SINTETICO-0047
- Comparação: mediana R$ 9.137,50, p75 R$ 13.812,50, n=16, razão 0.465x, z robusto -0.71
- Explicações legítimas possíveis: especificação inferior apesar do mesmo código de catálogo; quantidade muito grande, com ganho de escala; saldo de estoque, promoção ou estratégia comercial do fornecedor; erro de registro na fonte (unidade, quantidade ou valor); preço inexequível que merece conferência da entrega.
- Ação: revisão humana do registro original; sinal não é acusação.

### 11. [baixa] Preço 0.47x a mediana do item EXEMPLO-CATSER-003 (MES)
- Regra: `preco-abaixo-da-distribuicao`
- Registro: preço R$ 4.250,00, quantidade 100, órgão Orgao Exemplo Gama (33000000000100), UF RJ, data 2026-11-15, id SINTETICO-0055
- Comparação: mediana R$ 9.137,50, p75 R$ 13.812,50, n=16, razão 0.465x, z robusto -0.71
- Explicações legítimas possíveis: especificação inferior apesar do mesmo código de catálogo; quantidade muito grande, com ganho de escala; saldo de estoque, promoção ou estratégia comercial do fornecedor; erro de registro na fonte (unidade, quantidade ou valor); preço inexequível que merece conferência da entrega.
- Ação: revisão humana do registro original; sinal não é acusação.

