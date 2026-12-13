"""Laboratori VHDL-93. Cada simulació treballa en un directori buit."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run, TimeoutExpired
from itertools import product
import re
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display

local = Path(__file__).parent.resolve() / '.tools/ghdl/bin/ghdl.exe'
ghdl = str(local) if local.exists() else 'ghdl'


def _llegir_vcd(path, temps):
    # GHDL genera temps en fs. Les mostres s'agafen al final de cada pas.
    noms, valors, files, ambit = {}, {}, [], []
    instants = iter(temps)
    t = next(instants, None)
    for linia in path.read_text().splitlines():
        if linia.startswith('$scope'):
            ambit.append(linia.split()[2])
        elif linia.startswith('$upscope'):
            ambit.pop()
        elif linia.startswith('$var'):
            _, tipus, ample, clau, nom, *_ = linia.split()
            if tipus in ('reg','wire','integer') and ambit in (['banc'], ['banc','dut']):
                nom = nom.split('[')[0]
                noms[clau] = nom if len(ambit)==1 else 'dut.'+nom
        elif linia.startswith('#'):
            while t is not None and t*1000000 < int(linia[1:]):
                files.append({'ns': t, **valors})
                t = next(instants, None)
        elif linia and linia[0] not in '$r':
            v, k = linia[1:].split() if linia.startswith('b') else (linia[0],linia[1:])
            if k in noms:
                valors[noms[k]] = v
    if t is not None:
        raise ValueError('Simulació incompleta. Revisa els processos i els bucles delta.')
    df = pd.DataFrame(files).set_index('ns')
    return df.drop(columns=['dut.'+c for c in df if 'dut.'+c in df])


def simula(codi, entitat, entrades, sortides, vectors, pas=10, antic=False):
    """Ports en minúscules, amplades en bits, vectors enters en ordre d'entrada."""
    vectors = list(vectors)
    if not vectors or not isinstance(pas,int) or pas<2:
        raise ValueError('Cal algun vector i un pas enter de 2 ns o més.')
    ports = {**entrades, **sortides}
    def tipus(n):
        return 'std_logic' if n==1 else f'std_logic_vector({n-1} downto 0)'
    declaracions = '\n'.join(f'signal {p}: {tipus(n)};' for p,n in ports.items())
    mapa = ', '.join(f'{p}=>{p}' for p in ports)
    proves = []
    for fila in vectors:
        for (p,n), x in zip(entrades.items(), fila, strict=True):
            if not 0 <= x < 2**n:
                raise ValueError(f'{p} no admet {x}')
            literal = f"'{x}'" if n==1 else f'"{x:0{n}b}"'
            proves.append(f'{p} <= {literal};')
        proves.append(f'wait for {pas} ns;')
    banc = f"""library ieee;
use ieee.std_logic_1164.all;
entity banc is end banc;
architecture test of banc is
{declaracions}
begin
dut: entity work.{entitat} port map({mapa});
process begin
{chr(10).join(proves)}
wait;
end process;
end test;"""
    opcions = ['--std=93'] + (['-fsynopsys','-fexplicit'] if antic else [])
    durada = len(vectors)*pas
    with TemporaryDirectory() as carpeta:
        for nom, text in [('circuit.vhd',codi), ('banc.vhd',banc)]:
            Path(carpeta,nom).write_text(text,encoding='utf8')
        for ordre in [['-a',*opcions,'circuit.vhd'], ['-a',*opcions,'banc.vhd'],
                      ['-e',*opcions,'banc'], ['-r',*opcions,'banc','--vcd=ones.vcd',
                                              f'--stop-time={durada}ns','--stop-delta=1000']]:
            try:
                r = run([ghdl,*ordre],cwd=carpeta,capture_output=True,timeout=15)
            except TimeoutExpired:
                print('Temps excedit. Comprova si hi ha un procés sense espera.')
                return
            if r.stdout or r.stderr:
                print((r.stdout+r.stderr).decode(errors='replace'),end='')
            if r.returncode:
                return
        return _llegir_vcd(Path(carpeta,'ones.vcd'),range(pas-1,durada,pas))


def taula(codi, entitat, entrades, sortides, antic=False):
    casos = product(*(range(2**n) for n in entrades.values()))
    return simula(codi,entitat,entrades,sortides,casos,antic=antic)


def cronograma(df, senyals=None):
    if df is None:
        return
    senyals = list(df.columns if senyals is None else senyals)
    pas = df.index[1]-df.index[0] if len(df)>1 else df.index[0]+1
    t = list(df.index+1-pas)+[df.index[-1]+1]
    fig,ax = plt.subplots(figsize=(12,0.65*len(senyals)+1))
    for j,nom in enumerate(reversed(senyals)):
        v = df[nom].tolist()
        color = '#14658c' if not nom.startswith('dut.') else '#a14b18'
        if set(v)<= {'0','1'}:
            ax.step(t,[j+.58*int(x) for x in v+[v[-1]]],where='post',color=color)
        else:
            inici=0
            for i,x in enumerate(v):
                if i==len(v)-1 or x!=v[i+1]:
                    a,b=t[inici],t[i+1]
                    ax.fill([a,a+.08*pas,b-.08*pas,b,b-.08*pas,a+.08*pas],
                            [j+.29,j,j,j+.29,j+.58,j+.58],fc='#edf5fa',ec=color)
                    ax.text((a+b)/2,j+.29,x,ha='center',va='center',fontsize=8)
                    inici=i+1
    ax.set_yticks([i+.29 for i in range(len(senyals))],senyals[::-1])
    ax.set(xlim=(t[0],t[-1]),xlabel='Temps (ns)')
    ax.set_xticks(t[::max(1,len(t)//16)])
    ax.grid(axis='x',alpha=.2)
    fig.tight_layout()
    plt.show()


def verifica(df, sortida, referencia):
    if df is None:
        return
    errors = df.loc[df[sortida]!=list(referencia)]
    print(f'{len(df)-len(errors)}/{len(df)} mostres correctes.')
    if len(errors):
        print('Primers errors. Es mostren les entrades i la sortida obtinguda.')
        display(errors.filter(regex=r'^(?!dut\.)').head(6))
    return errors.empty
