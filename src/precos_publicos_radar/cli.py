"""CLI: analisar snapshot e normalizar registros brutos (offline)."""
import argparse
import json
import sys

from .engine import analyze, normalize_all
from .report import render


def _load(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {"registros": data}
    return data


def main(argv=None):
    p = argparse.ArgumentParser(prog="precos-publicos-radar")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("analisar", help="distribuições por item + fila de sinais")
    a.add_argument("snapshot")
    a.add_argument("--formato", choices=["md", "json"], default="md")
    a.add_argument("--item", help="filtra por código de catálogo")
    a.add_argument("--min-amostra", type=int, default=8,
                   help="mínimo de registros do item para emitir sinais")
    a.add_argument("--limiar-alto", type=float, default=1.5,
                   help="razão sobre a mediana que sinaliza preço acima")

    n = sub.add_parser("normalizar",
                       help="converte registros brutos (PNCP/Compras) em snapshot")
    n.add_argument("bruto")
    n.add_argument("--saida", default="snapshot.json")
    n.add_argument("--fonte", default="registros brutos normalizados localmente")

    args = p.parse_args(argv)

    if args.cmd == "normalizar":
        snap = _load(args.bruto)
        kept, dropped = normalize_all(snap.get("registros", []))
        out = {"fonte": args.fonte, "registros": kept}
        with open(args.saida, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print(f"{len(kept)} registros normalizados, {dropped} descartados "
              f"-> {args.saida}")
        return 0

    snap = _load(args.snapshot)
    kept, dropped = normalize_all(snap.get("registros", []))
    if args.item:
        kept = [r for r in kept if r["codigo_item"] == args.item]
    result = analyze(kept, min_sample=args.min_amostra,
                     high_ratio=args.limiar_alto)
    if args.formato == "json":
        print(json.dumps({"total": len(kept), "descartados": dropped,
                          **result}, ensure_ascii=False, indent=1))
    else:
        meta = (f"Fonte: {snap.get('fonte', 'não declarada')} · "
                f"janela {snap.get('janela', 'não declarada')} · "
                f"coletado em {snap.get('coletado_em', 'não declarado')}.")
        print(render(result, len(kept), dropped, meta))
    return 0


if __name__ == "__main__":
    sys.exit(main())
