# Fortsätt här – Eli V4

**Stanna vid stillbild och statisk rigg.** Användaren godkände Eli V4 som enda bildstandard 2026-12-30. Ingen rörelse, video, Pod-start eller betald tjänst är beställd. Läs [beslutet](knowledge/VAL.md), [verifieringen](knowledge/Eli-v4.md) och AGENTS.md.

## Klart

- Backupgrenen [backup/pre-eli-v4](https://github.com/abulfazlsv-design/in-this-town/tree/backup/pre-eli-v4) är verifierad på GitHub vid `a4fd070`. Den innehåller även den avbrutna festivalprototypen. Använd aldrig den grafiken i aktiv produktion.
- `bcb82f0` införde Eli V4. En CPU-bild renderades från den oförändrade Blender-filen. Med projektets NLMeans-filter matchade PNG-filen hela referensen byte för byte. [Mätvärden](benchmarks/eli-v4/comparison.json).
- Båda rollfigurerna har 11 kontroller var i [arbetskopian](assets/Eli-V4-Rig.blend). De 2 179 ursprungliga objekten verifierades efter återöppning. Inga animeringsklipp och inga externa Blender-bibliotek. [Riggkontroll](benchmarks/eli-v4/rig-check.json).
- Användaren har verifierat RTX 4090, krypterad lagring och hämtning före grafikbytet. Ändra inte den fungerande infrastrukturen. Använd bara den nya [V4-imagen och kommandona](knowledge/Docker.md).
- [CPU-mätningen](knowledge/Eli-prestanda.md) är avslutad. Tio bilder per metod gav 39,30 s per bild med Cycles och 27,02 s med Eevee. Endast Cycles matchade referensen. Inga fler CPU-renderingsexperiment.
- [GitHub Actions](https://github.com/abulfazlsv-design/in-this-town/actions/runs/52745140744) byggde och validerade `8260c54` och publicerade benchmark-imagen utan videotest. [Manifestet](benchmarks/eli-v4/ghcr.txt) verifierades anonymt. Startkommando, port 8080, lagring och hämtning är bevarade.
- Nästa tekniska steg efter uttryckligt godkännande av GPU-kostnaden är [RTX 4090 med OptiX](knowledge/Docker.md), statisk Eli-rigg, 150 bilder, 512 × 910, 30 fps. Målet är under 22,50 s inklusive kodning. Kontrollera även referensavvikelse och hämta resultaten. Ingen GPU-tid eller film har beställts. Inga tidigare GPU-tider gäller för Eli.

## Nästa steg först efter ny beställning

1. Kontrollera `git status -sb`, `python3 -m unittest -v` och `python3 dialogue/verify_eli.py`. Det sista återanvänder den sparade råbilden. Rendera inte om referensen i onödan.
2. För en uttryckligen beställd rörelse, arbeta i en ny kopia av riggen. Använd kontrollerna i [Modeller](knowledge/Modeller.md). Munnen är ett stilla leende i originalet. Utvärdera vilouttryck, fotkontakt, hår, armar, läppsynk och kamera innan något längre klipp.
3. En framtida videobeställning kräver separat prov av de två nya figurernas tal och kroppsrörelser. Den nuvarande Rhubarb-kopplingen är förberedd men bara provad med tidsdata i enhetstest. Gör inga röstköp. Benchmark-imagen är publicerad. När video har godkänts kan hela videoprovet genomföras separat.
