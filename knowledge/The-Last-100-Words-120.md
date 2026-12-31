# The Last 100 Words · 120 sekunder

[[Start]] · [[VAL]] · [[The-Last-100-Words|Öppningen]] · [Ljudlista](../shots/last100/episode/recordings.csv) · [Blenderkontroll](../shots/last100/episode/timing.json)

## Produktionsversion · 31 december 2026

**Alla 13 inspelningar är integrerade.** Användaren har godkänt de tre bilderna och en slutrendering av `84a662b` enligt [[VAL]]. Jobbet väntar på RunPod-åtkomst. Ingen ny betald tjänst har använts. Den färdiga MP4-filen, kontroll av ljud och bild i rörelse samt publiceringsbeslut återstår.

![Gatan](Last100/Cycles-54.png)
![Skolan](Last100/Cycles-811.png)
![Eli på sjukhuset](Last100/Cycles-3398.png)

De tre bilderna kommer från Blender 4.3.2, Cycles CPU i 540 × 960 med 36 samplingar, tre studsar och det ordinarie NLMeans-filtret. De visar ruta 54, 811 och 3398. Gatubilden togs före inläggningen av rösterna efter 15 sekunder. Öppningens ljud, scen och tidpunkter är bevarade. HTML-filen från första utkastet är inaktuell.

Öppna `local/feature/master/Episode.blend` i privata paketet för redigering. GPU-jobbet använder `shots/last100/episode/Silent.blend` och den privata mixen `local/feature/master/dialogue.wav`. Förvara hela paketet privat. GitHub innehåller animeringen utan ljud, kod, tidsplan, kontrollresultat och stillbilder. Se [[VAL]].

## Klippning och rörelse

| Tid | Handling |
|---|---|
| 0–15 s | Nio ord, fallet, stadsbilden, Prince med 8 472 193 ord och Elis reaktion. Den tidigare ljudmixen behålls. |
| 15–30 s | Eli beställer med handen, nickar till kassören och visar sin femårsplan för klassen. |
| 30–45 s | Mobilens besked, språngmarschen och sjukhusentrén. Mammas räknare visar 1. |
| 45–60 s | Läkaren, maskinen och priset för att ge bort ord. |
| 60–75 s | Journalen och återblicken. Mamma ger sin nyfödda son fem miljoner ord. |
| 75–90 s | Lappen, fotbollen, kramen, valet av 99 och mammans protest. |
| 90–105 s | Överföringen lämnar Eli med ett ord. Mamma får 100. Hon omfamnar honom och har 95 efter sin fråga. |
| 105–120 s | Jay kommer in och ger bort en miljon. Eli har 1 000 001, sedan 999 998 efter tre ord. Snabb inzoomning till sista reaktionen. |

V4-originalfilerna är orörda. Scenkopian har tolv roller, sex omplacerade fasader, trottoarer, övergångsställen, butiker, lyktor, träd och bilar. Inomhusmiljöer och fotbollsplan ligger i samma projekt. Räknarna följer huvudena i kamerans koordinater. Pålagd text undviker krockar, skymda ansikten i två motbilder och närbilder på telefon och journal. Tal i berättarspåret kostar inga ord.

## Ljud och synk

Den tidigare mixens första 720 000 ljudprov är oförändrade. Därefter används de 13 individuella MP3-filerna i Last100-Audio.zip, med verifierade kontrollsummor, 181 ordstarter från ElevenLabs och 74 lokala ljudeffekter. Arkivets alternativa samlingsspår används inte, så rösterna dubbleras inte. Nio berättarklipp med ”in this town” och fyra separata repliker. Mixen har 5 760 000 ljudprov vid 48 kHz, uppmätt −19,5 LUFS och −0,5 dBTP. Varje klipp har fast nivåjustering utan tidssträckning. Mamman behövde cirka +10 dB.

Rhubarb 1.14.0 använde separata PCM-kopior för alla fyra repliker. Vilopauser stänger munnen. Räknarna följer talarens egna ordstarter. Starttiderna för läkaren, födelsen, gåvan, vännen och Eli justerades från ljudpaketets förslag för att passa bildklippen. Tabellen anger slutlig placering. MP3-filer har samma basnamn som manusets WAV-platser.

| Fil | Roll | Start | Slut |
|---|---|---|---|
| 01_life.mp3 | in this town | 00:15.25 | 00:28.77 |
| 02_call.mp3 | in this town | 00:30.50 | 00:36.02 |
| 03_discovery.mp3 | in this town | 00:45.10 | 00:51.42 |
| 04_doctor.mp3 | Doctor | 00:51.55 | 00:54.11 |
| 05_catch.mp3 | in this town | 00:54.45 | 00:59.65 |
| 06_file.mp3 | in this town | 01:00.30 | 01:06.06 |
| 07_birth.mp3 | in this town | 01:08.00 | 01:13.92 |
| 08_memories.mp3 | in this town | 01:15.40 | 01:21.48 |
| 09_gift.mp3 | in this town | 01:30.80 | 01:35.12 |
| 10_mother.mp3 | Mother | 01:40.00 | 01:41.52 |
| 11_friend.mp3 | Friend (Jay) | 01:46.06 | 01:48.22 |
| 12_eli.mp3 | Eli | 01:52.45 | 01:53.89 |
| 13_end.mp3 | in this town | 01:54.80 | 01:59.44 |

## Godkänd slutrendering på RTX 4090

Använd den befintliga V4-imagen enligt [[Runpod-start]]. Packa upp den privata kopian på temporär, skyddad lagring med ägare UID 10001 och katalogläge 0700. Lägg aldrig okrypterade ljudfiler på nätverksvolymen. Kontrollera att `town storage-check` visar encrypted och att HTTPS-tjänsten på port 8080 fungerar med ny hämtningskod. Från den privata projektroten startar följande kommando renderingen på en redan godkänd Pod.

```bash
python3 -I shots/last100/episode/run.py last100-final-01
```

3 600 bilder, 30 fps, 540 × 960, Cycles OptiX, 36 samplingar och tre studsar. FFmpeg 7.1.5, fyra parallella NLMeans-arbetare, x264 fast CRF 8 och AAC. Byte av jobbnamn krävs vid omkörning. Kommandot startar ingen server och begär i sig inget autostopp. Kontrollera Podens stopp och eventuell separat autostoppsinställning. Den befintliga storleksgränsen är 512 MiB. Slutlig storlek och körtid är okända.

Hämta via **Connect → HTTP 8080** med jobbnamnet `last100-final-01`, den privata koden och `Dialogue.mp4`. För automatisk hämtning till en separat betrodd dator med Python 3, starta detta under renderingen från samma projektversion och byt PODID mot riktigt id. Ange hämtningskoden i det dolda fältet. Inkludera inga hemligheter i kommandot.

```bash
python3 -I shots/last100/episode/fetch.py PODID last100-final-01 Last100.mp4
```

Klienten frågar den befintliga HTTPS-tjänsten efter manifestet i upp till 30 minuter. Den kontrollerar scen, antal rutor, renderare och kontrollsummor innan filen sparas. Tjänsten behöver vara igång vid hämtningen. Klienten påverkar inte Podens drift. Varken publik uppladdning eller automatisk publicering ingår.

## Verifiering

- 49 lokala tester godkända. Blender öppnade de två sparfilerna. Privat mix verifierad byte för byte. Den publika filen saknar ljud. Startkontroll med den riktiga mixen avbröts före GPU-anrop. Hämtningen testades med simulerade svar, inklusive korrupt innehåll.
- 43 200 kontroller av munform och synlighet mot ljudsignalerna för 12 roller över 3 600 rutor. 159 extra stickprov kring klipp och överföringar. Kontroll av 656 par bildrutor med planterade fötter gav högst 0,000062 Blender-enheters förflyttning hos stödjande vrist. Detta avgör inte hur alla gester upplevs i rörelse.
- Kameraföljande räknare använder gradvis skalning och tar hänsyn till föregående placering. Alla 5 891 valda placeringar fick plats. 2 306 bildrutor med undertexter. En separat bit tegelvägg följde tidigare med fel hus. Kontroll av fasaderna inklusive tak gav minst 0,833 enheters mellanrum.
- Den gamla filmen var progressiv. Små hopp vid blockgränser i H.264 var en mätbar källa till ränder. Vid samma indata för tre bildprov sjönk radfelet vid var sextonde rad i jämna områden från 0,717/0,467/0,492 med öppningens CRF 15 till 0,512/0,346/0,372 med nya profilen. Värdena är medelabsolut skillnad mellan komprimeringsfel i intilliggande rader i 8-bitars luma där ursprungsskillnaden är under 5. Gata, klassrum och kram användes för mätningen. Kontrollera rörelse, blockmönster och läppsynk i färdig MP4 före publicering.

## Ny arbetskopia om redigering behövs

Behåll nuvarande master. I det privata paketet finns de kontrollerade MP3-filerna och ordtiderna redan under `local/feature/voices`. Endast om katalogen saknas, importera användarens paket med `python3 shots/last100/episode/recordings.py /sökväg/Last100-Audio.zip`. Den tidigare privata öppningen i `local/words/master` måste finnas. Använd ett nytt namn för varje tagning.

```bash
d=shots/last100/episode
w=local/feature/take02
python3 "$d/soundtrack.py" take02
blender -b -Y assets/Eli-V4-Rig.blend --python-exit-code 1 -P "$d/build.py" -- "$w"
blender -b -Y "$w/Episode.blend" --python-exit-code 1 -P "$d/check.py"
blender -b -Y "$w/Silent.blend" --python-exit-code 1 -P "$d/check.py"
```

Efter granskning, byt privat master och motsvarande publika Silent.blend och timing.json tillsammans. Originalen och äldre tagningar ska sparas separat.
