"""Aggregate labelled articles and write summary tables + a plaintext report."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from faktisk.analysis import (  # noqa: E402
    actor_counts,
    label_articles,
    summary,
    to_frame,
    verdict_by_lean,
)


def _report(df, stats: dict, is_sample: bool) -> str:
    lines: list[str] = []
    if is_sample:
        lines += [
            "!! WARNING: this report was generated from data/sample/ — a tiny",
            "!! synthetic fixture. Numbers below illustrate the pipeline only and",
            "!! are not evidence of faktisk.no's actual editorial lean.",
            "",
        ]
    lines.append(f"Articles analysed: {stats['n_articles']}")
    lines.append(
        f"With left/center/right target: {stats['n_with_political_target']} "
        f"({stats['n_with_political_target'] / max(stats['n_articles'], 1):.1%})"
    )
    lines.append("")
    lines.append("Target share (excluding 'other'):")
    for block, share in stats["target_share"].items():
        lines.append(f"  {block:<6} {share:.1%}")
    lines.append("")
    lines.append("Mean stance (+2 = article supports claim, -2 = refutes):")
    for block, mean in stats["mean_stance"].items():
        val = "n/a" if mean is None else f"{mean:+.2f}"
        lines.append(f"  {block:<6} {val}")
    lines.append("")
    chi = stats["chi_square_lean_verdict"]
    if chi.get("p") is None:
        lines.append(f"Chi-square (lean × verdict): {chi.get('note', 'n/a')}")
    else:
        lines.append(
            "Chi-square (lean × verdict): "
            f"chi2={chi['chi2']:.2f}  dof={chi['dof']}  p={chi['p']:.4f}  n={chi['n']}"
        )
    lines.append("")
    lines.append("Verdict × lean table:")
    lines.append(str(verdict_by_lean(df)))
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Analyse faktisk.no articles.")
    ap.add_argument("--in", dest="inp", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True, help="Output directory.")
    ap.add_argument(
        "--mdg-as-center",
        action="store_true",
        help="Robustness check: place MDG in the center block.",
    )
    args = ap.parse_args()

    articles = json.loads(args.inp.read_text(encoding="utf-8"))
    labelled = label_articles(articles, mdg_as_center=args.mdg_as_center)
    df = to_frame(labelled)
    stats = summary(df)

    args.out.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out / "labelled_articles.csv", index=False)
    actor_counts(df).to_csv(args.out / "actor_counts.csv", index=False)
    verdict_by_lean(df).to_csv(args.out / "verdict_by_lean.csv")
    (args.out / "summary.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    is_sample = "sample" in args.inp.parts
    report = _report(df, stats, is_sample=is_sample)
    (args.out / "report.txt").write_text(report, encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
