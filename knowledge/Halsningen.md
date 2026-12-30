# Hälsningen · fem sekunder med Eli

[Animerad Blender-fil](../shots/hello/Hello.blend) · [Kontroll av 150 rutor](../shots/hello/timing.json) · [[Eli-prestanda]]

## Scenen

Eli är redan mitt i ett steg när kameran börjar backa. Crowd får syn på Eli och vinkar. Eli saktar in, blinkar, vrider på huvudet och vinkar tillbaka. När en andra person passerar i bakgrunden nickar Eli och går vidare. Kameran rör sig i en sammanhängande båge och går närmare vid reaktionen.

- Eli och Crowd använder oförändrade V4-delar. Den andra förbipasserande delar Crowds meshdata, kurvor och material och har egna rörelser. Alla figurer använder befintliga hela armar och ben.
- Munnarna är stängda hela tiden. Den ursprungliga mörka läppkurvan är synlig. Tunga, tänder och munhåla är dolda enbart i scenkopian. Inga munkontroller är animerade och ingen röst har skapats.
- 150 nyckelbildsposer i Blender 4.3.2, 512 × 910, 30 fps. Cycles OptiX, högst 36 samplingar, tre ljusstudsar och Standard. FFmpeg använder samma NLMeans-filter och fyra parallella filterprocesser som tidigare. Vid export skapas ett tyst ljudspår för kompatibilitet.

## Kontroller utan rendering

Den sparade filen öppnades på nytt. Geometri, material, shaderanslutningar, värld, ljus, kameralins och miljö jämfördes med riggen. I alla 150 bildrutor kontrollerades bland annat sulornas höjd, stillheten hos stödjande fötter, armar mot båda skyltstolparna och ansiktets placering i kameran. Maximalt uppmätt glid hos en planterad fot var 0,000027 Blender-enheter. Minst en fot per figur hade stöd i varje bild. Blick och hand kontrollerades med kameraprojektion. Det återstår att visuellt bedöma rörelser, synlighet, överlappningar och skuggor i GPU-filmen.

[Kontrollen i befintlig Docker-image](../benchmarks/eli-v4/hello-container.json) gav samma resultat som den lokala granskningen för samtliga 150 rutor. Scenen hämtades från GitHub och öppnades utan nätverk i containern. Alla 38 lokala tester klarades. Ingen animerad GPU-rendering har genomförts. [Separat GitHub-kontroll](https://github.com/abulfazlsv-design/in-this-town/actions/runs/52804290011).

## Kör i befintlig V4-image efter godkännande

Ingen Pod ska startas utan uttryckligt tillstånd. Använd samma privata mall, hemligheter och volym enligt [[Runpod-start]]. Imagen med tagg `8260c54…` i [[Docker]] innehåller den statiska riggen. Följande hämtar kod och scen från den låsta GitHub-versionen till en ny katalog under /tmp. Den installerade miljön och webbservern lämnas orörda. Inget behöver installeras på Mac.

Kontrollera först att kortet är RTX 4090, att lagringsprovet säger `encrypted` och att **Connect → HTTP 8080** fungerar. Fortsätt bara om alla tre fungerar.

```bash
nvidia-smi
town storage-check
```

Hämta och förbered scenen i webbterminalen. Använd samma terminal för nästa kommando.

```bash
rev=48b116f074769e5174800d9f9d0c53f1fdde3d6a
folder=$(mktemp -d /tmp/eli-hello.XXXXXXXX) &&
chmod 755 "$folder" &&
curl -fsSL "https://codeload.github.com/abulfazlsv-design/in-this-town/zip/$rev" -o "$folder/scene.zip" &&
(umask 022; unzip -q "$folder/scene.zip" "in-this-town-$rev/assets/*" "in-this-town-$rev/dialogue/*.py" "in-this-town-$rev/dialogue/presets.json" "in-this-town-$rev/docker/*.py" "in-this-town-$rev/shots/hello/*" -d "$folder") &&
cd "$folder/in-this-town-$rev" &&
echo '8b5ced215de7a7c3449bc37930593665155059e072ab69891e4449a9370d7121  shots/hello/Hello.blend' | sha256sum -c -
```

Invänta `shots/hello/Hello.blend: OK`. Starta därefter det godkända jobbet med ett unikt namn.

```bash
python3 -I shots/hello/run.py eli-hello-01 --renderer optix --frames 150 --encoder x264 --workers 4 --grace 120
```

Behåll terminalen öppen. Programmet kör samma jobbväg som `town job` med scenvalet `hello`. Det vanliga benchmark-kommandot utan scen ger en stillastående figur. OptiX krävs för Hälsningen. Om grafikkortet saknas ska jobbet avbrytas.

Vänta på `Verifierat krypterat jobb eli-hello-01`. Hämta `Dialogue.mp4`, `results.json` och `manifest.json` från port 8080 med det jobbnamnet och din vanliga hämtningskod. Bekräfta `shot=hello`, `static=false`, 150 rutor och RTX 4090 i results.json. Jämför total tid med 29,89 s för den statiska scenen. Målet är under 22,50 s.

**Kontrollera stoppet i RunPod.** `--grace 120` ger två minuter för hämtning när automatiskt stopp är aktiverat med `TOWN_AUTO_STOP=1` eller `--stop`. Utan automatiskt stopp måste Podden stoppas manuellt. Fel kan lämna den igång. Se [[Runpod]].

## Återskapa eller kontrollera utan att rendera

Från projektroten kan den levererade scenen kontrolleras utan att något jobb startas.

```bash
blender -b -Y assets/Eli-V4-Rig.blend --python-exit-code 1 -P shots/hello/check.py -- shots/hello/Hello.blend /tmp/hello-check.json
```

För en ny arbetskopia, välj ett ledigt filnamn. Ersätt aldrig originalen. Kör kontrollen även på varje ny version innan den används.

```bash
blender -b -Y assets/Eli-V4-Rig.blend --python-exit-code 1 -P shots/hello/build.py -- /tmp/hello-new.blend
```

## Automatisk engångskörning

[Startskript](../automation/hello.sh) för en separat godkänd RTX 4090-körning. Behåll mallen och dess hemligheter. Sätt stopp i RunPod med stopAt före start, 8080/http, omstart NEVER och terminateOnExit false. Använd entrypoint ["/usr/bin/tini","--","/bin/bash","-c"] och hela skriptet som enda argument i cmd. Servern väntar på hämtning tills Podden stoppas. Jobbet heter eli-hello-01 och kräver en ny tom resultatplats. Vid fel kontrollera Pod-status och stoppa manuellt om den fortfarande kör. Volymen kostar även efter stopp.

Bash-syntax och simulerade tester av rätt GPU, fel GPU, saknade hemligheter och fel kontrollsumma är kontrollerade. Ingen ändring av grafik eller standardmall. Projektets fulla testsvit och verify_eli.py kunde inte köras i den separata arbetsmappen utan projektutcheckning.
