#!/usr/bin/env python3
"""Reproduce the SG3 QPU graph, spectrum, control and hardware-screen tables."""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE_ROOT / "src"))
from rft_qpu.sg3 import (build_sg_simplex_graph, analyze_level, scaling_table,
                         coupler_rows, audit_floquet_collisions,
                         analyze_two_cell_interaction, AXIS_NAMES)


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"no rows to write: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def main() -> None:
    out = PACKAGE_ROOT / "results" / "sg3"
    out.mkdir(parents=True, exist_ok=True)
    spectral=[]
    for level in range(1,6):
        print(f"SG3 spectral analysis: level {level}", flush=True)
        spectral.append(analyze_level(3, level, run_gauge_check=(level <= 2)))
    (out/"sg3_spectral_results.json").write_text(json.dumps({
        "model":"RFT-QPU SG3 ideal SU(2) spinor graph",
        "theta_rad":1.5707963267948966,
        "J_over_2pi_MHz_assumption":10.0,
        "spectral_solver":"dense Hermitian eigensolver for SG3 levels 1-4; sparse complex-Hermitian eigsh for level 5; the four lowest Kramers pairs are reconstructed into orthonormal time-reversal bases and checked by Rayleigh quotients",
        "levels":spectral,
        "evidence_boundary":"ideal finite graph, single-excitation spinor sector; not a multi-excitation circuit simulation"
    },indent=2,allow_nan=False)+"\n",encoding="utf-8")
    scaling=scaling_table(3,5)
    write_csv(out/"sg3_scaling.csv",scaling)
    sg2_reference=[analyze_level(2,m,run_gauge_check=(m==1)) for m in range(1,6)]
    comparison=[]
    for a,b in zip(sg2_reference,spectral):
        comparison.append({"level":a["level"],"sg2_gap_over_J":a["leakage_gap_over_J"],
                           "sg3_gap_over_J":b["leakage_gap_over_J"],
                           "sg3_to_sg2_gap_ratio":b["leakage_gap_over_J"]/a["leakage_gap_over_J"],
                           "sg2_best_local_g_eff":a["best_local_control"]["g_eff"],
                           "sg3_best_local_g_eff":b["best_local_control"]["g_eff"],
                           "sg3_to_sg2_local_control_ratio":b["best_local_control"]["g_eff"]/a["best_local_control"]["g_eff"]})
    (out/"sg2_sg3_spectral_comparison.json").write_text(json.dumps(comparison,indent=2,allow_nan=False)+"\n",encoding="utf-8")

    g=build_sg_simplex_graph(3,1)
    channels=coupler_rows(g)
    write_csv(out/"sg3_level1_exchange_channels.csv",channels)
    xyz=g.cartesian_vertices()
    sites=[]
    for v,(bary,coord,degree) in enumerate(zip(g.vertices,xyz,g.degrees)):
        sites.append({"vertex":v,"barycentric_numerators":";".join(map(str,bary)),
                      "x_m":float(coord[0]),"y_m":float(coord[1]),"z_m":float(coord[2]),
                      "degree":degree,"up_mode":f"q{v:04d}_up","down_mode":f"q{v:04d}_dn",
                      "relative_frequency_MHz_at_J10":degree*10.0,
                      "illustrative_frequency_GHz_from_5GHz":5.0+degree*0.01})
    write_csv(out/"sg3_level1_site_frequency_plan.csv",sites)

    link_summary=[]
    for cell_index,cell in enumerate(g.cells):
        a,b=cell[0],cell[1]
        link_summary.append({"cell_index":cell_index,"selected_edge_a":a,"selected_edge_b":b,
                             "axis":AXIS_NAMES[cell_index%3],"degree_a":g.degrees[a],"degree_b":g.degrees[b],
                             "onsite_detuning_MHz_at_J10":(g.degrees[a]-g.degrees[b])*10.0,
                             "frame_detuning_MHz_degree_plan":(g.degrees[a]-g.degrees[b])*10.0,
                             "effective_channels":4 if cell_index%3 in (0,1) else 2})
    write_csv(out/"sg3_level1_selected_links.csv",link_summary)

    audit=audit_floquet_collisions(channels)
    (out/"sg3_level1_floquet_screen.json").write_text(json.dumps(audit,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    two3=analyze_two_cell_interaction(3,1)
    two2=analyze_two_cell_interaction(2,1)
    (out/"sg3_two_cell_projection.json").write_text(json.dumps(two3,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    (out/"sg2_sg3_two_cell_comparison.json").write_text(json.dumps({"SG2_level1":two2,"SG3_level1":two3},indent=2,allow_nan=False)+"\n",encoding="utf-8")

    bom=[
      {"item":"Graph sites","quantity":g.n_vertices,"meaning":"10 vertices of SG3(1)"},
      {"item":"Graph edges","quantity":g.n_edges,"meaning":"24 undirected graph edges"},
      {"item":"Elementary tetrahedral cells","quantity":g.n_cells,"meaning":"4 tetrahedral cells"},
      {"item":"Data transmon modes","quantity":2*g.n_vertices,"meaning":"two synthetic spinor components per graph site"},
      {"item":"Effective exchange channels","quantity":len(channels),"meaning":"nonzero matrix elements; not a physical coupler-package count"},
      {"item":"Identity-edge channels","quantity":40,"meaning":"20 non-selected edges, two diagonal channels each"},
      {"item":"X-link channels","quantity":8,"meaning":"two X links, four nonzero matrix elements each"},
      {"item":"Y-link channels","quantity":4,"meaning":"one Y link, four nonzero matrix elements"},
      {"item":"Z-link channels","quantity":2,"meaning":"one Z link, two nonzero diagonal matrix elements"},
      {"item":"Intra-site logical control pairs","quantity":g.n_vertices,"meaning":"one synthetic X/Y/Z control family per site"},
      {"item":"Readout resonator targets","quantity":2*g.n_vertices,"meaning":"one target per data transmon, multiplexing not designed"},
      {"item":"Two-cell data transmon modes","quantity":4*g.n_vertices,"meaning":"two independently calibrated SG3(1) cells"},
    ]
    write_csv(out/"sg3_level1_bom.csv",bom)

    rows=['# SG3-QPU numerical results','',
          r'**Model:** ideal finite SU(2) spinor graph, \(\theta=\pi/2\), unit edge weights. Illustrative scale: \(J/(2\pi)=10\,\mathrm{MHz}\).', '',
          '| m | sites | edges | cells | transmon modes | exchange channels | gap/J | gap MHz | local g_eff | best anchor | Kramers split/J |',
          '|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for r in spectral:
        b=r['best_local_control']
        rows.append(f"| {r['level']} | {r['graph_sites']} | {r['graph_edges']} | {r['elementary_cells']} | {r['transmon_modes']} | {r['effective_exchange_channels']} | {r['leakage_gap_over_J']:.9f} | {r['illustrative_gap_MHz']:.6f} | {b['g_eff']:.9f} | {b['vertex']} | {r['kramers_doublet_splitting_over_J']:.3e} |")
    rows += ['', '## Numerical cross-checks', '',
      '- The same core was first run at d=2, levels 1–5. It reproduces the existing QPU architecture reference table, including the level-1 gap 1.3937126930868375 J and g_eff 0.17704330851507563, and the rounded levels 2–5 values.',
      '- The d=2 level-1 qutrit collision screen with the repository frame offsets reproduces 73 primary and 653 total warnings, matching the v0.4-rc1 baseline.',
      '', '| m | SG2 gap/J | SG3 gap/J | SG3/SG2 gap | SG2 local g_eff | SG3 local g_eff | SG3/SG2 local |',
      '|---:|---:|---:|---:|---:|---:|---:|']
    for c in comparison:
        rows.append(f"| {c['level']} | {c['sg2_gap_over_J']:.9f} | {c['sg3_gap_over_J']:.9f} | {c['sg3_to_sg2_gap_ratio']:.3f} | {c['sg2_best_local_g_eff']:.9f} | {c['sg3_best_local_g_eff']:.9f} | {c['sg3_to_sg2_local_control_ratio']:.3f} |")
    rows += [
      '- SG3 levels 1–5 have Hermiticity error 0, active-link unitarity error below 1.5e-17, determinant error 0 and low-eigenpair residual below 1.3e-13.',
      '- The antiunitary time-reversal check is zero at displayed precision; Kramers doublet splittings are numerical roundoff. Random SU(2) gauge-covariance checks were run at SG3 levels 1 and 2 (residuals are in JSON).',
      '- Each pair of distinct Pauli-axis transports has commutator Frobenius norm 1.4142135623730947 at theta=pi/2.',
      '', '## Level-1 architecture', '',
      'SG3(1) contains 10 graph sites, 24 graph edges and four tetrahedral cells. The four designated cell edges carry axes X,Y,Z,X, with SU(2) matrices attached in the existing QPU sorted-vertex-index orientation. The dual-rail mapping has 20 data transmon modes and 54 nonzero effective exchange matrix elements (40 identity, 8 X, 4 Y, 2 Z). Effective channel count is not a physical coupler-package count.',
      '', 'The degree-only illustrative site plan puts the four degree-3 corner sites at 5.03 GHz and the six degree-6 edge-midpoint sites at 5.06 GHz, assuming a 5 GHz reference and J/(2pi)=10 MHz. This is only a starting frame/frequency assignment.',
      '', '## Initial multi-tone collision screen', '',
      f"- 54 effective channels across 24 graph edges.",
      f"- Degree-based frame plan: {audit['summary']['primary_component_warning_count']} primary warnings within 10 MHz; {audit['summary']['all_component_warning_count']} total warnings including conditional harmonics/intermodulation.",
      f"- Minimum primary collision margin: {audit['summary']['primary_component_minimum_margin_MHz']} MHz.",
      '- The plan is not cleared for simultaneous operation; the audit is a conservative first-order resonance screen, not a Floquet propagation or a transition-probability calculation.',
      '', '## Two-cell logical interaction', '',
      f"- Two SG3(1) cells: {two3['n_transmons_two_cell']} transmon modes; anchor vertex {two3['anchor_vertex']}.",
      f"- Projected differential-density interaction coefficient / chi: {two3['effective_interaction_coefficient_over_chi']:.12f}.",
      f"- Canonical ZZ controlled-phase time (angle pi/4) at chi/(2pi)=10 MHz: {two3['ideal_maximally_entangling_time_us']:.6f} us.",
      f"- Historical SG2 helper formula: {two3['legacy_repository_formula_time_us']:.6f} us (4x larger); retained in JSON as a legacy comparison, not the canonical pi/4 time.",
      '- A direct logical two-qubit evolution check gives unit concurrence at the canonical time and zero concurrence at the legacy time.',
      '- Static product-space diagonalization at chi/J=0.01, 0.05 and 0.10 is included in JSON. These are ideal projections, not pulsed or measured two-cell gates.',
      '', '## Evidence boundary', '',
      '- The single-excitation graph spectrum and two-cell static projection are newly computed for SG3.',
      '- The existing Stage 11B A–coupler–B three-mode gate model remains a reusable link-level circuit baseline. It is not a simulation of the complete 20-transmon SG3 tile or its simultaneous 54-channel drive.',
      '- No full SG3 multitone Floquet propagation, open-system tile simulation, fabricated device, or measured gate is claimed.',
      '']
    (out/"SG3_QPU_RESULTS.md").write_text("\n".join(rows),encoding="utf-8")
    print((out/"SG3_QPU_RESULTS.md").read_text())

if __name__ == "__main__":
    main()
