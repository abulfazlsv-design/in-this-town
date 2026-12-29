# Fortsätt här – In This Town

**Nästa uppgift är en GPU-kontroll i molnet.** Läs AGENTS.md och [Molnrendering](knowledge/Molnrendering.md). Svara på svenska. Skolans Mac ska bara behöva en webbläsare. Inga betalda resurser, inga nya långfilmer, ingen ombyggnad eller kvalitetsförsämring. Ingen process behöver hållas vid liv.

## Det här är redan klart

- GitHub `abulfazlsv-design/in-this-town`, gren `main`. Kontrollera `git status -sb` och `git log -4 --oneline`. Bevara lokala ändringar. Utgå från nuvarande checkout.
- Godkänd stil är School V2, `76c6ba5`. Tidigare fungerande dialogmotor och kunskapsbas finns i `3726f61`. Inga original i assets har ändrats under prestandaarbetet.
- `a409cec` sparar den valbara CPU-profilen fast60, OIDN-installation, jämförelseverktyg och tester. `e99851d` sparar uppmätta värden och de färdiga scenerna. Se [mätprotokoll](knowledge/Prestanda.md), [rådata](benchmarks/dialogue/results.json), [bildjämförelse](benchmarks/dialogue/comparison.png), [testfilm](benchmarks/dialogue/test-60.mp4).
- Kör inte om 60-fps-testet, bygg inte om riggar, generera inte nytt ljud och skapa ingen ny munkfilm. Originalen, synkroniserad dialog och tidsdata finns i Git. Då passerade 11 Python-tester. Testfilmen kodades från befintlig 60-fps-scen med samma separata renderings- och filtersteg som fast60. Det samlade kommandot för den nya profilen har ännu inte provkörts från början till slut.
- 540 × 960 vid 30 fps är klart på CPU. Återanvänd [rådata, filmer och jämförelse](benchmarks/cloud540/). För 150 bilder tog Cycles med OIDN 79,693 s och Eevee via llvmpipe 147,816 s inklusive kodning. Upprepa inte dessa prov på samma maskin. Ingen av metoderna klarade målet. Ingen ny standard är vald.
- Blender-export av ruta 61 via GLB tappade båda arealjusen. Pausa Three.js och Godot. GPU-val i a72db73 är testat utan grafikkort och med simulerade enheter. Alla 13 tester passerade. Verklig GPU-rendering återstår.

## Nästa steg i molnet

1. Kontrollera tillåtna arbetsuppgifter, automatisering, kostnadsfri tilldelning, sessionslängd och återstående kvot i en ansluten molnsession. Kaggle är första kandidaten. Ingen Colab- eller Kaggle-session var ansluten och deras gränser kunde inte verifieras. Starta ingen schemalagd körning. Om hårdvara saknas, dokumentera hindret och avstå från att upprepa CPU-proven.
2. Använd en privat arbetskopia på Linux med Blender 4.3.2, FFmpeg och ffprobe 7.1.5 samt Python 3. Utgå från projektroten. Använd befintlig Dialogue-540p30.blend och dialogue.wav i benchmarks/dialogue. Inga nya röster eller ny Rhubarb-körning behövs.

```bash
blender --version
ffmpeg -version
ffprobe -version
python3 dialogue/cloud_gpu.py
blender -b --python-expr 'import bpy; p=bpy.context.preferences.addons["cycles"].preferences; p.refresh_devices(); print([(d.type,d.name) for d in p.devices])'
```

3. Om kostnadsfri körning är tillåten och en NVIDIA-enhet visas i Cycles, välj en metod. Använd optix om den stöds, annars cuda. Kommandot nedan kräver en ny sökväg för resultatet. Kontrollera render.log vid fel. En saknad GPU avbryter Cycles-provet före första bilden.

```bash
python3 dialogue/cloud_bench.py local/gpu540 optix
```

4. För Eevee krävs hårdvaruaccelererad OpenGL 4.3 eller senare. Bara om EGL visar ett fysiskt kort, kör `python3 dialogue/cloud_bench.py local/gpu-ee540 eevee2` och kontrollera vilken enhet Blender belastar under provet. Eevee väljer själv grafikdrivrutin. Redovisa aldrig ett sådant resultat som GPU-tid utan belägg. GPU-kortet i sig löser inte skillnaden i stil.
5. Jämför samma rutor 18, 61 och 85 och alla 150 bilder mot benchmarks/cloud540/reference.mp4. Granska färger, skuggor, ansikten, läppsynk och flimmer. Kravet är högst 22,5 s totalt för fem sekunder, helst 7,5–15 s. Realtid är 5 s. Testa 1080 × 1920 vid 30 fps först om 540 har tillräcklig marginal. Ändra då en kopia av 30-fps-scenen och anpassa verktygets upplösningskontroll. Ändra aldrig fps i en 60-fps-fil för att göra detta.
6. Räkna också in tid för manus, ljud, scenbygge och molnöverföring innan tio olika filmer på 60–120 s per dag och 10–15 min per produktion bedöms möjligt. Dokumentera mätningar i knowledge, kör `python3 -m unittest -v`, gör commit, pusha och jämför HEAD med `git ls-remote origin refs/heads/main`. Lägg inga privata filer eller nycklar i Git.
