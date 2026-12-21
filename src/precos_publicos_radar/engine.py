"""Radar de preços praticados: estatística robusta e sinais explicáveis.

Entrada: snapshot de itens de contratações públicas (estrutura compatível
com PNCP / Compras.gov.br Dados Abertos). Saída: distribuições por item de
catálogo (CATMAT/CATSER + unidade de medida) e uma fila de sinais para
revisão humana. Sinal não é acusação: cada um carrega evidência e
explicações legítimas possíveis.

Só pessoas jurídicas e órgãos (CNPJ) e agregados. A normalização descarta
qualquer campo fora do esquema, inclusive eventuais dados pessoais.
"""
from __future__ import annotations

import math
import re
import statistics
from collections import defaultdict

# Campos aceitos do registro bruto (nomes canônicos e apelidos frequentes
# nas bases públicas). Tudo o que não está aqui é descartado.
ALIASES = {
    "codigo_item": ("codigo_item", "codigoItemCatalogo", "codigo_catmat_catser",
                    "codigoCatmat", "codigoCatser", "idItemCatalogo"),
    "descricao_item": ("descricao_item", "descricaoItem", "descricao"),
    "tipo_catalogo": ("tipo_catalogo", "tipoCatalogo", "catalogo"),
    "unidade_medida": ("unidade_medida", "unidadeMedida", "unidade"),
    "preco_unitario": ("preco_unitario", "valorUnitarioHomologado",
                       "valor_unitario", "precoPraticado", "valorUnitario"),
    "quantidade": ("quantidade", "quantidadeHomologada", "qtd"),
    "data": ("data", "dataHomologacao", "dataPublicacaoPncp", "dataCompra"),
    "orgao_cnpj": ("orgao_cnpj", "cnpjOrgao", "orgaoEntidadeCnpj"),
    "orgao_nome": ("orgao_nome", "nomeOrgao", "orgaoEntidadeRazaoSocial"),
    "uf": ("uf", "ufOrgao", "siglaUf"),
    "fornecedor_cnpj": ("fornecedor_cnpj", "cnpjFornecedor", "niFornecedor"),
    "id_registro": ("id_registro", "numeroControlePNCP", "numero_controle_pncp",
                    "idCompraItem"),
}

EXPLICACOES = {
    "preco-acima-da-distribuicao": [
        "especificação superior ou acessórios incluídos apesar do mesmo código de catálogo",
        "quantidade pequena, sem ganho de escala",
        "logística regional ou entrega em local remoto",
        "urgência da compra ou prazo curto de entrega",
        "garantia, instalação, treinamento ou serviços embutidos no preço",
        "erro de registro na fonte (unidade, quantidade ou valor)",
    ],
    "preco-abaixo-da-distribuicao": [
        "especificação inferior apesar do mesmo código de catálogo",
        "quantidade muito grande, com ganho de escala",
        "saldo de estoque, promoção ou estratégia comercial do fornecedor",
        "erro de registro na fonte (unidade, quantidade ou valor)",
        "preço inexequível que merece conferência da entrega",
    ],
    "dispersao-alta-do-item": [
        "código de catálogo genérico reunindo especificações diferentes",
        "unidades de medida ou embalagens inconsistentes entre registros",
        "diferenças regionais e de quantidade entre as compras",
        "mudança de preço ao longo da janela analisada",
    ],
    "orgao-acima-da-mediana": [
        "perfil de compra do órgão (quantidades menores, urgências, região)",
        "especificações sistematicamente superiores",
        "amostra pequena ou janela curta para o órgão",
        "serviços embutidos recorrentes nas compras do órgão",
    ],
}


def _pick(raw, names):
    for name in names:
        if raw.get(name) not in (None, ""):
            return raw[name]
    return None


def _cnpj(value):
    digits = re.sub(r"\D", "", str(value or ""))
    return digits if len(digits) == 14 else None


def _float(value):
    try:
        return float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        return None


def normalize(raw):
    """Registro bruto -> registro conformado, ou None se inutilizável.

    Exige código de item, unidade de medida e preço unitário positivo:
    sem os três, não há comparação honesta possível.
    """
    rec = {field: _pick(raw, names) for field, names in ALIASES.items()}
    price = _float(rec["preco_unitario"])
    if not rec["codigo_item"] or not rec["unidade_medida"] or not price or price <= 0:
        return None
    qty = _float(rec["quantidade"])
    return {
        "codigo_item": str(rec["codigo_item"]).strip(),
        "descricao_item": str(rec["descricao_item"] or "").strip(),
        "tipo_catalogo": str(rec["tipo_catalogo"] or "").strip().upper() or None,
        "unidade_medida": str(rec["unidade_medida"]).strip().upper(),
        "preco_unitario": round(price, 4),
        "quantidade": qty if qty and qty > 0 else None,
        "data": str(rec["data"] or "")[:10] or None,
        "orgao_cnpj": _cnpj(rec["orgao_cnpj"]),
        "orgao_nome": str(rec["orgao_nome"] or "").strip() or None,
        "uf": str(rec["uf"] or "").strip().upper()[:2] or None,
        "fornecedor_cnpj": _cnpj(rec["fornecedor_cnpj"]),
        "id_registro": str(rec["id_registro"] or "").strip() or None,
    }


def normalize_all(raw_records):
    kept, dropped = [], 0
    for raw in raw_records:
        rec = normalize(raw)
        if rec is None:
            dropped += 1
        else:
            kept.append(rec)
    return kept, dropped


def quantile(sorted_values, q):
    """Quantil por interpolação linear (método usual de planilhas)."""
    if not sorted_values:
        return None
    if len(sorted_values) == 1:
        return sorted_values[0]
    pos = q * (len(sorted_values) - 1)
    lo, hi = math.floor(pos), math.ceil(pos)
    if lo == hi:
        return sorted_values[int(pos)]
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (pos - lo)


def distribution(prices):
    """Distribuição robusta: mediana, quartis, MAD — sem média ingênua."""
    values = sorted(prices)
    med = statistics.median(values)
    mad = statistics.median([abs(v - med) for v in values])
    p25, p75 = quantile(values, 0.25), quantile(values, 0.75)
    return {
        "n": len(values),
        "minimo": round(values[0], 4),
        "p25": round(p25, 4),
        "mediana": round(med, 4),
        "p75": round(p75, 4),
        "p90": round(quantile(values, 0.90), 4),
        "maximo": round(values[-1], 4),
        "mad": round(mad, 4),
        "iqr": round(p75 - p25, 4),
        "dispersao_iqr_sobre_mediana": round((p75 - p25) / med, 4) if med else None,
    }


def robust_z(price, dist):
    """Z robusto (Iglewicz-Hoaglin): 0,6745 * (x - mediana) / MAD."""
    if not dist["mad"]:
        return None
    return round(0.6745 * (price - dist["mediana"]) / dist["mad"], 2)


def group_items(records):
    """Agrupa por (código de catálogo, unidade): só compara comparável."""
    groups = defaultdict(list)
    for rec in records:
        groups[(rec["codigo_item"], rec["unidade_medida"])].append(rec)
    return groups


def _signal(rule, severity, title, evidence):
    return {
        "regra": rule,
        "severidade": severity,
        "titulo": title,
        "evidencia": evidence,
        "explicacoes_legitimas_possiveis": EXPLICACOES[rule],
        "acao": "revisão humana do registro original; sinal não é acusação",
    }


def analyze(records, min_sample=8, high_ratio=1.5, low_ratio=0.5):
    """Distribuições por item + fila de sinais ordenada por severidade."""
    items, signals = [], []
    for (code, unit), group in sorted(group_items(records).items()):
        prices = [r["preco_unitario"] for r in group]
        dist = distribution(prices)
        desc = next((r["descricao_item"] for r in group if r["descricao_item"]), "")
        by_uf = {}
        for uf in sorted({r["uf"] for r in group if r["uf"]}):
            uf_prices = [r["preco_unitario"] for r in group if r["uf"] == uf]
            by_uf[uf] = {"n": len(uf_prices),
                         "mediana": round(statistics.median(uf_prices), 4)}
        item = {
            "codigo_item": code,
            "descricao_item": desc,
            "tipo_catalogo": next((r["tipo_catalogo"] for r in group
                                   if r["tipo_catalogo"]), None),
            "unidade_medida": unit,
            "distribuicao": dist,
            "por_uf": by_uf,
            "amostra_suficiente": dist["n"] >= min_sample,
        }
        items.append(item)
        if dist["n"] < min_sample:
            continue  # amostra pequena: distribuição sim, sinal não

        if dist["dispersao_iqr_sobre_mediana"] and \
                dist["dispersao_iqr_sobre_mediana"] > 0.8:
            signals.append(_signal(
                "dispersao-alta-do-item", "media",
                f"Item {code} ({unit}) com dispersão alta de preços",
                {"codigo_item": code, "unidade_medida": unit,
                 "distribuicao": dist}))

        fence = dist["p75"] + 1.5 * dist["iqr"]
        for rec in group:
            ratio = rec["preco_unitario"] / dist["mediana"]
            z = robust_z(rec["preco_unitario"], dist)
            if ratio >= high_ratio and (rec["preco_unitario"] > fence
                                        or (z is not None and z > 3.5)):
                signals.append(_signal(
                    "preco-acima-da-distribuicao",
                    "alta" if ratio >= 2 else "media",
                    f"Preço {ratio:.2f}x a mediana do item {code} ({unit})",
                    {"registro": rec, "distribuicao": dist,
                     "razao_sobre_mediana": round(ratio, 3), "z_robusto": z}))
            elif ratio <= low_ratio:
                signals.append(_signal(
                    "preco-abaixo-da-distribuicao", "baixa",
                    f"Preço {ratio:.2f}x a mediana do item {code} ({unit})",
                    {"registro": rec, "distribuicao": dist,
                     "razao_sobre_mediana": round(ratio, 3), "z_robusto": z}))

        by_org = defaultdict(list)
        for rec in group:
            if rec["orgao_cnpj"]:
                by_org[rec["orgao_cnpj"]].append(rec)
        for cnpj, org_group in sorted(by_org.items()):
            if len(org_group) < 3:
                continue
            org_med = statistics.median(r["preco_unitario"] for r in org_group)
            ratio = org_med / dist["mediana"]
            if ratio >= high_ratio:
                signals.append(_signal(
                    "orgao-acima-da-mediana",
                    "alta" if ratio >= 2 else "media",
                    f"Órgão {cnpj} com mediana {ratio:.2f}x a do item {code}",
                    {"orgao_cnpj": cnpj,
                     "orgao_nome": org_group[0]["orgao_nome"],
                     "compras_do_orgao": len(org_group),
                     "mediana_do_orgao": round(org_med, 4),
                     "distribuicao": dist,
                     "razao_sobre_mediana": round(ratio, 3)}))

    order = {"alta": 0, "media": 1, "baixa": 2}
    signals.sort(key=lambda s: (order[s["severidade"]], s["regra"], s["titulo"]))
    return {"itens": items, "sinais": signals}
