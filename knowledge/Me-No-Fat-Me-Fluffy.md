# Me No Fat, Me Fluffy

[[VAL]] · [[Eli-v4]] · [[The-Forgotten-Job]]

## Paus 2027-01-01

Användaren vill fortsätta efter en paus. Hämta [redigerbar Blender-scen](../shots/fluffy/Fluffy.blend), [ordagrant manus](../shots/fluffy/Script.txt) och [tidsplan](../shots/fluffy/Cues.csv). Bevara den senaste repliklistan från chatten. 50 s, 1 500 rutor, 30 fps. Inga nya kostnader godkända. Grafik och rörelse väntar på separata godkännanden.

## Nästa steg

1. Kontrollera knowledge/Fluffy och local/fluffy innan någon rendering startar. Bild 2 är klar. Första versionen av 1 har handen framför ögat och ska inte levereras. Korrigerad arm finns i den sparade scenen. CPU-jobben för korrigerad 1 samt 5, 4, 3 var igång vid pausen. De kan avbrytas om miljön stängs. Kontrollera local/fluffy/approved-look/check.log för 1 och local/fluffy/full.log för övriga. Godta bara färdigskrivna bilder. Korrigerad 1 kommer från local/fluffy/approved-look/1.png, aldrig local/fluffy/full/1.png. För 5, 4, 3 ligger råbilderna under local/fluffy/full/. Kontrollera kopiorna i knowledge/Fluffy mot råbilderna efter FFmpeg. Ersätt äldre 1. Spara nya färdiga bilder i Git.
2. Öppna shots/fluffy/Fluffy.blend i Blender 4.3.2. Rutorna 1 till 5 väljer fem fristående poser, ingen färdig animation. Återskapa endast saknade bilder med befintliga shots/last100/episode/stills.py. Exempel för saknad ruta 3 från projektroten

```bash
blender -b -Y shots/fluffy/Fluffy.blend --python-exit-code 1 -P shots/last100/episode/stills.py -- local/fluffy/missing 100 36 3
ffmpeg -v error -y -i local/fluffy/missing/3.png -vf nlmeans=s=6:p=5:r=11 -frames:v 1 knowledge/Fluffy/3.png
```

3. Granska pekningen, närbilden, gatan, gatuköket och fickan. Visa alla fem bilder för godkännande. Först därefter fem sekunders rörelseprov. Vänta sedan på separat godkännande inför hela filmen. Kontrollera kostnader och behörigheter igen för detta avsnitt.

## Bild och ljud

Blender 4.3.2, Cycles 36 samplingar, tre studsar, Standard, 540 × 960. V4 och stadens sex fasadgrupper bevarade. Samma poseverktyg, ändrade färger på tre fasader, marknad, flaggor, palmer, berg, varmare sol och mjuk upplättning. Ny hamsterrigg med 37 760 hårstrån. Kontrollera ögon, tassar, kontakt med fickan och att pirogens kanter bara syns på 4. Bild 2 visar textplacering i övre mitten. 49 ordinarie tester och 4 från Forgotten gick igenom. Eli-original verifierat pixelidentiskt. Ingen rörelse eller slutmix kontrollerad.

Privat katalog local/fluffy och Fluffy-Privat-ljud.zip under /workspace/shared/downloads. Användaren godkände klipp direkt efter ”me fluffy”. Me-Fluffy.wav är exakt de första 163 170 stereosamplen i 44,1 kHz från Hamster-Meme-Audio.wav. Verifierat mot originalet. Start ruta 61, slut 171 inklusive. Ingen extra mening eller TikTok-signatur. Rhubarb.json i paketet har lokal tid. Låt nos och kinder reagera subtilt. Använd bara ljudet från memet. Fyll reaktionen fram till 9 s med musik och rörelser. Ingen andra uppläsning av memet.

Island-Pocket och Foley är separata originalspår, 50 s, 48 kHz. Musiken lämnar plats för memet. Flytta effekter efter slutlig talrytm. Tolv inspelningar saknas, inklusive sju berättarrader. Ingen ersättningsröst. Tidigare budget gällde annat avsnitt. Tre snabba klipp med beef patties, oskyldig hamster högst 1,5 s, egen dans, slutfrågan i bild 44–50 s och loop till öppningen. Kontrollera flimmer, läppsynk och fotkontakt i rörelse.
