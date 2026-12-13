# Disseny Digital · VHDL amb Jupyter

Fes doble clic a **Obre.cmd** i mantén oberta la consola mentre treballes. Si Jupyter et demana un nucli, tria Python 3. També pots executar `Obre.cmd` des d'Anaconda Prompt en aquesta carpeta. Desa amb Ctrl+S i atura el servidor amb Ctrl+C a la consola.

## 01_Tutorial.ipynb

Comença amb el semisumador guiat. Practica com triar entrades, interpretar el temps i verificar sortides. Després prova el multiplexor, el comptador i la màquina de Moore. Per crear un rellotge amb `cicles(patrons)`, consulta la secció 3.

Executa el quadern de dalt a baix amb Maj+Retorn. L'exemple resolt ha de donar 4/4 a les dues sortides. Les plantilles inicials fallen expressament. Edita el VHDL, executa la cel·la modificada i repeteix la verificació. Els errors de circuit.vhd compten des de la primera línia del text VHDL. Si falla banc.vhd, revisa els noms, sentits i amplades dels ports.

Els objectius són 512/512 per al multiplexor, 272/272 per al comptador i 406/406 per al detector. Consulta `tm`, `tc` i `tf` per inspeccionar les simulacions. Per exemple, `cronograma(tc.iloc[2:14], ['clk','ce','q','dut.qq'])` amplia sis cicles.

## Proves pròpies

`simula(codi, entitat, entrades, sortides, vectors, pas=10, antic=False)` genera un banc temporal i executa GHDL en VHDL-93. Escriu els noms dels ports en minúscules. Les amplades indiquen std_logic per a un bit i std_logic_vector(n-1 downto 0) per a la resta. Cada tupla conté enters sense signe en ordre d'entrada. Per a circuits seqüencials inclou el rellotge explícitament. `taula` enumera totes les combinacions, reserva-la per a poques entrades.

Els temps són en ns. Es llegeix una mostra del VCD per pas, 1 ns abans del final. El dibuix estén la mostra a tot l'interval. No permet mesurar retards ni polsos breus. Els senyals interns visibles del primer nivell apareixen amb el prefix dut. Els tipus enumerats no apareixen. Una comprovació correcta només valida els estímuls provats. No s'ha verificat la síntesi a Quartus.

## Instal·lació

Aquest equip ja té Python 3.13 d'Anaconda amb notebook, ipykernel, pandas i matplotlib. En un altre entorn es poden instal·lar amb `python -m pip install notebook ipykernel pandas matplotlib`. No cal Cocotb.

GHDL 6.1.0 mcode està a `.tools/ghdl/bin/ghdl.exe`. La carpeta local `.tools/` queda fora del repositori. Després de clonar-lo, descarrega [GHDL mcode 6.1.0 per a Windows](https://github.com/ghdl/ghdl/releases/download/v6.1.0/ghdl-mcode-6.1.0-ucrt64.zip) i extreu el ZIP a `.tools/ghdl` o instal·la GHDL al PATH. El motor activa -fsynopsys i -fexplicit només amb antic=True. Per a numeric_std fes servir el mode normal. El lector de PDF de .tools/pdf només s'ha fet servir per consultar els apunts.
