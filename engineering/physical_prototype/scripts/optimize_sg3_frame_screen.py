#!/usr/bin/env python3
"""Reproduce the exploratory 5,000-sample SG3(1) frame-offset screen search.

This is a screening heuristic, not a physical frequency optimiser. Offsets are
integer multiples of 5 MHz in [0, 1000] MHz; the score is the count of primary
first-order collision warnings inside 10 MHz. The best candidate remains
unaccepted because exact collisions and conditional products remain.
"""
from __future__ import annotations
import csv, json, random, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from rft_qpu.sg3 import build_sg_simplex_graph, coupler_rows, audit_floquet_collisions


def main():
    graph=build_sg_simplex_graph(3,1)
    rng=random.Random(20261202)
    best=None
    for _ in range(5000):
        offsets=[0.0]+[float(rng.randrange(5,1001,5)) for _ in range(graph.n_vertices-1)]
        if len(set(offsets))<len(offsets):
            continue
        audit=audit_floquet_collisions(coupler_rows(graph,frame_offsets_MHz=tuple(offsets)),harmonics=(1,),include_intermodulation=False)
        summary=audit['summary']
        key=(summary['primary_component_warning_count'],-(summary['primary_component_minimum_margin_MHz'] or 0.0))
        if best is None or key<best[0]:
            best=(key,offsets)
    offsets=best[1]
    rows=coupler_rows(graph,frame_offsets_MHz=tuple(offsets))
    full=audit_floquet_collisions(rows)
    out=ROOT/'results'/'sg3'; out.mkdir(parents=True,exist_ok=True)
    payload={
      'method':'random discrete screening, not continuous circuit optimisation',
      'random_seed':20261202,'sample_count':5000,'grid_step_MHz':5.0,
      'offset_search_range_MHz':[0.0,1000.0],
      'objective':'minimise primary first-order warnings within 10 MHz; then maximise minimum primary margin',
      'site_frame_offsets_MHz':offsets,
      'selected_candidate_primary_and_full_screen':full,
      'status':'EXPLORATORY / NOT CLEARED: primary warning count and conditional harmonic/intermodulation warnings remain; minimum primary margin is zero. The offsets are not a device-frequency design.'
    }
    (out/'sg3_level1_frameplan_exploratory.json').write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
    with (out/'sg3_level1_frameplan_exploratory.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['vertex','frame_offset_MHz']); w.writerows(enumerate(offsets))
    report=out/'SG3_QPU_RESULTS.md'
    marker='## Exploratory frame-offset candidate'
    if report.exists():
        current=report.read_text()
        section=(f"\n\n{marker}\n\n"
                 f"A seeded 5,000-sample search over unique per-site frame offsets on a 5 MHz grid in [0, 1000] MHz selected `{offsets}`. "
                 f"The full first-order screen has {full['summary']['primary_component_warning_count']} primary warnings and "
                 f"{full['summary']['all_component_warning_count']} total warnings; minimum primary margin is "
                 f"{full['summary']['primary_component_minimum_margin_MHz']} MHz. This candidate is exploratory, not cleared, "
                 f"and is not a physical transmon frequency plan.\n")
        if marker in current:
            current=current[:current.index(marker)].rstrip()+section
        else:
            current=current.rstrip()+section
        report.write_text(current)
    print(json.dumps({'offsets_MHz':offsets,'primary_warnings':full['summary']['primary_component_warning_count'],
                      'total_warnings':full['summary']['all_component_warning_count'],
                      'minimum_primary_margin_MHz':full['summary']['primary_component_minimum_margin_MHz']},indent=2))
if __name__=='__main__': main()
