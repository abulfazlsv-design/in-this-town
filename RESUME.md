# Fortsätt här – In This Town

**Nästa uppgift är en GPU-kontroll i molnet.** Läs AGENTS.md och [Molnrendering](knowledge/Molnrendering.md). Svara på svenska. Skolans Mac ska bara behöva en webbläsare. Inga betalda resurser, inga nya långfilmer, ingen ombyggnad eller kvalitetsförsämring. Ingen process behöver hållas vid liv.

## Det här är redan klart

- GitHub `abulfazlsv-design/in-this-town`, gren `main`. Kontrollera `git status -sb` och `git log -4 --oneline`. Bevara lokala ändringar. Utgå från nuvarande checkout.
- Godkänd stil är School V2, `76c6ba5`. Tidigare fungerande dialogmotor och kunskapsbas finns i `3726f61`. Inga original i assets har ändrats under prestandaarbetet.
- `a409cec` sparar den valbara CPU-profilen fast60, OIDN-installation, jämförelseverktyg och tester. `e99851d` sparar uppmätta värden och de färdiga scenerna. Se [mätprotokoll](knowledge/Prestanda.md), [rådata](benchmarks/dialogue/results.json), [bildjämförelse](benchmarks/dialogue/comparison.png), [testfilm](benchmarks/dialogue/test-60.mp4).
- Kör inte om 60-fps-testet, bygg inte om riggar, generera inte nytt ljud och skapa ingen ny munkfilm. Originalen, synkroniserad dialog och tidsdata finns i Git. Då passerade 11 Python-tester. Testfilmen kodades från befintlig 60-fps-scen med samma separata renderings- och filtersteg som fast60. Det samlade kommandot för den nya profilen har ännu inte provkörts från början till slut.
- 540 × 960 vid 30 fps är klart på CPU. Återanvänd [rådata, filmer och jämförelse](benchmarks/cloud540/). För 150 bilder tog Cycles med OIDN 79,693 s och Eevee via llvmpipe 147,816 s inklusive kodning. Upprepa inte dessa prov på samma maskin. Ingen av metoderna klarade målet. Ingen ny standard är vald.
- Blender-export av ruta 61 via GLB tappade båda arealjusen. Pausa Three.js och Godot. GPU-val i a72db73 är testat utan grafikkort och med simulerade enheter. Alla 13 tester passerade. Verklig GPU-rendering återstår.

## Fortsätt med den validerade Docker-versionen

1. Börja i [Docker-guiden](knowledge/Docker.md) och [testprotokollet](knowledge/Dockertest.md). Hämta samma bild via angiven SHA om den är tillgänglig. Starta inte Runpod. Använd inga betalda tjänster, ingen ElevenLabs-nyckel och ingen GPU som kan medföra en kostnad.
2. Nästa hårdvarutest kräver en redan tillgänglig kostnadsfri NVIDIA-värd med NVIDIA Container Toolkit. En virtuell skärm eller Mesa llvmpipe ger inga GPU-resultat. Kontrollera GPU, drivrutin, OptiX och faktisk NVIDIA EGL/OpenGL. Kör i tur och ordning optix och eevee enligt Docker-guiden. Spara resultaten i egna mappar. Avbryt vid saknad GPU.
3. Använd bara den förberedda 30-fps-scenen. Jämför samma rutor 18, 61 och 85 samt hela rörelsen med benchmarks/cloud540/reference.mp4. Granska färger, skuggor, ansikten, läppsynk och flimmer. Kravet är under 22,5 s totalt för 150 rutor, helst 7,5–15 s. Realtid är 5 s. Ingen helfilm förrän kvalitet och prestanda är verifierade.
4. Använd godkänt results.json med --benchmark i produktionen. För 120 sekunder och 30 fps ger 0,15 s/ruta 9 minuter. Räkna också med manus, ljud, scenbygge och molnöverföring. Spara mätvärden, dokumentera i knowledge och kontrollera att GitHub och lokal HEAD matchar.
