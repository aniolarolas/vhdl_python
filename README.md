# Disseny Digital · VHDL amb Jupyter

Fes doble clic a **Obre.cmd** i mantén oberta la consola mentre treballes. Si Jupyter et demana un nucli, tria Python 3. També pots executar `Obre.cmd` des d'Anaconda Prompt en aquesta carpeta. Desa amb Ctrl+S i atura el servidor amb Ctrl+C a la consola.

## Ruta de preparació del laboratori

Tria el quadern a la llista de Jupyter. Comença pel 02 si ja saps executar una cel·la. En una sessió nova executa primer la preparació. Escriu només dins les triples cometes. Després d’un canvi torna a executar la cel·la VHDL i la de comprovació. Si el bloc és jeràrquic, executa els subblocs abans del top-level.

| Quadern | Què practiques | Quan passar al següent | Reptes |
|---|---|---|---:|
| [01 · Tutorial](01_Tutorial.ipynb) | Flux de treball | Saps llegir un error i canviar un estímul | 3 |
| [02 · Combinacional](02_Disseny_Combinacional.ipynb) | De portes a jerarquia, displays i CA2 | Saps justificar l’amplada del resultat i connectar dos FA | 12 |
| [03 · Seqüencial](03_Disseny_Sequencial.ipynb) | Biestables, registres, comptadors i FSM | Predius el valor abans i després del flanc i controles el reset | 11 |
| [04 · Sistemes](04_Disseny_de_Sistemes.ipynb) | UC i DP, protocols i acumulació | Pots explicar cada càrrega i la latència de la transacció | 6 |
| [05 · Problemes UPC](05_Problemes_UPC.ipynb) | Dossiers i controls 2024–26, final QP26 | Repares el circuit i argumentes la causa sense mirar el solucionari | 15 |
| [06 · Simulacres](06_Simulacres_Laboratori.ipynb) | Tres dissenys nous, amb cada vegada menys ajuda | Integres, exportes, sintetitzes i contrastes l’RTL amb l’esquema | 6 |

**Primera sessió** · Obre el 02 i fes fins a `mig`. Primer prediu les quatre files d’entrada. A `alarma2` repara la porta i comprova les dues files en què només hi ha un sensor actiu. A `mig` dibuixa els dos fils de sortida abans d’escriure VHDL.

**Si tens poc temps** · Prioritza els blocs imprescindibles del 02 i 03. Després treballa receptor i escalar al 04. Al 05 comença per 2b.1, 2b.5, 3.3 i 3.19. Reserva el 06 fins que puguis treballar sense les plantilles. Els simulacres tenen protocols docents propis. No s’assumeix un format oficial de l’examen.

### Correspondència amb material/

- **02** segueix T1 v300, T2 v400 i T2b v209, sobretot comportament i estructura. L’apèndix A de *Digital Systems* completa la sintaxi. LAB 0 i LAB 1 fixen la convenció del display i l’estil modular.
- **03** pren les FSM i els blocs síncrons de T3 v401. Les pàgines 264–266 de `teo.pdf` complementen els registres de desplaçament. Es recupera la sensibilitat dels processos del 02.
- **04** integra LAB 1–3, el producte escalar de QP24, el multiplicador de QT24 i el receptor de QP25. Treballa la separació UC/DP present també a QT25 P3. El tema 4 oficial és CMOS i queda fora d’aquest recorregut de VHDL.
- **05** identifica la font a cada repte. T1 v300 1.7, T2 v400 2.2, T2b v120 2b.1/5/9, T3 v401 3.3/18/19, controls QP24 P2, QT24 P3, QP25 P2, QT25 P4, QP26 P2d i final QP26 P1. Els números de pàgina són del PDF quan no s’indica diapositiva.
- **06** reserva el sistema complet d’escacs de LAB 1, la calculadora de LAB 2 i la variant CA2 del producte escalar del final QP24. El guió de LAB 0 orienta el trasllat a Quartus.

### Interpretar l’autocorrecció

`proves_curs.py` reutilitza `motor.simula` i `motor.cronograma`. GHDL executa el disseny. Python calcula les referències de les proves. Quan hi ha un error, compara les entrades i el valor esperat amb el real en les dues primeres mostres incorrectes. Si la primera queda més enllà de la finestra inicial, el gràfic es desplaça fins al seu entorn. El temps imprès correspon a la mostra, no al flanc. Un avís a 0 ns pot provenir d’operands encara desconeguts durant l’arrencada.

Els enunciats de depuració fallen expressament. Els errors de compilació mantenen el diagnòstic de GHDL. La classificació i les pistes són orientatives. Les proves de comportament admeten arquitectures equivalents. Les comprovacions de forma compten instàncies o reconeixen una assignació i un with/select en casos concrets. No poden demostrar la topologia, la qualitat d’un diagrama, la sensibilitat completa ni l’absència de latches. Revisa aquests punts al codi i a l’RTL Viewer. Els assajos seqüencials i els busos grans fan servir mostres seleccionades. Les equivalències del MUX només cobreixen entrades binàries.

### Verificació del curs

S’han executat 02–06 amb nuclis nets, amb les plantilles i amb respostes de referència separades. GHDL 6.1.0, VHDL-93. S’han contrastat variants equivalents i errors provocats de sintaxi, tipus, amplada, signe, flanc, prioritat, inicialització i estructura. Les solucions temporals queden fora dels notebooks.

A 06, modifica `tria` a l’última cel·la per exportar el teu disseny. La carpeta `quartus_…` es crea localment amb un fitxer per unitat. Els projectes de referència de nucli_p1, calcul i vectorial han superat Analysis & Synthesis a **Quartus II 9.1 SP2** per a EP2C35F672C6. La calculadora ha generat set avisos d’optimització de nodes. Queden pendents Quartus II 9.2, ajust físic, temporització, assignació de pins i prova en placa. Els resultats de referència no validen automàticament els teus canvis.

## 01_Tutorial.ipynb

Comença amb el semisumador guiat. Practica com triar entrades, interpretar el temps i verificar sortides. Després prova el multiplexor, el comptador i la màquina de Moore. Per crear un rellotge amb `cicles(patrons)`, consulta la secció 3.

Executa el quadern de dalt a baix amb Maj+Retorn. L'exemple resolt ha de donar 4/4 a les dues sortides. Les plantilles inicials fallen expressament. Edita el VHDL, executa la cel·la modificada i repeteix la verificació. Els errors de circuit.vhd compten des de la primera línia del text VHDL. Si falla banc.vhd, revisa els noms, sentits i amplades dels ports.

Els objectius són 512/512 per al multiplexor, 272/272 per al comptador i 406/406 per al detector. Consulta `tm`, `tc` i `tf` per inspeccionar les simulacions. Per exemple, `cronograma(tc.iloc[2:14], ['clk','ce','q','dut.qq'])` amplia sis cicles.

## Proves pròpies

`simula(codi, entitat, entrades, sortides, vectors, pas=10, antic=False)` genera un banc temporal i executa GHDL en VHDL-93. Escriu els noms dels ports en minúscules. Les amplades indiquen std_logic per a un bit i std_logic_vector(n-1 downto 0) per a la resta. Cada tupla conté enters sense signe en ordre d'entrada. Per a circuits seqüencials inclou el rellotge explícitament. `taula` enumera totes les combinacions, reserva-la per a poques entrades.

Els temps són en ns. Es llegeix una mostra del VCD per pas, 1 ns abans del final. El dibuix estén la mostra a tot l'interval. No permet mesurar retards ni polsos breus. Els senyals interns visibles del primer nivell apareixen amb el prefix dut. Els tipus enumerats no apareixen. Una comprovació correcta només valida els estímuls provats. El tutorial 01 només s’ha validat amb GHDL.

## Instal·lació

Aquest equip ja té Python 3.13 d'Anaconda amb notebook, ipykernel, pandas i matplotlib. En un altre entorn es poden instal·lar amb `python -m pip install notebook ipykernel pandas matplotlib`. No cal Cocotb.

GHDL 6.1.0 mcode està a `.tools/ghdl/bin/ghdl.exe`. La carpeta local `.tools/` queda fora del repositori. Després de clonar-lo, descarrega [GHDL mcode 6.1.0 per a Windows](https://github.com/ghdl/ghdl/releases/download/v6.1.0/ghdl-mcode-6.1.0-ucrt64.zip) i extreu el ZIP a `.tools/ghdl` o instal·la GHDL al PATH. El motor activa -fsynopsys i -fexplicit només amb antic=True. Per a numeric_std fes servir el mode normal. El lector de PDF de .tools/pdf només s'ha fet servir per consultar els apunts.
