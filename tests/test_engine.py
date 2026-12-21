import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from precos_publicos_radar.cli import main  # noqa: E402
from precos_publicos_radar.engine import (  # noqa: E402
    analyze, distribution, normalize, normalize_all, quantile, robust_z)

ROOT = os.path.join(os.path.dirname(__file__), "..")


def rec(price, code="ITEM-1", unit="UNIDADE", org="11000000000100", uf="DF"):
    return {"codigo_item": code, "descricao_item": "item de teste",
            "tipo_catalogo": "CATMAT", "unidade_medida": unit,
            "preco_unitario": price, "quantidade": 100, "data": "2026-11-10",
            "orgao_cnpj": org, "orgao_nome": "Orgao Teste", "uf": uf,
            "fornecedor_cnpj": "71000000000100", "id_registro": "TESTE"}


def clean_group(n=12, base=100.0, **kw):
    return [rec(base + (i % 5) - 2, **kw) for i in range(n)]


class TestStats(unittest.TestCase):
    def test_quantile_interpolation(self):
        self.assertEqual(quantile([1, 2, 3, 4], 0.5), 2.5)
        self.assertEqual(quantile([10], 0.9), 10)

    def test_distribution_robust(self):
        d = distribution([10, 11, 12, 13, 1000])
        self.assertEqual(d["mediana"], 12)
        self.assertEqual(d["n"], 5)
        self.assertGreater(d["maximo"], 50 * d["mediana"])

    def test_robust_z(self):
        d = distribution([98, 99, 100, 101, 102, 100, 99, 101])
        self.assertGreater(robust_z(200, d), 3.5)
        self.assertIsNone(robust_z(200, distribution([100, 100, 100])))


class TestNormalize(unittest.TestCase):
    def test_aliases_and_personal_fields_dropped(self):
        raw = {"codigoCatmat": "123", "unidadeMedida": "unidade",
               "valorUnitarioHomologado": "10,50", "cnpjOrgao": "11.000.000/0001-00",
               "nomeServidor": "Pessoa Exemplo", "cpf": "00000000000"}
        out = normalize(raw)
        self.assertEqual(out["codigo_item"], "123")
        self.assertEqual(out["preco_unitario"], 10.50)
        self.assertEqual(out["orgao_cnpj"], "11000000000100")
        self.assertNotIn("nomeServidor", out)
        self.assertNotIn("cpf", out)

    def test_invalid_records_dropped(self):
        kept, dropped = normalize_all([
            rec(10), rec(0), rec(-5),
            {"codigo_item": "X", "preco_unitario": 10},  # sem unidade
            {"unidade_medida": "UN", "preco_unitario": 10},  # sem código
        ])
        self.assertEqual((len(kept), dropped), (1, 4))


class TestSignals(unittest.TestCase):
    def test_clean_group_no_signals(self):
        result = analyze(clean_group())
        self.assertEqual(result["sinais"], [])
        self.assertTrue(result["itens"][0]["amostra_suficiente"])

    def test_price_above_distribution(self):
        result = analyze(clean_group() + [rec(260)])
        rules = [s["regra"] for s in result["sinais"]]
        self.assertIn("preco-acima-da-distribuicao", rules)
        signal = result["sinais"][0]
        self.assertEqual(signal["severidade"], "alta")
        self.assertTrue(signal["explicacoes_legitimas_possiveis"])

    def test_price_below_distribution(self):
        result = analyze(clean_group() + [rec(30)])
        self.assertIn("preco-abaixo-da-distribuicao",
                      [s["regra"] for s in result["sinais"]])

    def test_small_sample_no_signals_but_distribution(self):
        result = analyze([rec(100), rec(100), rec(900)])
        self.assertEqual(result["sinais"], [])
        self.assertFalse(result["itens"][0]["amostra_suficiente"])
        self.assertEqual(result["itens"][0]["distribuicao"]["n"], 3)

    def test_units_not_mixed(self):
        records = clean_group(unit="UNIDADE") + clean_group(unit="CAIXA", base=1200)
        result = analyze(records)
        self.assertEqual(len(result["itens"]), 2)
        self.assertEqual(result["sinais"], [])

    def test_high_dispersion(self):
        records = [rec(p) for p in
                   [45, 55, 65, 150, 170, 190, 50, 160, 48, 175, 60, 155]]
        result = analyze(records)
        self.assertIn("dispersao-alta-do-item",
                      [s["regra"] for s in result["sinais"]])

    def test_org_above_median(self):
        records = clean_group(n=15) + [
            rec(175, org="99000000000100"), rec(180, org="99000000000100"),
            rec(170, org="99000000000100")]
        result = analyze(records)
        org_signals = [s for s in result["sinais"]
                       if s["regra"] == "orgao-acima-da-mediana"]
        self.assertEqual(len(org_signals), 1)
        self.assertEqual(org_signals[0]["evidencia"]["compras_do_orgao"], 3)

    def test_by_uf_median(self):
        records = clean_group(n=8, uf="DF") + clean_group(n=8, uf="SP", base=120)
        item = analyze(records)["itens"][0]
        self.assertEqual(set(item["por_uf"]), {"DF", "SP"})
        self.assertGreater(item["por_uf"]["SP"]["mediana"],
                           item["por_uf"]["DF"]["mediana"])


class TestExampleAndCli(unittest.TestCase):
    def test_example_snapshot(self):
        with open(os.path.join(ROOT, "examples", "snapshot-exemplo.json"),
                  encoding="utf-8") as f:
            snap = json.load(f)
        self.assertIn("SINTETICO", snap["fonte"])
        kept, dropped = normalize_all(snap["registros"])
        result = analyze(kept)
        self.assertEqual(dropped, 0)
        self.assertEqual(len(result["itens"]), 4)
        self.assertEqual({s["regra"] for s in result["sinais"]}, {
            "preco-acima-da-distribuicao", "preco-abaixo-da-distribuicao",
            "dispersao-alta-do-item", "orgao-acima-da-mediana"})

    def test_cli_json(self):
        import contextlib
        import io
        buf = io.StringIO()
        path = os.path.join(ROOT, "examples", "snapshot-exemplo.json")
        with contextlib.redirect_stdout(buf):
            code = main(["analisar", path, "--formato", "json"])
        self.assertEqual(code, 0)
        out = json.loads(buf.getvalue())
        self.assertEqual(out["total"], 67)
        self.assertTrue(out["sinais"])


if __name__ == "__main__":
    unittest.main()
