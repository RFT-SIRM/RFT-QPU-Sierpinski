#!/usr/bin/env python3
"""Create publication-style SG3 topology and numerical scaling figures."""
from __future__ import annotations
import sys
from pathlib import Path
import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from rft_qpu.sg3 import build_sg_simplex_graph, edge_transports, AXIS_NAMES
OUT=ROOT/'design'; OUT.mkdir(parents=True,exist_ok=True)
RESULTS=ROOT/'results'/'sg3'


def save_both(fig, stem):
    fig.savefig(OUT/f'{stem}.svg',bbox_inches='tight')
    fig.savefig(OUT/f'{stem}.png',dpi=240,bbox_inches='tight')
    plt.close(fig)


def topology():
    g=build_sg_simplex_graph(3,1)
    coords=g.cartesian_vertices()
    transports=edge_transports(g)
    active={}
    for i,cell in enumerate(g.cells):
        a,b=sorted(cell[:2]); active[(a,b)]=(i,AXIS_NAMES[i%3],a,b)
    fig=plt.figure(figsize=(11,8.2))
    ax=fig.add_subplot(111,projection='3d')
    for a,b in g.edges:
        pa,pb=coords[a],coords[b]
        if (a,b) in active:
            ci,axis,ua,ub=active[(a,b)]
            color={'X':'C0','Y':'C1','Z':'C2'}[axis]
            ax.plot([pa[0],pb[0]],[pa[1],pb[1]],[pa[2],pb[2]],linewidth=3.2,color=color,alpha=.98)
            # Direction marker follows the canonical QPU index orientation a < b.
            start,end=coords[ua],coords[ub]
            v=end-start
            pos=start+0.40*v
            ax.quiver(pos[0],pos[1],pos[2],0.25*v[0],0.25*v[1],0.25*v[2],
                      color=color,arrow_length_ratio=.65,linewidth=1.8)
            mid=(start+end)/2
            label_offsets={0:np.array([-0.10,-0.055,0.045]),1:np.array([0.075,-0.02,0.055]),2:np.array([0.055,-0.075,0.055]),3:np.array([0.065,0.075,0.055])}
            ax.text(*(mid+label_offsets[ci]),f'{axis}{ci}',color=color,fontsize=9,fontweight='bold',
                    bbox=dict(facecolor='white',edgecolor='none',alpha=.85,pad=1.2))
        else:
            ax.plot([pa[0],pb[0]],[pa[1],pb[1]],[pa[2],pb[2]],color='.68',linewidth=1.25,alpha=.78)
    deg=np.asarray(g.degrees)
    corner=deg==3
    mid=deg==6
    ax.scatter(coords[corner,0],coords[corner,1],coords[corner,2],s=115,color='black',depthshade=False,label='degree-3 corner sites')
    ax.scatter(coords[mid,0],coords[mid,1],coords[mid,2],s=80,marker='o',facecolors='white',edgecolors='black',depthshade=False,label='degree-6 edge sites')
    for i,p in enumerate(coords):
        ax.text(p[0]+.018,p[1]+.014,p[2]+.016,str(i),fontsize=9,fontweight='bold')
    handles=[Line2D([0],[0],color='C0',lw=3,label='X transport (2 links)'),
             Line2D([0],[0],color='C1',lw=3,label='Y transport (1 link)'),
             Line2D([0],[0],color='C2',lw=3,label='Z transport (1 link)'),
             Line2D([0],[0],color='.68',lw=1.5,label='identity transport (20 edges)')]
    ax.legend(handles=handles,loc='upper left',bbox_to_anchor=(0.02,.98),frameon=True)
    ax.set_title('RFT-QPU · SG3 level-1 tetrahedral tile\n10 graph sites · 24 edges · 4 oriented SU(2) links',pad=18,fontsize=14)
    ax.set_axis_off(); ax.view_init(elev=22,azim=32); ax.set_proj_type('ortho')
    ax.set_box_aspect((1,1,1))
    save_both(fig,'sg3_level1_topology')


def curves():
    j=json.loads((RESULTS/'sg3_spectral_results.json').read_text())
    levels=j['levels']; x=[r['level'] for r in levels]
    gaps=[r['leakage_gap_over_J'] for r in levels]
    g=[r['best_local_control']['g_eff'] for r in levels]
    fig,ax=plt.subplots(figsize=(8.4,5.6))
    ax.plot(x,gaps,marker='o',linewidth=2)
    ax.set_yscale('log'); ax.set_xlabel('Sierpiński tetrahedron level m'); ax.set_ylabel('Leakage gap Δ/J')
    ax.set_title('SG3 spectral isolation by refinement level')
    ax.grid(True,which='both',alpha=.25)
    for xi,yi in zip(x,gaps): ax.annotate(f'{yi:.4g}',(xi,yi),xytext=(5,7),textcoords='offset points',fontsize=8)
    save_both(fig,'sg3_leakage_gap')
    fig,ax=plt.subplots(figsize=(8.4,5.6))
    ax.plot(x,g,marker='o',linewidth=2)
    ax.set_yscale('log'); ax.set_xlabel('Sierpiński tetrahedron level m'); ax.set_ylabel('Best local projected-control scale g_eff')
    ax.set_title('SG3 local logical controllability by refinement level')
    ax.grid(True,which='both',alpha=.25)
    for xi,yi in zip(x,g): ax.annotate(f'{yi:.4g}',(xi,yi),xytext=(5,7),textcoords='offset points',fontsize=8)
    save_both(fig,'sg3_local_control')
    sc=list(csv_dict(RESULTS/'sg3_scaling.csv'))
    levels=[int(r['level']) for r in sc if int(r['level'])>=1]
    modes=[int(r['transmon_modes']) for r in sc if int(r['level'])>=1]
    channels=[int(r['effective_exchange_channels']) for r in sc if int(r['level'])>=1]
    fig,ax=plt.subplots(figsize=(8.4,5.6))
    ax.plot(levels,modes,marker='o',linewidth=2,label='data transmon modes')
    ax.plot(levels,channels,marker='s',linewidth=2,label='effective exchange channels')
    ax.set_yscale('log'); ax.set_xlabel('Sierpiński tetrahedron level m'); ax.set_ylabel('Count (log scale)')
    ax.set_title('SG3 hardware-resource scaling (structural counts)')
    ax.legend(); ax.grid(True,which='both',alpha=.25)
    save_both(fig,'sg3_resource_scaling')
    # Direct SG2/SG3 comparison using the same index-oriented QPU convention.
    comp=json.loads((RESULTS/'sg2_sg3_spectral_comparison.json').read_text())
    levels_cmp=[r['level'] for r in comp]
    d2gap=[r['sg2_gap_over_J'] for r in comp]
    d3gap=[r['sg3_gap_over_J'] for r in comp]
    fig,ax=plt.subplots(figsize=(8.4,5.6))
    ax.plot(levels_cmp,d2gap,marker='o',linewidth=2,label='SG2 triangle')
    ax.plot(levels_cmp,d3gap,marker='s',linewidth=2,label='SG3 tetrahedron')
    ax.set_yscale('log'); ax.set_xlabel('Refinement level m'); ax.set_ylabel('Leakage gap Δ/J')
    ax.set_title('Ideal spectral gap: SG2 versus SG3')
    ax.legend(); ax.grid(True,which='both',alpha=.25)
    save_both(fig,'sg2_sg3_gap_comparison')
    d2g=[r['sg2_best_local_g_eff'] for r in comp]
    d3g=[r['sg3_best_local_g_eff'] for r in comp]
    fig,ax=plt.subplots(figsize=(8.4,5.6))
    ax.plot(levels_cmp,d2g,marker='o',linewidth=2,label='SG2 triangle')
    ax.plot(levels_cmp,d3g,marker='s',linewidth=2,label='SG3 tetrahedron')
    ax.set_yscale('log'); ax.set_xlabel('Refinement level m'); ax.set_ylabel('Best local g_eff')
    ax.set_title('Ideal local-control scale: SG2 versus SG3')
    ax.legend(); ax.grid(True,which='both',alpha=.25)
    save_both(fig,'sg2_sg3_local_control_comparison')


def csv_dict(path):
    import csv
    with path.open(newline='') as f: return list(csv.DictReader(f))

if __name__=='__main__':
    levels_data=json.loads((RESULTS/'sg3_spectral_results.json').read_text())['levels']
    topology(); curves()
    print('Generated SG3 topology and scaling figures in',OUT)
