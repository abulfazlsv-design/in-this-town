# In This Town

**Nästa session** – läs [RESUME.md](RESUME.md) och [prestandamätningarna](knowledge/Molnrendering.md) innan du startar några tester.

På Runpods FUSE-volym, följ [Krypterad lagring och mallinställningar](knowledge/Runpod-start.md). Kontrollera lagringen med `town storage-check` före rendering.

Se [RTX 4090 och kodning](knowledge/Kodning.md) för senaste testresultat och [Runpod](knowledge/Runpod.md) för säker hämtning, volym och automatiskt stopp. [Docker](knowledge/Docker.md) visar hur du kör lokala kontroller.

## Skapa dialog med Kim och Rio

School V2 är godkänd stilreferens. [Börja i den svenska projektguiden](knowledge/Start.md)
eller öppna `knowledge` som ett valv i Obsidian.

```bash
./install_rhubarb.sh
python3 dialogue/produce.py dialogue/example.json local/min-scen --preset preview
```

Byt mappnamn för varje produktion. Filmen heter `local/min-scen/Dialogue.mp4`.
För egna inspelningar, se [Manus och ljud](knowledge/Manus%20och%20ljud.md).
Profilerna finns i [Rendering](knowledge/Rendering.md).

## Äldre arbetsflöden och referensscener


## Kom igång

Kör kommandona i projektets rot med Python 3.10 eller senare, Blender 4.3.2,
FFmpeg 7.1.5 och ffprobe. Inga API-nycklar behövs. Allt arbete sker lokalt.

1. Skapa ett avsnitt med `python3 town.py story local/ett --topic "den blå nyckeln" --seed 7`.
2. Öppna `local/ett/story.json`. Läs och justera replikerna i `text`. Välj ett nytt mappnamn för nästa avsnitt.
3. Kör `python3 town.py still local/ett --frame 8`. Bilden sparas i `local/ett/preview/00008.png`. En sekund motsvarar 30 bildrutor. Första rutan är 1.
4. Kontrollera flera tidpunkter innan du beställer en film. Testa koden med `python3 -m unittest -v`.

Manuset byggs av svenska mallar med en öppning, jakt, paus och vändning.
Ändra seed för att variera plats och händelse. Ämnet används i berättelsen.
Nya föremål och miljöer som nämns i texten behöver modelleras separat.

## Regi

Ändra följande fält i story.json. Behåll dubbla citattecken runt text.

| Fält | Val |
|---|---|
| hero, jacket | Namn och tröjans färg med sex hexadecimala tecken, exempelvis 00A99D |
| seconds | Scenens längd i sekunder. Anpassa till inspelningen. |
| action | jump (hopp), walk (gång), point (peka), wave (vinka) |
| shot | push (åk fram), track (följ), close (närbild), orbit (åk runt) |
| face | shock (överraskad), worry (orolig), happy (glad) |

I scene.py bygger actor figuren, street gatan och pose beräknar rörelsen för varje tidpunkt.
De återanvänds i alla avsnitt. Gången använder två ledade ben med beräknade knävinklar.
Den första scenen börjar mitt i ett hopp. Kameran anpassas när en bild visas.

## Din egen ElevenLabs-röst och valda memes

Lägg en redan exporterad ljudfil och tidsfil i samma mapp som story.json.
Ersätt motsvarande tre fält i manuset med exempelvis följande.

```json
{
  "voice": "rost.mp3",
  "timing": "mun.json",
  "memes": [{"file":"min-bild.png","start":1.2,"end":2.4}]
}
```

Använd bara material du får använda. Välj PNG eller JPEG. Varje bild placeras
på en yta i 3D framför figuren. Tider räknas i sekunder från avsnittets början.
Bilder får inte överlappa. Utan memes används en tom lista. Utan röst sätts
voice och timing till null. Inga filer i local/ skickas till GitHub av standardflödet.

För noggrann kontroll kan mun.json innehålla Rhubarb-format med tidsatta
munformer. Exemplet nedan visar bara början av en replik.

```json
{"mouthCues":[{"start":0,"end":0.1,"value":"A"},{"start":0.1,"end":0.3,"value":"D"}]}
```

A är stängd mun, D öppen och X vila. Ange alla intervall i ordning.
Motorn visar formerna A–H och X med olika bredd och höjd. Den läser även
ElevenLabs alignment med characters, character_start_times_seconds och
character_end_times_seconds. Bokstäver ger en ungefärlig tolkning av uttalet.
Kontrollera läppsynken mot ljudet. En MP3 ensam räcker inte. Ingen röst
hämtas, klonas eller genereras. Justera scenerna så att hela ljudet ryms.

## Först när en hel film är beställd

Kör då `python3 town.py film local/ett`. Blender renderar en PNG per ruta.
FFmpeg sammanfogar bilder och eventuellt ljud till frames/film.mp4 i avsnittets
mapp, H.264, 1080 × 1920, 30 bilder per sekund. Räkna med lång rendering på CPU.
Använd en ny avsnittsmapp om frames redan finns. Utan röst blir filmen stum.

Valfri efterkontroll med NumPy och Pillow installerade i Python
körs med `python3 vendor/reels/short_qa.py local/ett/frames/film.mp4 local/ett/qa`.
Läs qa/report.md och kontrollera misstänkta svarta eller stillastående rutor
i bildöversikterna. Granska även rörelser och synk i normal hastighet.

## Källor och licensbeslut

- [playlikemen/roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill/tree/fd5397d), MIT. Endast short_qa.py från skills/roblox-reels/scripts ingår, oförändrad. Verktyget kommer enligt THIRD_PARTY_NOTICES.md från Mr omi. Båda MIT-texterna finns i vendor/reels. Musikfilerna saknar tydligt tillstånd och ingår inte.
- [SandeshYaar/roblox-in-this-town](https://github.com/SandeshYaar/roblox-in-this-town/tree/f8cf9b1), MIT. Regiråden om snabba öppningar, helbild för rörelse och närbild för reaktioner har inspirerat egna Blender-funktioner. Inga filer kopierade.
- [bibek0k/Roblox-Shorts-Engine](https://github.com/bibek0k/Roblox-Shorts-Engine/tree/bee126b), speciallicens 4.1 av Bibek Debnath. Den medger kommersiella filmer men kräver gratis vidareförmedling av motorn även efter ändring samt bibehållna licens- och upphovsuppgifter. Tredjepartsnotiserna pekar på oklarheter om texturer och modeller. Ingen kod, berättarmetod eller resurs från den motorn ingår.

Webbaserade renderare, externa spelresurser och installationsskript från referenserna ingår inte.

## Granska gången utan att göra ett helt avsnitt

Kör `python3 town.py walktest local/gangprov` i projektets rot.
Välj en ny mapp för varje körning. Testet använder samma figur, gata och
rörelsekod som en vanlig produktion. Det skapar en ljudlös MP4 i
`local/gangprov/walktest/film.mp4` med 90 bildrutor på tre sekunder.
Upplösningen är 360 × 640. FFmpeg minskar bildbruset i testet.
Vanliga avsnitt behåller 1080 × 1920.

Kör följande kommando efter testet för att kontrollera fotkontakt och
vilande mun i Blender utan att rendera igen.

```sh
blender -b --factory-startup --python-exit-code 1 -P check_walk.py -- local/gangprov/walktest/job.json
```

## Stillbilder för stilgranskning

Kör `python3 town.py board local/stilprov` i en ny mapp. Blender skriver tre
stående PNG-bilder (Town-1 till Town-3) samt råbilder i `local/stilprov/board/`. Kommandot skapar ingen video.

I `board.py` finns tre återanvändbara figurer i `cast`. Funktionen `player`
bygger deras leder, hår och kläder. `portrait` styr ansiktsuttryck och blick.
`set_design` bygger bageriet, skolan och taket. `stage` placerar figurer,
rekvisita och kamera för varje ögonblick. Bildmanuset använder bildrutorna
10, 26 och 45 från en tänkt klippning med byten vid 19 och 33 (30 bilder/s).
Tempot är ett förslag och behöver bedömas i rörelse efter godkännande.

Det nya utseendet är ett valbart förslag. De tidigare lägena för gångtest,
stillbild och film behåller sin figur tills stilen har godkänts.

## Godkänd modellbank och skoltest

Öppna filerna i assets med Blender 4.3.2. Varje Town-fil har en motsvarande
godkänd PNG. Figurerna har separata kroppsdelar med föräldralänkar. Välj
figurens rot i Outliner för att flytta den. Välj dess hierarki för att kopiera
hela figuren till en annan scen. Gemensamma material följer med.

| Fil | Innehåll |
|---|---|
| Town-1.blend | Mira, bageri, bakverk och ljus |
| Town-2.blend | Kim, Rio, munk, skåp och korridor |
| Town-3.blend | Rio, takterrass och stad |
| School.blend | Redigerbar femsekunderssekvens, 150 bildrutor, klipp vid 33, 61 och 111 |

Kör `bash school.sh` för att rendera School.blend och skapa local/school/School.mp4.
Om alla PNG-bilder redan finns kan du köra `bash school.sh encode`.
FFmpeg skriver inte över befintlig MP4. Flytta tidigare resultat före en ny körning.
Skoltestet använder 540 × 960 och fem Cycles-samplingar per pixel för kortare
rendering. FFmpeg minskar brus och använder samma färgmättnad som i förhandsbilderna.

För att justera rörelserna kan du ändra school.py och köra
`blender -b assets/Town-2.blend --python-exit-code 1 -P school.py -- local/variant`.
Öppna sedan local/variant/School.blend. Originalfilen lämnas orörd.
För att återskapa stillbilderna används fortfarande board-läget.

### School v2

Kör `bash school.sh render v2` för att öppna den befintliga School.blend i
Blender 4.3.2, byta rörelser i en kopia och rendera 150 bildrutor.
FFmpeg 7.1.5 skapar en ljudlös film i 540 × 960 vid 30 bilder per sekund.
Filerna heter `local/v2/School-v2.blend` och `local/v2/School-v2.mp4`.
Kör `bash school.sh encode v2` för att enbart koda om färdiga PNG-bilder
i local/v2. Flytta en tidigare MP4 före omkodning.

Kamerabytena ligger på rutorna 28, 48, 78 och 113. Använd tidslinjens
markörer i Blender för att granska träffarna på rutorna 42 och 90.
I school_v2.py styr pose kropparna, face ögon och bryn, donut kastbanan
och shot kameran. Munformerna följer enbart huvudena.
