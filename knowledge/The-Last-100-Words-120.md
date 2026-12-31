# The Last 100 Words · 120 sekunder

[[Start]] · [[VAL]] · [[The-Last-100-Words|Öppningen]] · [Ljudlista](../shots/last100/episode/recordings.csv) · [Blenderkontroll](../shots/last100/episode/timing.json)

## Se avsnittet

Öppna den nedladdade privata filen `Forhandsvisning.html` i en modern webbläsare med WebGL 2. Tryck på spelknappen eller välj ett klipp i menyn. Den spelar hela tidslinjen lokalt med Blender-modellernas geometri och nyckelbilder. Färger, ljus, text och skuggor är förenklade. Använd de 20 separata Cycles-bilderna för att bedöma miljöerna. Den slutliga MP4-filen återstår.

Öppna `local/feature/master/Episode.blend` i Blender 4.3.2 för att redigera scenen. Privata paketet innehåller en inpackad arbetsmix i Blender, en fristående WAV och en äldre öppning. Skydda även webbförhandsvisningen eftersom den innehåller privat ljud. GitHub innehåller bara ljudfri scen, kod, tidsplan och dokumentation.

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

## Ljud som återstår

Nio berättarklipp med användarens sparade röst ”in this town” och fyra repliker saknas. Inga ersättningsröster. Arbetsmixen innehåller öppningen samt 73 nya ljudeffekter. Text och räknare visar manusets ungefärliga rytm utan att tysta munnar talar. Exakt synk kommer efter inspelning. Inspelningslistan anger längsta tid per fil.

**in this town** · `01_life.wav` · 00:15.00–00:29.30

Meet Eli. He's spent his entire life trying to say as little as possible. He orders food by pointing, answers questions by nodding, and once survived an entire school presentation using nothing but pictures.

**in this town** · `02_call.wav` · 00:30.20–00:36.10

But one afternoon, Eli received a message that made him forget all about saving his words.

**in this town** · `03_discovery.wav` · 00:45.00–00:51.25

His mother had just one word left. And according to the doctor, there was only one way to save her.

**Doctor** · `04_doctor.wav` · 00:51.40–00:53.95

Someone has to give her their words.

**in this town** · `05_catch.wav` · 00:54.10–00:59.95

But there was a catch. Once you gave your words away, you could never take them back.

**in this town** · `06_file.wav` · 01:00.00–01:06.10

Before Eli could make a decision, the doctor recognized his name and opened an old medical record.

**in this town** · `07_birth.wav` · 01:08.00–01:14.90

Eli had been born with zero words. His mother had given him almost everything she had.

**in this town** · `08_memories.wav` · 01:15.00–01:21.30

For years, Eli thought his mother was just quiet. Now he finally understood why.

**in this town** · `09_gift.wav` · 01:30.45–01:35.50

He gave her ninety-nine words. And kept just one for himself.

**Mother** · `10_mother.wav` · 01:39.20–01:41.95

Why would you do that?

**Friend (Jay)** · `11_friend.wav` · 01:45.70–01:48.25

Bro, why didn't you just ask me?

**Eli** · `12_eli.wav` · 01:52.45–01:53.95

ARE YOU SERIOUS?

**in this town** · `13_end.wav` · 01:54.10–01:59.70

And that was the day Eli realized he really needed to make more friends.

## När ljudet kommer

Producenten lägger inspelningarna under `local/feature/voices/` och mäter ordstarter i varje klipp. Spara en JSON-fil per WAV med samma basnamn. Exempel på format för tre ord är `{"seconds":[0.05,0.42,0.94]}` i sekunder från filens början. Ett värde per blankstegsavgränsat ord. Justera tiderna efter originalet. Inga ord får hamna utanför sin plats. Rhubarb 1.14.0 läser bara karaktärsrepliker och ger munformer. Spara originalmixen från `local/words/master/` oförändrad. Välj ett nytt namn för varje tagning.

```bash
d=shots/last100/episode
w=local/feature/take02
python3 "$d/soundtrack.py" take02
blender -b -Y assets/Eli-V4-Rig.blend --python-exit-code 1 -P "$d/build.py" -- "$w"
blender -b -Y "$w/Episode.blend" --python-exit-code 1 -P "$d/check.py"
blender -b -Y "$w/Silent.blend" --python-exit-code 1 -P "$d/check.py"
blender -b -Y "$w/Silent.blend" --python-exit-code 1 -P "$d/preview.py"
```

Spara föregående privata master. Granska den nya tagningen, byt sedan till dess katalog som privat master och kopiera enbart kontrollerade Silent.blend och timing.json till `shots/last100/episode/`. Bekräfta att pending_voices är noll före slutproduktion. Kör testerna igen.

## GPU-kommandot efter uttryckligt tillstånd

Använd den befintliga V4-imagen, [[Runpod-start]] och den privata projektmappen under UID 10001, skyddad med läge 0700. Låt hemligheterna stanna i miljön. Använd en ny hämtningskod. Arbetsfilerna får inte läggas okrypterade på nätverksvolymen. Kontrollera krypterad lagring och hämtning före jobbet. Från det privata paketets rot väljer detta kommando uttryckligen arbetsmixen med tomma röstplatser.

```bash
python3 -I shots/last100/episode/run.py last100-120-01 --draft-audio
```

För slutversionen utelämnas flaggan och ett nytt jobbnamn används. Exporten avbryts om röster saknas utan uttryckligt val av arbetsmix, scenens kontrollsumma är fel eller WAV-filen inte matchar. 3 600 bilder i 540 × 960, 30 fps, Cycles OptiX, 36 samplingar, tre studsar. FFmpeg 7.1.5 med fyra parallella NLMeans-arbetare, x264 fast CRF 8 och AAC. Hämta Dialogue.mp4 via den befintliga tjänsten. Följ upp stoppet i RunPod. Kommandot begär inte själv autostopp. Befintlig lagringsgräns på 512 MiB gäller fortfarande. Slutlig filstorlek och tid är inte uppmätta.

## Kontroller och begränsningar

- Alla 3 600 rutor ingår i beräkningen av textpositioner. 5 938 placeringar av räknare, som mest sex på en gång. Inga saknade placeringar för de valda synliga huvudena. 2 502 rutor har undertexter.
- Blender öppnade båda sparfilerna. 159 stickprov kring 52 kamerainställningar och överföringar. Kontroll av arbetsmixens byte, tysta munnar, låst orientering i öppningen och avsaknad av ljud i den publika filen. 48 lokala tester godkända. Den arkiverade V4-referensen matchar efter filtrering.
- Förhandsbilderna är 270 × 480 med 24 samplingar och lokal OIDN för granskning. Webbläsartestet kontrollerade uppspelning och hopp i tidslinjen. Arbetsvyn kan hoppa över bildrutor på långsamma datorer. Kontrollera särskilt handkontakt, skymda räknare, läppsynk och övergångar i den färdiga filmen.
- Äldre MP4 är progressiv. En enskild kodningsjämförelse visade lägre avvikelse med det nya x264-valet. Utredningen av tv-liknande ränder pausades på användarens begäran. Ingen garanti om bildytan i rörelse. Inget fullständigt CPU- eller GPU-jobb kördes.
