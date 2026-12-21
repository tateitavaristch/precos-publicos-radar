"""Relatório Markdown: distribuições por item e fila de revisão humana."""


def _brl(value):
    if value is None:
        return "—"
    return "R$ " + f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def render(result, total, dropped, meta=""):
    lines = ["# Radar de preços públicos — fila de revisão humana", ""]
    if meta:
        lines += [meta, ""]
    lines += [
        f"Registros analisados: **{total}**"
        + (f" ({dropped} descartados na normalização: sem código, unidade "
           "ou preço positivo)" if dropped else "")
        + f" · itens de catálogo: **{len(result['itens'])}**"
        f" · sinais: **{len(result['sinais'])}**",
        "",
        "> Sinal não é acusação. Cada sinal pede leitura do registro "
        "original e traz explicações legítimas possíveis.",
        "",
        "## Distribuição de preços por item",
        "",
        "| Item | Unidade | n | Mínimo | p25 | Mediana | p75 | p90 | Máximo | Dispersão (IQR/mediana) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for item in result["itens"]:
        d = item["distribuicao"]
        label = item["codigo_item"]
        if item["descricao_item"]:
            label += f" — {item['descricao_item']}"
        if not item["amostra_suficiente"]:
            label += " (amostra pequena: sem sinais)"
        lines.append(
            f"| {label} | {item['unidade_medida']} | {d['n']} | "
            f"{_brl(d['minimo'])} | {_brl(d['p25'])} | {_brl(d['mediana'])} | "
            f"{_brl(d['p75'])} | {_brl(d['p90'])} | {_brl(d['maximo'])} | "
            f"{d['dispersao_iqr_sobre_mediana']} |")
        if item["por_uf"]:
            ufs = ", ".join(f"{uf}: n={v['n']}, mediana {_brl(v['mediana'])}"
                            for uf, v in item["por_uf"].items())
            lines.append(f"| ↳ por UF | {ufs} | | | | | | | | |")
    lines += ["", "## Sinais para revisão humana", ""]
    if not result["sinais"]:
        lines.append("Nenhum sinal neste recorte. Isso não prova ausência "
                     "de problema: depende da janela, da amostra e dos limiares.")
    for i, s in enumerate(result["sinais"], 1):
        lines += [f"### {i}. [{s['severidade']}] {s['titulo']}",
                  f"- Regra: `{s['regra']}`"]
        ev = s["evidencia"]
        rec = ev.get("registro")
        if rec:
            lines.append(
                f"- Registro: preço {_brl(rec['preco_unitario'])}"
                + (f", quantidade {rec['quantidade']:g}" if rec["quantidade"] else "")
                + (f", órgão {rec['orgao_nome'] or rec['orgao_cnpj'] or '—'}"
                   f" ({rec['orgao_cnpj'] or 'CNPJ não informado'})")
                + (f", UF {rec['uf']}" if rec["uf"] else "")
                + (f", data {rec['data']}" if rec["data"] else "")
                + (f", id {rec['id_registro']}" if rec["id_registro"] else ""))
            d = ev["distribuicao"]
            lines.append(
                f"- Comparação: mediana {_brl(d['mediana'])}, p75 {_brl(d['p75'])}, "
                f"n={d['n']}, razão {ev['razao_sobre_mediana']}x"
                + (f", z robusto {ev['z_robusto']}" if ev.get("z_robusto") is not None else ""))
        elif "orgao_cnpj" in ev:
            d = ev["distribuicao"]
            lines.append(
                f"- Órgão {ev['orgao_nome'] or ''} ({ev['orgao_cnpj']}): "
                f"{ev['compras_do_orgao']} compras, mediana do órgão "
                f"{_brl(ev['mediana_do_orgao'])} contra {_brl(d['mediana'])} "
                f"do item (n={d['n']}), razão {ev['razao_sobre_mediana']}x")
        else:
            d = ev["distribuicao"]
            lines.append(
                f"- Distribuição: mediana {_brl(d['mediana'])}, IQR {_brl(d['iqr'])}, "
                f"dispersão {d['dispersao_iqr_sobre_mediana']}, n={d['n']}")
        lines.append("- Explicações legítimas possíveis: "
                     + "; ".join(s["explicacoes_legitimas_possiveis"]) + ".")
        lines.append(f"- Ação: {s['acao']}.")
        lines.append("")
    return "\n".join(lines)
