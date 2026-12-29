# Fortsätt här – In This Town

**OptiX vann på RTX 4090. Kontrollera först den nya krypterade lagringen enligt [Runpod-start](knowledge/Runpod-start.md).** Läs AGENTS.md och [Molnrendering](knowledge/Molnrendering.md). Svara på svenska. Skolans Mac ska bara behöva en webbläsare. Inga betalda resurser, inga nya långfilmer, ingen ombyggnad eller kvalitetsförsämring. Ingen process behöver hållas vid liv.

## Det här är redan klart

- GitHub `abulfazlsv-design/in-this-town`, gren `main`. Kontrollera `git status -sb` och `git log -4 --oneline`. Bevara lokala ändringar. Utgå från nuvarande checkout.
- Godkänd stil är School V2, `76c6ba5`. Tidigare fungerande dialogmotor och kunskapsbas finns i `3726f61`. Inga original i assets har ändrats under prestandaarbetet.
- `a409cec` sparar den valbara CPU-profilen fast60, OIDN-installation, jämförelseverktyg och tester. `e99851d` sparar uppmätta värden och de färdiga scenerna. Se [mätprotokoll](knowledge/Prestanda.md), [rådata](benchmarks/dialogue/results.json), [bildjämförelse](benchmarks/dialogue/comparison.png), [testfilm](benchmarks/dialogue/test-60.mp4).
- Kör inte om 60-fps-testet, bygg inte om riggar, generera inte nytt ljud och skapa ingen ny munkfilm. Originalen, synkroniserad dialog och tidsdata finns i Git. Då passerade 11 Python-tester. Testfilmen kodades från befintlig 60-fps-scen med samma separata renderings- och filtersteg som fast60. Det samlade kommandot för den nya profilen har ännu inte provkörts från början till slut.
- 540 × 960 vid 30 fps är klart på CPU. Återanvänd [rådata, filmer och jämförelse](benchmarks/cloud540/). För 150 bilder tog Cycles med OIDN 79,693 s och Eevee via llvmpipe 147,816 s inklusive kodning. Upprepa inte dessa prov på samma maskin. Ingen av metoderna klarade målet. Ingen ny standard är vald.
- Blender-export av ruta 61 via GLB tappade båda arealjusen. Pausa Three.js och Godot. GPU-val i a72db73 är testat utan grafikkort och med simulerade enheter. Alla 13 tester passerade. De första verkliga GPU-tiderna finns nu i [Kodning](knowledge/Kodning.md).

## Fortsätt här

1. Läs [Kodning](knowledge/Kodning.md) och [Runpod](knowledge/Runpod.md). De tidigare testerna tog 46,30 s med OptiX och 63,76 s med Eevee. Upprepa inte de gamla testerna. Projektet har inga sparade filmer från de körningarna.
2. Webbterminalen och port 8080 fungerar på riktig RTX 4090. Tini-varningen är löst. FUSE på EUR-IS-2 nekade fchown på rad 70 i 87fd8db och behöll 0777 efter chmod. Upprepa inte de gamla åtgärderna. Följ [Runpod-start](knowledge/Runpod-start.md) för imagen 590915f och de två separata hemligheterna. Under nästa godkända session, kör `town storage-check` först. Verifiera den krypterade lagringen efter omstart när det finns godkänd tillgång. Ingen betald drift, nya volymer, Pod-start eller ElevenLabs-krediter utan uttryckligt godkännande.
3. Prova först endast OptiX med fyra filterprocesser, x264 fast och samma arkiverade 150 bilder i 540 × 960 och 30 fps. Behåll full grafik. Kontrollera total_s, after_render_s, ffprobe_s och tid för lagring. Sikta på under 22,5 s för 150 bilder. Räkna även med manus, ljud, scenbygge och leverans före ett produktionsbeslut.
4. Hämta Dialogue.mp4, results.json och manifest.json. Kontrollera SHA-256 och granska rutor 18, 61 och 85 samt hela rörelsen mot benchmarks/cloud540/reference.mp4. Spara inte personliga nycklar eller privata filmer i Git. Verifiera stopp i Runpod. Först därefter kan man bedöma om veryfast eller NVENC behövs. Ingen helfilm förrän kvalitet och prestanda har verifierats.
