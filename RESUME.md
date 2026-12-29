# Fortsätt här – In This Town

**Senaste beslutet:** Pausa nya renderingar för att spara användningstid. Nästa gång användaren vill fortsätta är målet prestandamätning i **540 × 960 vid 30 fps först**, sedan **1080 × 1920 vid 30 fps**. Bygg inte om scenerna, byt inte motor och använd inga betalda tjänster. Svara på svenska. Läs AGENTS.md.

## Det här är redan klart

- GitHub `abulfazlsv-design/in-this-town`, gren `main`. Kontrollera `git status -sb` och `git log -4 --oneline`. Bevara lokala ändringar. Utgå från nuvarande checkout.
- Godkänd stil är School V2, `76c6ba5`. Tidigare fungerande dialogmotor och kunskapsbas finns i `3726f61`. Inga original i assets har ändrats under prestandaarbetet.
- `a409cec` sparar den valbara CPU-profilen fast60, OIDN-installation, jämförelseverktyg och tester. `e99851d` sparar uppmätta värden och de färdiga scenerna. Se [mätprotokoll](knowledge/Prestanda.md), [rådata](benchmarks/dialogue/results.json), [bildjämförelse](benchmarks/dialogue/comparison.png), [testfilm](benchmarks/dialogue/test-60.mp4).
- Kör inte om 60-fps-testet, bygg inte om riggar, generera inte nytt ljud och skapa ingen ny munkfilm. Originalen, synkroniserad dialog och tidsdata finns i Git. De 11 Python-testerna passerade. Testfilmen kodades från befintlig 60-fps-scen med samma separata renderings- och filtersteg som fast60. Det samlade kommandot för den nya profilen har ännu inte provkörts från början till slut.
- Den befintliga molninstansen hade fyra CPU-kärnors kvot, ingen GPU i Blender, Godot 4.7.2 och Chromium. Three.js hittades inte lokalt. Inga prestandatester i andra motorer är utförda. Ingen process behöver hållas vid liv.

## Produktionskrav

10 filmer dagligen, 60–120 sekunder per film, 10–15 minuters budget per film inklusive PNG-skrivning, brusreducering, ljud och export. Vid 30 fps är gränserna 0,333–0,500 s/ruta för 60 s och 0,167–0,250 s/ruta för 120 s. Mät faktisk totaltid inklusive startkostnad. Jämför samma ansikten, läppsynk, skuggor och temporalt flimmer. Sänk inte den godkända stilen för att nå en siffra.

## Nästa mätning när arbetet återupptas

1. Använd `benchmarks/dialogue/Dialogue-540p30.blend`, exakt samma animerade dialog och kameror. Ljudet finns även separat i `benchmarks/dialogue/dialogue.wav`. Förbered ingenting på nytt. Kontrollera CPU/GPU om maskinen har bytts. Kontrollera `blender --version` och `ffmpeg -version`. Vid behov installera endast det fristående filtret via `./install_oidn.sh` (Linux x86-64, Python med NumPy och Pillow). Rhubarb behövs inte för sparade scener.
2. Första **nya** testet, när användaren återupptar arbetet, är följande i projektroten. Använd en ny resultatmapp. Inga av kommandona nedan har körts för 30-fps-jämförelsen.

```bash
python3 dialogue/compare_render.py benchmarks/dialogue/Dialogue-540p30.blend local/perf540-30 --frames 18 61 85 --methods eevee2 fast60
```

Här är `fast60` endast namnet på samplingstekniken i render_tuning.py. Verktyget ändrar inte scenens upplösning eller fps. Referensen är den laddade scenens Cycles-inställningar (5 samplingar för 540). Mät även en Eevee-sampling om det behövs. Utvärdera 30–60 sammanhängande rutor innan en metod bedöms användbar. Välj exempelvis ruta 49–96 inklusive kamerabytet vid 74. Ljudstart är (49−1)/30 = 1,6 s och klippets längd är 48/30 = 1,6 s. FFmpeg ska arbeta i 30 fps utan interpolering. För att undvika mätfel körs metoderna efter varandra. Mät uppstart och varm körning separat.
3. För 1080 × 1920 vid 30 fps öppna **samma 30-fps-fil** och ändra enbart upplösningen till 1080 × 1920, renderingsprocent 100 och referensens samplingar till 12 i en kopia under local. Behåll 3 ljusstudsar. Ändra inte bara fps i 60-fps-scenen, det förändrar läppsynkens längd.
4. Jämför utifrån verklig tid och visuell granskning. Vid för låg hastighet undersök Blender på användarens lokala GPU om den kan nås. Mät i så fall kompatibel enhet med samma filer. Utred Godot och Three.js med en tillfällig export av den befintliga scenen om möjligt. Verifiera först att kamera, material, ljus och ansiktsnycklar överförts korrekt. Ingen ombyggnad eller migrering utan nytt beslut. Separera uppmätta resultat från uppskattningar och otillgänglig hårdvara.
5. Spara resultaten i knowledge, kör `python3 -m unittest -v`, gör commit, pusha och kontrollera att `git rev-parse HEAD` matchar `git ls-remote origin refs/heads/main`.

## Finns också på nuvarande maskin

`local/perf/` innehåller enskilda mätbilder. `local/speed/{frames,clean}/` innehåller de 96 råa och filtrerade rutorna. `local/dialogue/` och `local/preview60/` innehåller arbetsfiler. Dessa lokala cachemappar är inte nödvändiga för att återuppta uppgiften. Använd de versionshanterade filerna i benchmarks/dialogue om mappar saknas. Arkivera aldrig privata uppladdningar eller nycklar i Git.
