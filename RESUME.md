# Fortsätt här – Eli V4

## Aktuellt · Me No Fat, Me Fluffy · 2027-01-01

Grafiken är godkänd. [Hela animationen](shots/fluffy/Silent.blend) är bakad för 50 sekunder och 1 500 rutor. Den tidigare Fluffy.blend har bara grafikproven. Den privata Blender-filen med arbetsmix ligger i local/fluffy/cut03/Episode.blend. Se [Obsidian](knowledge/Me-No-Fat-Me-Fluffy.md) och [överlämning till ChatGPT](shots/fluffy/RTX4090.md).

Nästa steg är de tolv verkliga rösttagningarna, ordtiderna och rörelsegranskning. Behåll originalmemet och musiken. Inga ersättningsröster. Starta inte RunPod från Codex. ChatGPT ansvarar för GPU och kostnadskontroll. 57 tester godkända, V4-original verifierat. Ingen GPU-körning eller slutlig MP4 ännu.

## The Forgotten Job · 40 sekunder

[Manus, budget, ljud och kommandon](knowledge/The-Forgotten-Job.md). Använd arbetsversionen i `shots/forgotten` och privat `local/forgotten/cut03/Episode.blend`. Musiken ligger under local/forgotten tillsammans med voice-plan.json. För en annan miljö finns dessa två filer i Forgotten-Privat.zip. Behåll mappstrukturen. Läs beslutet i knowledge/VAL.md. Skapa inga ersättningsröster och starta aldrig GPU för arbetsversionen.

49 ordinarie och fyra nya tester godkända. Originalet verifierat. Rösttagningar, verifiering med riktigt tal, liveöverföring, GPU och slutlig MP4 återstår. Inga krediter använda i den här miljön. Ansluten ChatGPT-miljö måste kontrollera priser, köra automatiseringen och stoppa vid fel. Ingen Docker-ombyggnad behövs.

## The Last 100 Words · 120 sekunder

[Obsidian, ljudlista och GPU-kommando](knowledge/The-Last-100-Words-120.md) · [13 inspelningar](shots/last100/episode/recordings.csv) · [Scenkontroll](shots/last100/episode/timing.json)

Den privata produktionskopian är Last100-Cycles-Privat.zip. Alla 13 inspelningar är integrerade och verifierade. Återställ privat local/ från paketet om det saknas. Öppna local/feature/master/Episode.blend. Tidigare HTML och paketet Last100-120-Privat.zip saknar slutrösterna. Föregående utkast finns vid `a8a8c6b`.

49 lokala tester godkända. Tre riktiga Cycles-bilder finns i knowledge/Last100. Bilderna och en GPU-slutrendering av version `84a662b` är godkända enligt [beslutet](knowledge/VAL.md). Jobbet `last100-final-01` har inte startats här. Molnmiljön saknar ansluten RunPod-åtkomst. Innan start, kontrollera att jobbet inte redan körs eller har sparats. Säkerställ privat överföring av mixen, befintlig krypterad lagring, ny hämtningskod och stopp efter verifierad lagring och hämtning. Använd kommandot på avsnittssidan utan utkastflagga. Ingen slutlig MP4 finns ännu. Kontrollera den färdiga filens rörelser, munformer, ränder och ljud innan publicering. Inga nya röstköp eller prestandatester behövs.

[Öppningen](knowledge/The-Last-100-Words.md) finns kvar på [backupgrenen](https://github.com/abulfazlsv-design/in-this-town/tree/backup/last100-opening-2bf17b2) vid `2bf17b2`. Den tidigare MP4-filen har lämnats av användaren.

## Klart

- Backupgrenen [backup/pre-eli-v4](https://github.com/abulfazlsv-design/in-this-town/tree/backup/pre-eli-v4) är verifierad på GitHub vid `a4fd070`. Den innehåller även den avbrutna festivalprototypen. Använd aldrig den grafiken i aktiv produktion.
- `bcb82f0` införde Eli V4. En CPU-bild renderades från den oförändrade Blender-filen. Med projektets NLMeans-filter matchade PNG-filen hela referensen byte för byte. [Mätvärden](benchmarks/eli-v4/comparison.json).
- Båda rollfigurerna har 11 kontroller var i [arbetskopian](assets/Eli-V4-Rig.blend). De 2 179 ursprungliga objekten verifierades efter återöppning. Inga animeringsklipp och inga externa Blender-bibliotek. [Riggkontroll](benchmarks/eli-v4/rig-check.json).
- Användaren har verifierat RTX 4090, krypterad lagring och hämtning före grafikbytet. Ändra inte den fungerande infrastrukturen. Använd den befintliga [V4-imagen](knowledge/Docker.md) med de nya kommandona i [Hälsningen](knowledge/Halsningen.md).
- [CPU-mätningen](knowledge/Eli-prestanda.md) är avslutad. Tio bilder per metod gav 39,30 s per bild med Cycles och 27,02 s med Eevee. Endast Cycles matchade referensen. Inga fler CPU-renderingsexperiment.
- [GitHub Actions](https://github.com/abulfazlsv-design/in-this-town/actions/runs/52745140744) byggde och validerade `8260c54` och publicerade benchmark-imagen utan videotest. [Manifestet](benchmarks/eli-v4/ghcr.txt) verifierades anonymt. Startkommando, port 8080, lagring och hämtning är bevarade.
- [RTX 4090-provet](knowledge/Eli-prestanda.md) är slutfört enligt användaren. Eli V4, 512 × 910, 30 fps, Cycles OptiX med 36 samplingar och tre studsar gav **150 rutor på 29,89 s, 0,199 s per färdig bild**. Det är över målet på under 0,15 s. Upprepa inte provet. Det gäller den statiska scenen.
- `48b116f` innehåller [Hello.blend](shots/hello/Hello.blend), källkod, [kontrollrapport](shots/hello/timing.json) och startkommando. Den andra förbipasserande delar data med Crowd. Alla tre figurer har stängd mun. 38 lokala tester godkända. Alla 150 bildrutor kontrollerade i Blender utan rendering.

## Tidigare arbetsgång för Hälsningen

1. Använd [Hälsningen](knowledge/Halsningen.md) med befintlig V4-image. Kör inte det gamla statiska benchmark-kommandot. Ingen ny GHCR-version behövs.
2. Efter uttryckligt tillstånd för GPU-tid, kör enbart den fem sekunder långa scenen med OptiX. Verifiera krypterad lagring och hämta MP4, mätvärden och manifest på port 8080. Kontrollera stopp i RunPod.
3. Granska steg, vinkning, blinkningar, kamera och eventuella överlappningar visuellt före längre produktion. Mät animationens verkliga kostnad separat från den statiska tiden. Ändra inte grafik eller kvalitetskrav utan godkännande.

## Hälsningen 2026-12-30 – uppstart blockerad

[Automatisk start](automation/hello.sh) finns och är simulerat testad enligt [guiden](knowledge/Halsningen.md). En godkänd RTX 4090 i Secure Cloud med 8080/http och schemalagt stopp kunde inte hämta hela imagen 8260c54. Tre lager visade Downloading och Retrying. Containern blev aldrig redo och skriptet kördes inte på GPU. Podden stoppades manuellt inom tidsgränsen och EXITED verifierades. Ingen MP4. Försök inte igen utan nytt kostnadsgodkännande. Prioritera en annan värd eller region och kontrollera hämtningen innan fler renderingsändringar.
