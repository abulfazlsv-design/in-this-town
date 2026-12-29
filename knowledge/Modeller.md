# Modeller och Mixamo

[[Start]] · [[Skådespeleri]]

| Projektfil | Syfte |
|---|---|
| assets/School-v2.blend | Godkänd animation, bevarad som referens |
| assets/Town-2.blend | Skolscen med Kim och Rio. Dialogmotorn öppnar en kopia och tar bort den gamla lösa rekvisitan. |
| assets/Town-1.blend och Town-3.blend | Bageri med Mira respektive tak med Rio |
| assets/Kim-Rio.blend | Separata Mixamo-förberedda T-poser. Inga inbakade rörelser. |
| dialogue/mixamo.json | Namnmappning för 22 ben per figur |

## För en framtida Mixamo-import

Arbeta i en kopia av Kim-Rio.blend. Importera en tillåten FBX som ett separat källskelett och välj Kim_Rig eller Rio_Rig som mål. Jämför först T-poserna och kontrollera att figurernas framsidor, höftnivå och skala stämmer. Koppla benen via mappningen. Prefixet på målet är mixamorig:. Kontrollera riktningen på armar och ben före bakning av rörelsen. Kontrollera sedan särskilt fotkontakt och rotationer i axlarna.

Riggarna använder stela block. Överarms- och lårben styr därför hela respektive block. Det finns mappade ben för armbåge, knä, hand och fot, men ingen separat deformation där. En verklig Mixamo-FBX och automatisk överföring av rörelser ingår inte i testet. Dialogscenen använder fortfarande originalets leder.

För att återskapa riggarna med automatiskt rotationstest kör du följande i projektroten.

```bash
blender -b assets/Town-2.blend --python-exit-code 1 -P dialogue/rigs.py -- local/riggtest
```
