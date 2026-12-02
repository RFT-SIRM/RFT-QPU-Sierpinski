#!/usr/bin/env python3
"""Append idempotent SG3 index/disclosure notes to the current repository docs.

All required files/anchors are checked before any write. Existing text is
preserved; each section is appended only once.
"""
from __future__ import annotations
import argparse
from pathlib import Path

SECTIONS = {
    "README.md": {
        "marker": "## Three-dimensional SG3-QPU research extension",
        "anchors": ("## Architecture", "## Latest numerical checkpoint"),
        "text": """

## Three-dimensional SG3-QPU research extension

The engineering package now contains an additive research implementation for the three-dimensional Sierpiński tetrahedron (`SG3`). The extension records the 10-site/20-mode level-1 tile, four SU(2) links in the existing QPU's canonical index orientation, 54 effective exchange elements, level-1-to-5 ideal spectral calculations, projected logical controls, a static two-cell interaction projection and a first-order multi-tone collision screen.

Engineering report: [SG3-QPU architecture](engineering/physical_prototype/docs/SG3_QPU_ARCHITECTURE.md) · [SG3 numerical results](engineering/physical_prototype/results/sg3/SG3_QPU_RESULTS.md) · [SG3 topology](engineering/physical_prototype/design/sg3_level1_topology.svg).

The SG3 work is an ideal numerical model and proposed circuit mapping. The full 20-transmon driven tile, simultaneous 54-channel Floquet solution, open-system validation and measured hardware remain separate engineering gates.
""".strip(),
    },
    "engineering/physical_prototype/README.md": {
        "marker": "## SG3 three-dimensional research extension",
        "anchors": ("## Scope", "## Reproduce the complete test suite"),
        "text": """

## SG3 three-dimensional research extension

An additive `SG3` research package is included alongside the existing SG2 and Stage 11B work. It provides the tetrahedral graph Hamiltonian, level 1–5 spectrum and projected controls, a level-1 20-mode/54-channel hardware export, an exploratory multi-tone screen, a static 40-mode two-cell projection, test coverage and SVG/PNG figures.

See [SG3 architecture](docs/SG3_QPU_ARCHITECTURE.md), [SG3 numerical report](results/sg3/SG3_QPU_RESULTS.md), and [SG3 patent technical addendum](docs/SG3_QPU_PATENT_ADDENDUM.md). Reproduction scripts are `scripts/run_sg3_qpu.py`, `scripts/optimize_sg3_frame_screen.py` and `scripts/make_sg3_assets.py`.

The SG3 implementation is an ideal graph-model extension. It does not replace or claim to be a full driven 20-transmon circuit simulation; the Stage 11B three-mode coupler result remains a link-level baseline.
""".strip(),
    },
    "PATENT_SPEC.md": {
        "marker": "## 12. Three-dimensional SG3 embodiment",
        "anchors": ("## 11. Legal references for counsel",),
        "text": """

## 12. Three-dimensional SG3 embodiment

A three-dimensional embodiment uses the recursively generated Sierpiński tetrahedron graph `SG_3(m)`, with `4^m` elementary tetrahedral cells, `6*4^m` graph edges and `(4^(m+1)+4)/2` graph sites. Each graph site maps to a pair of transmon modes carrying a synthetic two-component SU(2) degree of freedom. One selected edge per elementary cell carries a noncommuting SU(2) transport, with X/Y/Z axes assigned cyclically and matrices stored in the canonical sorted-vertex-index direction matching the existing SG2 QPU implementation; other graph edges carry identity transport in the disclosed model-one embodiment.

At level one, the ideal graph has 10 sites, 24 edges, four tetrahedral cells, 20 data transmon modes and 54 nonzero effective exchange matrix elements. The four selected cell links carry X,Y,Z,X. The computed ideal lowest doublet has a next-level gap of approximately `2.0825500821 J`, rank-three global and local projected controls, and best local-control scale `g_eff≈0.1087212918`. A static two-cell projection gives an interaction coefficient `0.00295507982 chi` and a canonical ZZ controlled-phase time of approximately `4.2300 microseconds` (phase `pi/4`) for the illustrative `chi/(2pi)=10 MHz` assumption. The historical SG2 helper formula yields a value four times longer; the SG3 report retains it separately as a legacy comparison.

These are ideal finite-graph and static projection results, not measurements or a pulsed physical gate. The degree-only frequency screen shows unresolved multitone collisions; the level-1 plan also contains resonant complex Z and X link amplitudes requiring a phase-engineered circuit. The full technical description, channel tables, spectra, diagrams and unresolved implementation issues are recorded in `engineering/physical_prototype/docs/SG3_QPU_PATENT_ADDENDUM.md`. This addendum is for counsel review and makes no assertion of patentability or filing status.
""".strip(),
    },
}


def main() -> None:
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path.cwd(),help='repository root (default: current directory)')
    args=parser.parse_args()
    root=args.root.resolve()
    staged=[]
    for rel,spec in SECTIONS.items():
        path=root/rel
        if not path.is_file():
            raise SystemExit(f"Required document missing; no files changed: {path}")
        current=path.read_text(encoding='utf-8')
        if spec['marker'] in current:
            staged.append((path,current,False))
            continue
        missing=[anchor for anchor in spec['anchors'] if anchor not in current]
        if missing:
            raise SystemExit(f"Expected section(s) not found in {rel}: {missing}; no files changed")
        staged.append((path,current.rstrip()+"\n\n"+spec['text']+"\n",True))
    for path,content,changed in staged:
        if changed:
            temp=path.with_name(path.name+'.sg3-tmp')
            temp.write_text(content,encoding='utf-8')
            temp.replace(path)
            print(f"Updated {path.relative_to(root)}")
        else:
            print(f"Already integrated: {path.relative_to(root)}")

if __name__=='__main__': main()
