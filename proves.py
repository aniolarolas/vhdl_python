"""Estímuls i criteris de correcció del primer quadern."""
from itertools import product
from motor import simula, taula, verifica


def comprova_mux(codi):
    df = taula(codi,'mux_2',{'x0':4,'x1':4,'sel':1},{'y':4})
    if df is not None:
        verifica(df,'y',(r.x1 if r.sel=='1' else r.x0 for r in df.itertuples()))
    return df


def cicles(patrons):
    return [(rst,clk,*rest) for rst,*rest in patrons for clk in (0,1)]


def comprova_cnt(codi, antic=True):
    # nrst, ld, ce, up, d
    patrons = [(0,1,1,1,9),(1,1,1,0,15),(1,0,1,1,0),(1,0,1,0,3),
               (1,0,0,0,2),(1,1,0,1,6),(1,0,1,0,0),(0,0,0,0,0)]
    patrons += [(1,ld,ce,up,d) for d in range(16)
                for ld,ce,up in product((1,0),repeat=3)]
    vectors = cicles(patrons)
    df = simula(codi,'m16cnt',dict(nrst=1,clk=1,ld=1,ce=1,up=1,d=4),
                {'q':4},vectors,pas=5,antic=antic)
    q = 0
    ref = []
    for rst,clk,ld,ce,up,d in vectors:
        if not rst:
            q = 0
        elif clk and ld:
            q = d
        elif clk and ce:
            q = (q+2*up-1)%16
        ref.append(f'{q:04b}')
    verifica(df,'q',ref)
    return df


def comprova_fsm(codi):
    patrons = [(0,1)]+[(1,int(x)) for x in '100001000']+[(0,0)]
    for bits in product((0,1),repeat=5):
        patrons.extend([(0,1),*((1,x) for x in bits)])
    vectors = cicles(patrons)
    df = simula(codi,'moorex',dict(nrst=1,clk=1,x=1),{'z':1},vectors,pas=5)
    historia = ''
    ref = []
    for rst,clk,x in vectors:
        if not rst:
            historia = ''
        elif clk:
            historia += str(x)
        ref.append(str(int(historia.endswith('000'))))
    verifica(df,'z',ref)
    return df
