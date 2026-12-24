#!/usr/bin/env python3
"""Render comparative research SVGs from checked-in SG2/SG3 and CI data.

This script performs no numerical diagonalization and launches no benchmark.
It reads repository result JSON, graph builders and the archived CI benchmark
snapshot, then writes deterministic SVG comparison figures.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src"
if str(SOURCE) not in sys.path:
    sys.path.insert(0, str(SOURCE))

from rft_qpu.sg3 import build_sg_simplex_graph  # noqa: E402

RESULTS = ROOT / "results" / "sg3"
BENCHMARK = ROOT / "results" / "arithion_qpu_integration_benchmark_snapshot.json"
DEFAULT_OUTPUT = ROOT / "design"

NAVY = "#172b3b"
MUTED = "#627686"
GRID = "#e6edf1"
SG2 = "#23738d"
SG3 = "#c18137"


def _read_json(path: Path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def _save(output: Path, filename: str, svg: str) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / filename).write_text(svg, encoding="utf-8")


def _line_chart(title, subtitle, ylabel, sg2, sg3, note, ymin, ymax):
    width, height = 1200, 690
    left, right, top, bottom = 112, 90, 118, 106
    plot_w, plot_h = width-left-right, height-top-bottom

    def x(index):
        return left + index*plot_w/4

    def y(value):
        return top + (math.log10(ymax)-math.log10(value))/(math.log10(ymax)-math.log10(ymin))*plot_h

    grid = []
    for tick in (1.0, 0.1, 0.01, 0.001):
        if ymin <= tick <= ymax:
            yy = y(tick)
            grid.append(f'<line x1="{left}" y1="{yy:.2f}" x2="{width-right}" y2="{yy:.2f}" stroke="{GRID}"/>')
            grid.append(f'<text x="{left-18}" y="{yy+5:.2f}" font-size="13" fill="{MUTED}" text-anchor="end">{tick:g}</text>')
    for index in range(5):
        grid.append(f'<line x1="{x(index):.2f}" y1="{top}" x2="{x(index):.2f}" y2="{top+plot_h}" stroke="{GRID}" stroke-dasharray="3 6"/>')
        grid.append(f'<text x="{x(index):.2f}" y="{top+plot_h+30}" font-size="14" fill="{MUTED}" text-anchor="middle">{index+1}</text>')

    def path(values):
        return " ".join(("M" if index == 0 else "L") + f" {x(index):.2f} {y(value):.2f}" for index, value in enumerate(values))

    def dots(values, color):
        return "".join(f'<circle cx="{x(index):.2f}" cy="{y(value):.2f}" r="6.7" fill="{color}" stroke="#fff" stroke-width="2.5"/>' for index, value in enumerate(values))

    title_xml = html.escape(title)
    note_xml = html.escape(note)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{title_xml}">
<rect width="{width}" height="{height}" rx="16" fill="#fff"/>
<text x="56" y="53" font-size="29" font-weight="750" fill="{NAVY}">{title_xml}</text>
<text x="56" y="84" font-size="15" fill="{MUTED}">{html.escape(subtitle)}</text>
{"".join(grid)}
<line x1="{left}" y1="{top}" x2="{left}" y2="{top+plot_h}" stroke="#8ea0ad" stroke-width="1.5"/>
<line x1="{left}" y1="{top+plot_h}" x2="{width-right}" y2="{top+plot_h}" stroke="#8ea0ad" stroke-width="1.5"/>
<path d="{path(sg2)}" fill="none" stroke="{SG2}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
<path d="{path(sg3)}" fill="none" stroke="{SG3}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
{dots(sg2, SG2)}{dots(sg3, SG3)}
<text x="{left+plot_w/2}" y="{height-28}" font-size="15" font-weight="650" fill="{MUTED}" text-anchor="middle">Sierpiński refinement level m</text>
<text transform="translate(30 {top+plot_h/2}) rotate(-90)" font-size="15" font-weight="650" fill="{MUTED}" text-anchor="middle">{html.escape(ylabel)} · logarithmic scale</text>
<rect x="{width-324}" y="112" width="214" height="64" rx="10" fill="#f5f8fa" stroke="#dce5ea"/>
<line x1="{width-306}" y1="136" x2="{width-278}" y2="136" stroke="{SG2}" stroke-width="4"/><text x="{width-268}" y="141" font-size="13" fill="{NAVY}">SG2 · triangular</text>
<line x1="{width-306}" y1="158" x2="{width-278}" y2="158" stroke="{SG3}" stroke-width="4"/><text x="{width-268}" y="163" font-size="13" fill="{NAVY}">SG3 · tetrahedral</text>
<rect x="56" y="{height-88}" width="{width-112}" height="42" rx="9" fill="#f7fafb" stroke="#e2e9ed"/>
<text x="76" y="{height-61}" font-size="14" font-weight="650" fill="{NAVY}">{note_xml}</text>
</svg>'''


def _resource_chart():
    levels = list(range(1, 6))
    sg2_modes = [2*build_sg_simplex_graph(2, level).n_vertices for level in levels]
    sg3_modes = [2*build_sg_simplex_graph(3, level).n_vertices for level in levels]
    if sg2_modes != [12, 30, 84, 246, 732] or sg3_modes != [20, 68, 260, 1028, 4100]:
        raise ValueError(f"Unexpected mode counts: SG2={sg2_modes}, SG3={sg3_modes}")

    width, height = 1200, 690
    left, right, top, bottom = 112, 90, 132, 106
    plot_w, plot_h = width-left-right, height-top-bottom

    def x(index):
        return left + index*plot_w/4

    def y(value):
        return top + (math.log10(5000)-math.log10(value))/(math.log10(5000)-math.log10(10))*plot_h

    grid = []
    for tick in (10, 100, 1000):
        yy = y(tick)
        grid.append(f'<line x1="{left}" y1="{yy:.2f}" x2="{width-right}" y2="{yy:.2f}" stroke="{GRID}"/>')
        grid.append(f'<text x="{left-18}" y="{yy+5:.2f}" font-size="13" fill="{MUTED}" text-anchor="end">{tick:,}</text>')
    for index in range(5):
        grid.append(f'<line x1="{x(index):.2f}" y1="{top}" x2="{x(index):.2f}" y2="{top+plot_h}" stroke="{GRID}" stroke-dasharray="3 6"/>')
        grid.append(f'<text x="{x(index):.2f}" y="{top+plot_h+30}" font-size="14" fill="{MUTED}" text-anchor="middle">{index+1}</text>')

    def series(values, color):
        path = " ".join(("M" if index == 0 else "L") + f" {x(index):.2f} {y(value):.2f}" for index, value in enumerate(values))
        points = "".join(f'<circle cx="{x(index):.2f}" cy="{y(value):.2f}" r="6" fill="{color}" stroke="#fff" stroke-width="2"/>' for index, value in enumerate(values))
        return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="4"/>{points}'

    legend = (
        f'<rect x="874" y="110" width="236" height="58" rx="9" fill="#f5f8fa" stroke="#dce5ea"/>'
        f'<line x1="890" y1="130" x2="916" y2="130" stroke="{SG2}" stroke-width="4"/>'
        f'<text x="925" y="135" font-size="12" fill="{NAVY}">SG2 · triangular</text>'
        f'<line x1="890" y1="151" x2="916" y2="151" stroke="{SG3}" stroke-width="4"/>'
        f'<text x="925" y="156" font-size="12" fill="{NAVY}">SG3 · tetrahedral</text>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Proposed dual-rail transmon-mode scaling for SG2 and SG3">
<rect width="{width}" height="{height}" rx="16" fill="#fff"/>
<text x="56" y="53" font-size="29" font-weight="750" fill="{NAVY}">Resource growth is geometry-dependent</text>
<text x="56" y="84" font-size="15" fill="{MUTED}">Proposed dual-rail transmon-mode count at matched graph refinement levels.</text>
{"".join(grid)}
{legend}
{series(sg2_modes, SG2)}
{series(sg3_modes, SG3)}
<text x="{x(4)-8}" y="{y(sg2_modes[-1])-13}" font-size="12" font-weight="700" fill="{SG2}" text-anchor="end">{sg2_modes[-1]:,}</text>
<text x="{x(4)-8}" y="{y(sg3_modes[-1])-13}" font-size="12" font-weight="700" fill="{SG3}" text-anchor="end">{sg3_modes[-1]:,}</text>
<line x1="{left}" y1="{top+plot_h}" x2="{width-right}" y2="{top+plot_h}" stroke="#8ea0ad" stroke-width="1.5"/>
<text x="{left+plot_w/2}" y="{height-28}" font-size="15" font-weight="650" fill="{MUTED}" text-anchor="middle">Refinement level m</text>
<text transform="translate(30 {top+plot_h/2}) rotate(-90)" font-size="15" font-weight="650" fill="{MUTED}" text-anchor="middle">Proposed transmon modes · logarithmic scale</text>
<rect x="56" y="{height-88}" width="{width-112}" height="42" rx="9" fill="#f7fafb" stroke="#e2e9ed"/>
<text x="76" y="{height-61}" font-size="14" font-weight="650" fill="{NAVY}">At level 5: SG2 = 732 modes; SG3 = 4,100 modes (5.60× as many).</text>
</svg>'''


def _benchmark_chart(data):
    rows = data["levels"]
    if [row["level"] for row in rows] != [4, 5]:
        raise ValueError("Benchmark snapshot must contain SG2 levels 4 and 5.")
    sections = []
    for index, row in enumerate(rows):
        y0 = 184 + index*266
        dense_w = row["dense_seconds"]/.21*650
        shared_w = row["shared_seconds"]/.21*650
        dense_mem_w = row["dense_matrix_storage_bytes"]/8573184*650
        shared_mem_w = row["shared_matrix_storage_bytes"]/8573184*650
        ratio = row["dense_over_shared_speedup"]
        result = f"{ratio:.3f}x faster" if ratio >= 1 else f"{1/ratio:.3f}x slower"
        memory = "No storage reduction" if row["matrix_storage_reduction_factor"] == 1 else f"{row['matrix_storage_reduction_factor']:.2f}x lower storage"
        fill = "#eaf4ef" if ratio >= 1 else "#fff3e8"
        stroke = "#c6dfd1" if ratio >= 1 else "#efd7ba"
        color = "#286748" if ratio >= 1 else "#8a5d21"
        sections.append(f'''<rect x="48" y="{y0}" width="1164" height="232" rx="15" fill="#f7fafb" stroke="#e0e8ed"/>
<text x="78" y="{y0+38}" font-size="21" font-weight="750" fill="{NAVY}">SG2 level {row["level"]} · {row["modes"]} modes</text>
<text x="78" y="{y0+78}" font-size="13" fill="{MUTED}">Runtime · seconds</text>
<rect x="270" y="{y0+55}" width="{dense_w:.2f}" height="20" rx="5" fill="{SG2}"/><text x="938" y="{y0+71}" font-size="14" fill="{NAVY}">Dense: {row["dense_seconds"]:.6f} s</text>
<rect x="270" y="{y0+85}" width="{shared_w:.2f}" height="20" rx="5" fill="{SG3}"/><text x="938" y="{y0+101}" font-size="14" fill="{NAVY}">Shared: {row["shared_seconds"]:.6f} s</text>
<text x="78" y="{y0+146}" font-size="13" fill="{MUTED}">Hamiltonian storage</text>
<rect x="270" y="{y0+126}" width="{dense_mem_w:.2f}" height="20" rx="5" fill="{SG2}"/><text x="938" y="{y0+142}" font-size="14" fill="{NAVY}">{row["dense_matrix_storage_bytes"]:,} B dense</text>
<rect x="270" y="{y0+156}" width="{shared_mem_w:.2f}" height="20" rx="5" fill="{SG3}"/><text x="938" y="{y0+172}" font-size="14" fill="{NAVY}">{row["shared_matrix_storage_bytes"]:,} B shared</text>
<rect x="78" y="{y0+184}" width="260" height="30" rx="8" fill="{fill}" stroke="{stroke}"/><text x="94" y="{y0+204}" font-size="13" font-weight="700" fill="{color}">{result}</text><text x="370" y="{y0+204}" font-size="13" fill="{MUTED}">{memory}</text>''')
    env = data["environment"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="770" viewBox="0 0 1260 770" role="img" aria-label="SG2 before-and-after solver runtime and matrix storage benchmark">
<rect width="1260" height="770" rx="18" fill="#fff"/>
<text x="48" y="57" font-size="29" font-weight="750" fill="{NAVY}">SG2 solver integration: one crossover, one measured win</text>
<text x="48" y="88" font-size="15" fill="{MUTED}">Dense baseline versus shared analysis path; one warm-up and median of three measured runs.</text>
<rect x="48" y="113" width="18" height="12" rx="3" fill="{SG2}"/><text x="74" y="124" font-size="13" fill="{NAVY}">Before · dense eigh</text>
<rect x="225" y="113" width="18" height="12" rx="3" fill="{SG3}"/><text x="251" y="124" font-size="13" fill="{NAVY}">After · shared dense/CSR/eigsh</text>
{"".join(sections)}
<text x="48" y="722" font-size="13" fill="{MUTED}">Hosted {env["platform"]} runner · Python {env["python"]} · NumPy {env["numpy"]} · SciPy {env["scipy"]} · software benchmark only.</text>
</svg>'''


def _two_cell_chart(data):
    sg2 = data["SG2_level1"]
    sg3 = data["SG3_level1"]
    c2 = sg2["effective_interaction_coefficient_over_chi"]
    c3 = sg3["effective_interaction_coefficient_over_chi"]
    t2 = sg2["ideal_maximally_entangling_time_us"]
    t3 = sg3["ideal_maximally_entangling_time_us"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="560" viewBox="0 0 1200 560" role="img" aria-label="Static two-cell projection comparison for SG2 and SG3">
<rect width="1200" height="560" rx="18" fill="#fff"/>
<text x="52" y="54" font-size="29" font-weight="750" fill="{NAVY}">Two-cell coupling: a static projection, not a demonstrated gate</text>
<text x="52" y="88" font-size="15" fill="{MUTED}">Logical-subspace coefficients and conditional times at the stated assumed coupler scale.</text>
<rect x="52" y="140" width="526" height="330" rx="16" fill="#f7fafb" stroke="#dce5ea"/><rect x="622" y="140" width="526" height="330" rx="16" fill="#f7fafb" stroke="#dce5ea"/>
<rect x="76" y="164" width="8" height="30" rx="4" fill="{SG2}"/><text x="102" y="187" font-size="21" font-weight="750" fill="{NAVY}">SG2 · triangular</text>
<text x="82" y="237" font-size="13" fill="{MUTED}">Data modes in two adjacent level-1 cells</text><text x="82" y="278" font-size="32" font-weight="750" fill="{NAVY}">{sg2["n_transmons_two_cell"]}</text>
<text x="82" y="322" font-size="13" fill="{MUTED}">Static projected interaction coefficient / chi</text><text x="82" y="356" font-size="24" font-weight="700" fill="{SG2}">{c2:.9f}</text>
<text x="82" y="397" font-size="13" fill="{MUTED}">Canonical ideal ZZ phase-pi/4 time at chi/(2pi) = 10 MHz</text><text x="82" y="433" font-size="24" font-weight="700" fill="{NAVY}">{t2:.3f} μs</text>
<rect x="646" y="164" width="8" height="30" rx="4" fill="{SG3}"/><text x="672" y="187" font-size="21" font-weight="750" fill="{NAVY}">SG3 · tetrahedral</text>
<text x="652" y="237" font-size="13" fill="{MUTED}">Data modes in two adjacent level-1 cells</text><text x="652" y="278" font-size="32" font-weight="750" fill="{NAVY}">{sg3["n_transmons_two_cell"]}</text>
<text x="652" y="322" font-size="13" fill="{MUTED}">Static projected interaction coefficient / chi</text><text x="652" y="356" font-size="24" font-weight="700" fill="{SG3}">{c3:.9f}</text>
<text x="652" y="397" font-size="13" fill="{MUTED}">Canonical ideal ZZ phase-pi/4 time at chi/(2pi) = 10 MHz</text><text x="652" y="433" font-size="24" font-weight="700" fill="{NAVY}">{t3:.3f} μs</text>
<rect x="52" y="495" width="1096" height="42" rx="9" fill="#fff4e8" stroke="#eed6b8"/><text x="72" y="522" font-size="14" font-weight="650" fill="#825c2e">Neither value is a pulsed, calibrated or measured gate time. Historical helper values are four times the canonical phase-pi/4 estimate.</text>
</svg>'''


def render(output):
    comparison = _read_json(RESULTS / "sg2_sg3_spectral_comparison.json")
    if [row["level"] for row in comparison] != [1, 2, 3, 4, 5]:
        raise ValueError("Unexpected SG2/SG3 comparison level sequence.")
    benchmark = _read_json(BENCHMARK)
    two_cell = _read_json(RESULTS / "sg2_sg3_two_cell_comparison.json")

    _save(output, "sg2_sg3_gap_comparison.svg", _line_chart(
        "Spectral-gap comparison across matched graph levels",
        "Ideal finite-graph result at theta = pi/2; gap normalized by J.",
        "Ideal leakage gap delta/J",
        [row["sg2_gap_over_J"] for row in comparison],
        [row["sg3_gap_over_J"] for row in comparison],
        "SG3 gap advantage narrows from 1.494x at level 1 to 1.014x at level 5.",
        0.0025, 2.5,
    ))
    _save(output, "sg2_sg3_local_control_comparison.svg", _line_chart(
        "Local projected-control scale across matched graph levels",
        "Best local g_eff from the candidate lowest doublet; ideal-model output.",
        "Best local g_eff",
        [row["sg2_best_local_g_eff"] for row in comparison],
        [row["sg3_best_local_g_eff"] for row in comparison],
        "At level 5, SG3 g_eff is 0.127x SG2 (about 7.9x smaller).",
        0.001, 0.25,
    ))
    _save(output, "sg2_sg3_resource_scaling.svg", _resource_chart())
    _save(output, "sg2_solver_benchmark.svg", _benchmark_chart(benchmark))
    _save(output, "sg2_sg3_two_cell_comparison.svg", _two_cell_chart(two_cell))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    output = args.output_dir.resolve()
    render(output)
    print(f"Comparative research figures written to {output}")


if __name__ == "__main__":
    main()
