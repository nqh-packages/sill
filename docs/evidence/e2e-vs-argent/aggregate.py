#!/usr/bin/env python3
import json,re,glob,statistics as st,os
L=os.path.join(os.path.dirname(__file__),'logs')
E={}  # test -> list of (sec, pass)
def add(d,k,v): d.setdefault(k,[]).append(v)
for rep in (1,2,3):
    for ph in ('ipad','phone'):
        f=f'{L}/e2e-{rep}-{ph}.log'
        if rep==3 and ph=='ipad': f=f'{L}/e2e-3b-ipad.log'
        for m in re.finditer(r'^\s+(✓|×) \|\w+\| tests/([\w-]+)\.e2e\.ts > .*? ([\d.]+)(ms|s)$',open(f).read(),re.M):
            s=float(m[3])/(1000 if m[4]=='ms' else 1); add(E,m[2],(s,m[1]=='✓'))
A={}
for rep in (1,2,3):
    for ph in ('ipad','phone'):
        d=json.load(open(f'{L}/argent-{rep}-{ph}.json'))
        for t in d['e2eTests']:
            r=t['report']; add(A,r['e2eTest'],(r['durationMs']/1000,r['ok']))
def show(n,D):
    print(f'\n{n}\n| test | median s | range s | pass per repeat |\n|---|---|---|---|')
    for k,v in sorted(D.items()):
        s=[x[0] for x in v]; print(f"| {k} | {st.median(s):.1f} | {min(s):.1f}–{max(s):.1f} | {' '.join('P' if x[1] else 'F' for x in v)} |")
show('e2e',E); show('argent',A)
