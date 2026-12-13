"""Proves del curs. El VHDL sempre s'executa amb el motor del tutorial."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
import re
from IPython.display import display
import matplotlib.pyplot as plt
from motor import simula, cronograma, ghdl
from proves import cicles

casos = {}
segments = [64,121,36,48,25,18,2,120,0,16]

def ports(s):
    return {p.split(':')[0]: int(p.split(':')[1]) if ':' in p else 1 for p in s.split()}

def cas(nom, i, o, model, vectors=None, forma=''):
    casos[nom] = ports(i), ports(o), model, vectors, forma

def ca(x,n=4):
    return x-2**n if x >= 2**(n-1) else x

def pantalla(bits):
    fig,ax=plt.subplots(figsize=(1.1*len(bits),1.6))
    for k,b in enumerate(bits):
        for j,(x,y,u,v) in enumerate([(0,2,1,2),(1,2,1,1),(1,1,1,0),(0,0,1,0),
                                        (0,1,0,0),(0,2,0,1),(0,1,1,1)]):
            ax.plot([x+1.6*k,u+1.6*k],[y,v],lw=5,color='#cc3311' if b[6-j]=='0' else '#ececec')
    ax.axis('off')
    plt.show()

def diagnosi(msg):
    for tipus,patro in [
        ('Amplada o rang','bound check|length|bounds|constraint|out of range|width'),
        ('Sintaxi','missing ";"|unexpected token|expected instead|";" expected'),
        ('Tipus o paquet','overload|type|operator|boolean|literal|match function|convert'),
        ('Interfície o jerarquia','banc.vhd|not bound|cannot associate|not found in library'),
        ('Sintaxi','expected|missing|unexpected|syntax')]:
        if re.search(patro,msg,re.I):
            return tipus
    return 'Compilació o simulació'

def prova(nom,codi,visual=True):
    """Compara mostres estabilitzades. Les pistes són hipòtesis."""
    i,o,model,files,forma=casos[nom]
    if not codi.strip():
        print('Escriu primer la teva descripció VHDL.')
        return
    seq='clk' in i
    vectors=list(files if files is not None else product(*(range(1<<n) for n in i.values())))
    buf=StringIO()
    net=re.sub(r'--[^\n]*','',codi.lower())
    try:
        with redirect_stdout(buf):
            df=simula(codi,nom,i,o,vectors,pas=5 if seq else 10,
                      antic=bool(re.search(r'\bstd_logic_(un)?signed\b|std_logic_arith',net)))
    except (ValueError,KeyError,FileNotFoundError) as err:
        print(buf.getvalue(),err)
        return
    msg=buf.getvalue()
    if df is None or 'not bound' in msg:
        print(diagnosi(msg),'\n',msg)
        return
    if 'warning' in msg.lower():
        avisos=[l for l in msg.splitlines() if 'warning' in l.lower()]
        if avisos and all('@0ms:' in l for l in avisos):
            print('Avís de GHDL a 0 ns abans de l’estabilització. Revisa la primera mostra si falla.')
        else:
            print(msg[:900])
    cos=net.rsplit('architecture ',1)[-1]
    estructura=True
    if forma=='select':
        estructura=bool(re.search(r'\bwith\b[^;]+\bselect\s+z\s*<=',cos))
    if forma=='una':
        bloc=cos.partition('begin')[2].strip()
        estructura=bool(re.match(r'(?:\w+\s*:\s*)?alarma\s*<=',bloc) and bloc.count(';')==2)
    if forma.startswith('map'):
        estructura=len(re.findall(r'\bport\s+map\b',cos))>=int(forma[-1])
    if not estructura:
        print('Enunciat · Revisa l’estructura demanada ('+forma+'). Revisió textual orientativa.')
    estat=0
    errors=0
    primer=0
    for j,(fila,(t,r)) in enumerate(zip(vectors,df.iterrows(),strict=True)):
        if seq:
            estat,z=model(estat,*fila)
        else:
            z=model(*fila)
        if not isinstance(z,tuple):
            z=(z,)
        esperat={p:(x if isinstance(x,str) else format(x%(1<<n),f'0{n}b'))
                 for (p,n),x in zip(o.items(),z,strict=True)}
        mal=[p for p in o if r[p]!=esperat[p]]
        if not mal:
            continue
        if not errors:
            primer=j
        errors+=1
        if errors>2:
            continue
        pista='Funció · Revisa la taula o la codificació.'
        if any('U' in r[p].upper() for p in mal):
            pista='Inicialització · Revisa reset i sortides sense assignar.'
        elif any('X' in r[p].upper() for p in mal):
            pista='Valor indeterminat · Comprova drivers i operands.'
        elif seq:
            if r.get('nrst')=='0' or r.get('rst')=='1' or r.get('reset')=='1':
                pista='Reset · Comprova polaritat, prioritat i si cal esperar el flanc.'
            elif sum(r.get(k)=='1' for k in ('ld','ce','cl','pre','ini','set'))>=2 or (r.get('ld')=='1' and r.get('ce')=='0'):
                pista='Prioritat · Revisa quina ordre preval en aquest flanc.'
            elif r.clk=='0' or (j and df.iloc[j-1].clk==r.clk):
                pista='Sincronització · Revisa si la sortida pot canviar entre flancs.'
            else:
                pista='Funció o cicle · Compara el valor anterior i el capturat al flanc.'
        elif r.get('a','').count('1')>1 and 'prio' in nom:
            pista='Prioritat · Hi ha diverses entrades actives.'
        print(f'{t} ns · {pista}')
        print('Entrades', ' '.join(f'{p}={r[p]}' for p in i))
        for p in mal:
            print(f'  {p} · esperat {esperat[p]} · obtingut {r[p]}')
    print(f'{nom} · {len(df)-errors}/{len(df)} mostres correctes')
    if visual:
        if seq:
            inici=max(0,primer-6) if primer>=22 else 0
            vista=df.iloc[inici:inici+22]
            cols=[p for p in vista if not p.startswith('dut.') or p in
                  ('dut.actual','dut.seguent','dut.acc','dut.resta','dut.ld','dut.ce','dut.fi','dut.qq')]
            cronograma(vista,cols)
        else:
            display(df[list(i)+list(o)].head(10))
    return not errors and estructura

def exporta(fitxers):
    """Escriu en una carpeta nova. No sobreescriu intents anteriors."""
    from tempfile import mkdtemp
    from subprocess import run
    d=Path(mkdtemp(prefix='quartus_',dir='.')).resolve()
    for nom,text in fitxers.items():
        p=d/(nom+'.vhd')
        p.write_text(text,encoding='utf8')
        opcions=['-fsynopsys','-fexplicit'] if re.search(r'std_logic_(un)?signed|std_logic_arith',text,re.I) else []
        r=run([ghdl,'-a','--std=93',*opcions,p.name],cwd=d,capture_output=True)
        if r.returncode:
            print(r.stderr.decode(errors='replace'))
            print('Revisa',p)
            return
    print('Fitxers analitzats per separat amb GHDL a',d)
# 02 · Funcions combinacionals
cas('porta','a b','y',lambda a,b:a&b)
cas('alarma2','a b','y',lambda a,b:a|b)
cas('mig','a b','s c',lambda a,b:(a^b,a&b))
for nom in ('mux','muxexp','muxsel','muxif','muxcase','muxest'):
    cas(nom,'a b s','y',lambda a,b,s:b if s else a)
cas('demux','d s','y:2',lambda d,s:d<<s)
cas('prioritat','a:4','y:2 valid',lambda a:(max(0,a.bit_length()-1),int(a!=0)))
cas('dec','x:2 en','y:4',lambda x,en:en<<x)
cas('cod','a:4','y:2',lambda a:a.bit_length()-1,[(1<<j,) for j in range(4)])
cas('busz','a:2 b:2 ea eb','y:2',lambda a,b,e,f:(''.join(i if i==j else 'X' for i,j in zip(f'{a:02b}',f'{b:02b}')) if e and f else a if e else b if f else 'ZZ'))
cas('bcd7seg','num:4','hex:7',lambda n:segments[n] if n<10 else 127)
cas('xs3','x:4','y:4',lambda x:x+3 if x<10 else 0)
cas('dig','num:4 en','hex:7',lambda x,e:segments[x] if e and x<10 else 127)
cas('suma','a:4 b:4','s:4 carry ov',lambda a,b:(a+b,(a+b)//16,int(not -8<=ca(a)+ca(b)<=7)))
cas('resta','a:4 b:4','r:5',lambda a,b:ca(a)-ca(b))
cas('prod','a:4 b:4','p:8',lambda a,b:ca(a)*ca(b))
cas('major','a:3 b:3','m:3',max)
cas('minim','a:3 b:3 en','m:3',lambda a,b,e:min(a,b)*e)
cas('limita','a:3 b:3','m:3',lambda a,b:min(7,a+b))
cas('fa','a b cin','s cout',lambda a,b,c:((a+b+c)%2,(a+b+c)//2))
cas('sum2','a:2 b:2 cin','s:2 cout',lambda a,b,c:(a+b+c,(a+b+c)//4),forma='map2')
cas('inc2','a:2 en','s:2 cout',lambda a,e:(a+e,(a+e)//4),forma='map1')

# 03 · Cada fila de cicles conté una fase baixa o alta.
dades=cicles([(0,0),(1,1),(1,0),(1,1),(0,1),(1,0),(1,1)])
def mem(q,r,h,d):
    l,f,last=q or (0,0,0)
    l=(d if h else l) if r else 0
    f=(d if h and not last else f) if r else 0
    return (l,f,h),(l,f)
cas('memoria','nrst clk d','nivell flanc',mem,
    [(0,0,0),(0,1,0),(1,0,1),(1,1,1),(1,1,0),(1,0,1),(1,1,0),(1,1,1),(0,1,1),(1,1,1),(1,0,1)])
def bi(nom,ins,outs,patrons,func,obs=lambda q,*x:q):
    def model(q,r,h,*x):
        v=0 if not r else func(q,*x) if h else q
        return v,obs(v,*x)
    cas(nom,'nrst clk '+ins,outs,model,cicles(patrons))
def flanc(pujada):
    def model(q,r,h,d):
        v,last=q or (0,0)
        if not r:
            v=0
        elif h!=last and h==pujada:
            v=d
        return (v,h),v
    return model
for nom,h in [('dff',1),('baixada',0)]:
    cas(nom,'nrst clk d','q',flanc(h),dades+[(1,1,0),(1,0,1),(1,0,0),(1,1,1),(0,1,1),(1,1,1),(1,0,1)])
cas('onehot','estat:3 x','futur:3',lambda e,x:{1:2,2:4,4:4}.get(e,1) if x else 1)
tog=[(0,1,1),(1,1,1),(1,0,1),(1,0,0),(1,1,0),(0,1,1),(1,0,1),(1,0,0),(1,1,0),(0,1,0)]
bi('ambpre','pre d','q',tog,lambda q,p,d:p or d)
bi('toggle','t ce','q',tog+[(1,1,1)]*4,lambda q,t,e:q^(t&e))
bi('jkff','j k','q',tog+[(1,1,1)]*4,lambda q,j,k:1-k if q else j)
bi('srff','s r','q',tog+[(1,1,0),(1,0,1)],lambda q,s,r:0 if r else s or q)
regs=[(0,1,1,1,15,1),(1,0,1,0,9,0),(1,0,0,1,3,1),(1,0,0,0,0,1),
      (1,0,1,1,6,0),(1,1,1,1,7,1),(1,0,1,0,13,1)]+[(1,0,0,1,0,b) for b in (0,1,1,0,0)]+[(0,0,0,0,0,0)]
for nom,mode in [('registre',0),('desp',1),('piso',2)]:
    bi(nom,'cl ld ce d:4 sin','q:4 sout',regs,
       lambda q,c,l,e,d,b,m=mode:0 if c else d if l else q if not e else
       [d,(2*q+b)%16,q//2+8*b][m],lambda q,*x,m=mode:(q,q%2 if m==2 else q//8))
comptes=[(0,1,1,0,3),(1,1,0,0,3),(1,0,1,1,0),(1,0,1,0,0),(1,0,0,1,0),
         (1,1,1,1,1)]+[(1,0,1,1,0)]*18+[(1,0,1,0,0)]*8+[(0,0,0,1,0)]
for nom,n in [('cnt4',4),('cnt6',6)]:
    bi(nom,'ld ce up d:3','q:3 tc',comptes,lambda q,l,e,u,d,n=n:d if l else (q+e*(2*u-1))%n,
       lambda q,l,e,u,d,n=n:(q,int(not l and e and q==(n-1 if u else 0))))
bi('cadena','ce','q:4',[(0,1)]+[(1,int(j not in (3,7,8))) for j in range(24)]+[(0,1)],lambda q,e:(q+e)%16)
paraules=[(0,0)]+[(1,int(x)) for x in '101101110']+[(0,1)]
for bits in product((0,1),repeat=5):
    paraules.extend([(0,0),*((1,b) for b in bits)])
bi('moore','x','z',paraules,lambda q,x:min(q+1,2) if x else 0,lambda q,x:int(q==2))
bi('mealy','x','z',paraules,lambda q,x:x,lambda q,x:q & x)
bi('det101','x','z',paraules,lambda q,x:((0,1),(2,1),(0,3),(2,1))[q][x],lambda q,x:int(q==3))
def resets(q,r,h,d):
    qa,qs=q or (0,'U')
    v=(0 if not r else d if h else qa,(d if r else 0) if h else qs)
    return v,v
cas('resets','nrst clk d','qa qs',resets,dades)
bi('divisor','ce','clkout',[(0,0)]+[(1,1)]*12+[(1,0),(0,1)],lambda q,e:(q+e)%6,lambda q,e:q//3)

# 04 · Camí de dades i protocols
cas('ordena','a:4 b:4','major:4 menor:4',lambda a,b:(max(a,b),min(a,b)))
cas('delta','a:4 b:4','r:4',lambda a,b:abs(a-b),forma='map1')
bi('captura','ld a:4 b:4','q:4',[(0,1,2,4),(1,1,5,4),(1,0,9,1),(1,1,3,14),(1,1,6,6),(0,1,1,2)],
   lambda q,l,a,b:max(a,b) if l else q)
def serie(q,ini,b):
    n,v=q or (0,0)
    if n==0:
        return (3,0) if ini else (0,v)
    return n-1,2*v+b
flux=[(0,0,0)]
for j in range(8):
    flux.extend([(1,1,1),(1,0,j>>2),(1,1,(j>>1)&1),(1,0,j&1),(1,0,1)])
flux.extend([(1,1,0),(1,0,1),(0,1,1)])
def sortserie(q,*x):
    n,v=q or (0,0)
    return v,int(n==0)
bi('receptor','ini sin','p:3 rdy',flux,serie,sortserie)
bi('fases','ini sin','ce fi',flux,serie,lambda q,*x:(int(bool(q and q[0])),int(bool(q and q[0]==1))))
bi('serial3','ini sin','p:3 rdy',flux,serie,sortserie)
casos['serial3']=(*casos['serial3'][:-1],'map1')
def mult(q,ini,a,b):
    n,x,v=q or (0,0,0)
    if n:
        return n-1,x,v+x
    return (b,a,0) if ini else (0,x,v)
ops=[(0,0,0,0)]
for a,b in [(3,2),(4,0),(0,5),(15,15),(9,1),(1,9)]:
    ops.append((1,1,a,b))
    ops.extend((1,int(j==1 and j<b),7,8) for j in range(b+2))
ops.extend([(1,1,9,4),(1,0,1,1),(0,1,4,5)])
bi('multi','ini a:4 b:4','res:8 rdy',ops,mult,lambda q,*x:((q or (0,0,0))[2],int(not q or not q[0])))
bi('acum','cl ld a:4 b:4','res:8',[(0,0,0,0,0),(1,1,1,2,5),(1,0,1,9,9),(1,0,0,6,6),(1,0,1,9,9),(1,0,1,9,9),(1,1,1,5,4),(1,0,1,0,2)],
   lambda v,c,l,a,b:0 if c else v+l*a*b)
def escalar(q,ini,d):
    n,x,v=q or (0,0,0)
    if not n:
        return (6,0,0) if ini else (0,0,v)
    return (n-1,d,v) if n%2==0 else (n-1,0,v+x*d)
flux6=[(0,0,0)]
for serie6 in [(1,2,3,4,5,6),(9,)*6,(0,9,0,0,2,0),(8,1,7,2,6,3)]:
    flux6.append((1,1,0))
    flux6.extend((1,int(j==2),d) for j,d in enumerate(serie6))
    flux6.append((1,0,7))
flux6.extend([(1,1,0),(1,0,4),(0,0,0)])
bi('escalar','ini din:4','res:8 rdy',flux6,escalar,lambda q,*x:((q or (0,0,0))[2],int(not q or not q[0])))

# 05 · Problemes i controls
cas('gray','x:3','y:3',lambda x:x^(x>>1))
cas('tria','a b s','y z',lambda a,b,s:(a if s else b,s))
cas('cosa','a:2 b:2 d:2','e:2',lambda a,b,d:(a&~b)+d)
cas('priority','a:4','y:4',lambda a:1<<(a.bit_length()-1) if a else 0)
cas('control','x y z','t s',lambda x,y,z:(x&y,y if z else x&y))
cas('fctrl','a:4 b:4','cy:4 stop copy',lambda a,b:(a-b,int(a==b),int(a>b)),list(product(range(10),repeat=2)))
cas('bin7seg','num:4','des:7 uni:7',lambda n:(121 if n>=10 else 127,segments[n%10]))
def alu(x,m,c):
    v=(-(x&7) if x>=8 else x) if m else ca(x)
    return -v if c else v
cas('operacio','x:4 mis_nca2 c_op','r:4',alu)
cas('temperatura','temp:6','dig1:7 dig0:7',
    lambda t:(63 if ca(t,6)<0 else 127 if t<10 else segments[t//10],segments[abs(ca(t,6))%10]),
    [(t%64,) for t in range(-9,30)])
llindars=[(0,0,0,0,0),(255,255,255,255,255),(0,0,0,0,255)]
for j in range(4):
    for x in [0,1,7,127,128,200,254,255]:
        for y in [0,max(x-1,0),x,min(255,x+1),255]:
            fila=[0]*4+[y]
            fila[j]=x
            llindars.append(tuple(fila))
llindars.extend((j,(j*71)%256,(j*13)%256,(j*23)%256,(j*37)%256) for j in range(256))
cas('comb_sys','xa:8 xb:8 xc:8 xd:8 xr:8','alarma',lambda a,b,c,d,r:int(max(a,b,c,d)>=r),llindars,'una')
def preset(q,reset,h,s,d):
    v=0 if reset else 1 if s else d if h else q
    return v,v
cas('dfflop','reset clk set d','q',preset,cicles([(1,1,1),(0,0,0),(0,1,0),(0,0,1),(1,0,1),(0,0,0),(0,1,0)]))
bi('noseke','ce','l5 e5 g5',[(0,1)]+[(1,int(j not in (4,6,11))) for j in range(16)]+[(0,0)],lambda q,e:(q+e)%10,lambda q,e:(int(q<5),int(q==5),int(q>5)))
bi('st_machine','x','z',paraules,lambda q,x:((0,2),(0,2),(1,3),(3,1))[q][x],lambda q,x:int(q in (1,3) or x))
casos['st_machine']=(*casos['st_machine'][:-1],'select')
def mac(q,ini,x):
    n,a,b,r=q or (0,0,0,0)
    if n==0:
        return (1,ca(x),0,r) if ini else (0,0,0,r)
    if n==1:
        return (2,a,ca(x),r)
    return (0,0,0,a*b+ca(x))
macv=[(0,0,0)]
for a,b,c in [(8,8,7),(8,7,8),(15,15,15),(0,6,8),(7,7,7),(2,3,4)]:
    macv.extend([(1,1,a),(1,1,b),(1,0,c),(1,0,0)])
macv.extend([(1,1,5),(0,0,0)])
bi('mac','ini din:4','res:8 rdy',macv,mac,lambda q,*x:((q or (0,0,0,0))[3],int(not q or not q[0])))
cas('pols','nkey','actiu',lambda n:1-n)
for nom,valor in [('menor_ca2',ca),('menor_nat',int)]:
    cas(nom,'a:4 b:4','z',lambda a,b,f=valor:int(f(a)<f(b)),[(15,1),(3,4),(8,7),(9,9)])

# 06 · Casos reservats
cas('dist','a:3 b:3','r:3',lambda a,b:abs(a-b))
cas('dcsr','dx:3 dy:3 fitxa','mok',lambda x,y,f:int((bool(x)^bool(y)) if f else x==y and x!=0))
cas('nucli_p1','xi:3 yi:3 xf:3 yf:3 fitxa','mok',
    lambda x,y,u,v,f:int(((x==u)^(y==v)) if f else abs(x-u)==abs(y-v) and x!=u),forma='map3')
cas('tecla','nkey keycode:4','bcd ast coi',lambda n,k:(int(not n and k<10),int(not n and k==14),int(not n and k==15)))
def teclat(q,n,k):
    show,a,b=q or (0,0,0)
    if n: return show,a,b
    if k==14:return 0,a,b
    if k==15:return 1,a,b
    return (0,k,a) if not show and k<10 else (show,a,b)
tecles=[(0,1,0)]
for k in [14,1,5,2,3,15,7,14,9,13,9,15,14,0,8,15]:
    tecles.extend([(1,0,k),(1,1,15)])
tecles.extend([(0,0,9),(1,0,15)])
def resultat(q,*x):
    show,a,b=q or (0,0,0)
    return a,b,show,(16*(a*b//10)+a*b%10) if show else 255
bi('calcul','nkey keycode:4','opa:4 opb:4 show res:8',tecles,teclat,resultat)
casos['calcul']=(*casos['calcul'][:-1],'map1')
def escsign(q,ini,d):
    dades,valor=q or ((),0)
    if not dades and not ini:return (),valor
    dades+= (ca(d,3),)
    if len(dades)==6:
        return (),sum(a*b for a,b in zip(dades[::2],dades[1::2]))
    return dades,valor
trames=[(0,0,0)]
for t in [(4,4)*3,(4,3)*3,(0,1,3,7,5,6),(1,2,3,0,0,1),(7,7)*3]:
    trames.extend((1,int(j in (0,3)),x) for j,x in enumerate(t))
    trames.append((1,0,5))
trames.extend([(1,1,4),(1,0,1),(0,0,0)])
bi('vectorial','ini din:3','res:7 rdy',trames,escsign,lambda q,*x:((q or ((),0))[1],int(not q or not q[0])))
