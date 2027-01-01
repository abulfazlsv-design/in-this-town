# Me No Fat, Me Fluffy

[[VAL]] · [[Eli-v4]] · [[The-Forgotten-Job]]

## Grafikprov 2027-01-01

Fem bilder för granskning. [Redigerbar Blender-scen](../shots/fluffy/Fluffy.blend) · [Ordagrant manus](../shots/fluffy/Script.txt) · [Tidsplan](../shots/fluffy/Cues.csv)

Rutorna 1–5 i Blender är fem separata poser med egna kamerainställningar. Välj en ruta i tidslinjen för att öppna respektive bild. Projektet innehåller inga röstinspelningar. Den planerade filmen är 50 sekunder och 1 500 rutor. Budgeten för föregående avsnitt gäller endast det avsnittet.

| Bild | Att granska |
|---|---|
| ![[Fluffy/1.png\|220]] | Mammans pekning, Elis blick och hamsterns synliga ögon. |
| ![[Fluffy/2.png\|220]] | Hamsterns päls, kinder, nos och typsnittets placering. |
| ![[Fluffy/3.png\|220]] | Färg, skuggor och bakgrundsfigurer på den befintliga gatan. |
| ![[Fluffy/4.png\|220]] | Gatuköket, Elis ärmar och pirogen i handen. |
| ![[Fluffy/5.png\|220]] | Axlarna i dansposen, leendet och hamstern i tröjfickan. |

## Hela animationen · 2027-01-01

Användaren godkände grafiken och beställde hela animationen. [Öppna den animerade Blender-filen](../shots/fluffy/Silent.blend). De fem grafiska referenserna ovan ligger kvar i en separat scen. [Överlämning till ChatGPT för RTX 4090](../shots/fluffy/RTX4090.md).

- 50 sekunder, 1 500 bildrutor, 39 kamerainställningar. Hamsterns öron, nos, kinder, nosparti och tassar är separata kontroller. Rörelserna följer Rhubarb och de betonade orden i originalklippet. Eli härmar Bea med fördröjning och dansar sedan i sin egen takt med hamstern i fickan.
- Tre matklipp, stopp på den oskyldiga blicken och en tyst repris i text. Slutfrågan ligger kvar i 180 rutor. Kameran och hamstern återgår till öppningsposen.
- Den privata tagningen finns i local/fluffy/cut03/Episode.blend. Musik, effekter och originalmeme är inbäddade. Git innehåller den ljudfria animationen, koden och kontrollsummorna. Behåll tolv tomma röstplatser tills riktiga inspelningar finns. Tiderna för övriga undertexter är preliminära.
- 49 ordinarie tester, fyra från Forgotten och fyra för Fluffy gick igenom. Båda scenerna öppnades i Blender. 12 000 kontroller av människornas munlägen per fil, packat ljud, titel, loop och tre piroger verifierades. Små Cycles-bilder granskades på CPU. OptiX-val och spärr mot ofullständig mix testades lokalt med simulerad renderingsstart. Rörelse i uppspelning, riktiga rösttagningar, GPU, överföring och slutlig MP4 återstår.

## Kontroller och ändringar

- Samma V4-rigg, butiker och gatuplan som tidigare. Jämför [tidigare gata](Last100/Cycles-54.png) och [Eli i Sunny Buns](Forgotten/8.png). Den nya scenen har varmare ljus, marknadsstånd och växtlighet. Eli bär sin mörka tröja.
- Mammans arm är höjd för att lämna hamsterns ansikte synligt. Ärmarna på Eli, Finn och Bea fick ett extra lager tyg vid axelleden och innanför manschetten. Elis leende använder originalets slutna munlinje.
- Alla fem bilder är renderade i Cycles på CPU. För 1, 3, 4 och 5 renderades de ändrade områdena på nytt med samma kamera och 36 samplingar. FFmpeg sammanfogade dem med respektive ursprungsbild före filtret `nlmeans=s=6:p=5:r=11`. Bild 2 är den tidigare färdiga närbilden. Blender-filen har GPU-valet kvar.
- Blender 4.3.2 kan öppna den sparade scenen utan externa länkar. Poppins Bold är inbäddat. Vid behov kan hela rutor återskapas från projektroten. Använd bara de nummer som behöver renderas.

```bash
blender -b -Y shots/fluffy/Fluffy.blend --python-exit-code 1 -P shots/last100/episode/stills.py -- local/fluffy/recheck 100 36 5
ffmpeg -v error -i local/fluffy/recheck/5.png -vf nlmeans=s=6:p=5:r=11 -frames:v 1 local/fluffy/recheck/5-final.png
```

## Bild och ljud

Blender 4.3.2, Cycles 36 samplingar, tre studsar, Standard, 540 × 960. V4 och stadens sex fasadgrupper bevarade. Samma poseverktyg, ändrade färger på tre fasader, marknad, flaggor, palmer, berg, varmare sol och mjuk upplättning. Ny hamsterrigg med 37 760 hårstrån. Kontrollera ögon, tassar, kontakt med fickan och att pirogens kanter bara syns på 4. Bild 2 visar textplacering i övre mitten. 49 ordinarie tester och 4 från Forgotten gick igenom. Eli-original verifierat pixelidentiskt. Ingen rörelse eller slutmix kontrollerad.

Privat katalog local/fluffy och Fluffy-Privat-ljud.zip under /workspace/shared/downloads. Användaren godkände klipp direkt efter ”me fluffy”. Me-Fluffy.wav är exakt de första 163 170 stereosamplen i 44,1 kHz från Hamster-Meme-Audio.wav. Verifierat mot originalet. Start ruta 61, slut 171 inklusive. Ingen extra mening eller TikTok-signatur. Rhubarb.json i paketet har lokal tid. Låt nos och kinder reagera subtilt. Använd bara ljudet från memet. Fyll reaktionen fram till 9 s med musik och rörelser. Ingen andra uppläsning av memet.

Island-Pocket och Foley är separata originalspår, 50 s, 48 kHz. Musiken lämnar plats för memet. Flytta effekter efter slutlig talrytm. Tolv inspelningar saknas, inklusive sju berättarrader. Ingen ersättningsröst. Tidigare budget gällde annat avsnitt. Tre snabba klipp med beef patties, oskyldig hamster högst 1,5 s, egen dans, slutfrågan i bild 44–50 s och loop till öppningen. Kontrollera flimmer, läppsynk och fotkontakt i rörelse.
