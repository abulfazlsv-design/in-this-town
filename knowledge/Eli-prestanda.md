# Eli V4 · tid per bildruta

## Vad tog 49,32 sekunder?

Den första bilden i [[Eli-v4]] renderades på CPU i Blender 4.3.2 med Cycles i 512 × 910, 36 samplingar, högst tre ljusstudsar och färghanteringen Standard. [Utdrag ur originalloggen](../benchmarks/eli-v4/original-timing.log) visar Blenders interna tid.

| Del av bildruta 1 | Tid |
|---|---:|
| Förberedelse fram till första samplingen | 2,01 s |
| Ljusberäkning från 0 till 36 samplingar | 47,21 s |
| Spara PNG | 0,09 s |
| Övrig tid och avrundning | 0,01 s |
| Totalt | **49,32 s** |

Ljusberäkningen tog 95,7 % av tiden. Av förberedelsen gick cirka 1,01 s till kartan som hjälper Cycles välja varifrån ljuset ska beräknas. Uppstart, filinläsning och FFmpeg ingår inte i 49,32 s. Den gamla loggen innehåller inga separata tider för dem.

## Så gjordes testet

Två separata Blender-processer kördes i tur och ordning på AMD EPYC 9V74 med en kvot motsvarande fyra CPU-kärnor. Miljön saknade åtkomlig GPU. Eevee använde Mesa llvmpipe som utför grafikberäkningarna på CPU. Siffrorna kan inte användas som ett RTX 4090-test. Det riktiga kortets resultat står längst ned.

Båda processerna läste en egen kopia av samma kontrollerade Blender-original. Kameran, de 2 179 objekten, materialen, ljussättningen och färghanteringen behölls. Varje process renderade bildruta 1–10 i följd med separata anrop till Blender. Scenen är statisk. Testet mäter därmed inte uppdatering av rörliga figurer, ändrat ljus eller en rörlig kamera.

Cycles behöll adaptiv sampling med tröskeln 0,01, högst 36 samplingar och tre studsar. Fyra rendertrådar, återanvändning av scendata och förlustfri PNG-komprimering på nivå 8 användes för att minska omkostnaderna. Eevee kördes separat med 16 samplingar enligt projektets Eevee-inställning. Eevee beräknar ljus på ett annat sätt och har ingen direkt motsvarighet till Cycles tre studsar. Inga produktionsinställningar ändrades.

Uppstart mäts från start av processen till mätskriptet i Blender. Inläsning mäts runt öppnandet av Blender-filen. Tiden per bildruta omfattar val av bildruta, rendering och PNG-sparande. Den fulla processtiden omfattar också uppstart, inläsning, övriga förberedelser och avslut. FFmpeg 7.1.5 kördes separat med `nlmeans=s=6:p=5:r=11` från PNG till PNG. Tiden för det steget inkluderar inläsning och sparande. Inga videofiler kodades.

## Mätresultat

[Alla mätvärden och bildkontroller](../benchmarks/eli-v4/performance.json)

| Mätning | Cycles CPU | Eevee via llvmpipe |
|---|---:|---:|
| Blender startar | 3,55 s | 2,67 s |
| Scenen öppnas | 0,71 s | 0,71 s |
| Bildruta 1 | 41,20 s | 80,41 s |
| Snitt för 2–10 | 39,09 s | 21,09 s |
| Snitt för 1–10 | 39,30 s | 27,02 s |
| Median | 40,45 s | 21,28 s |
| Kortaste till längsta bildtid | 32,86–45,11 s | 16,58–80,41 s |
| Hela bildserien | 393,05 s | 270,22 s |
| Hela Blender-processen | 397,57 s | 274,90 s |
| FFmpeg för tio PNG-filer | 7,16 s | 7,42 s |
| Exakt samma RGB-värden som referensen | 10/10 | 0/10 |

| Bildruta | Cycles | Eevee |
|---:|---:|---:|
| 1 | 41,20 s | 80,41 s |
| 2 | 40,98 s | 24,54 s |
| 3 | 39,92 s | 26,95 s |
| 4 | 43,80 s | 20,48 s |
| 5 | 36,45 s | 17,98 s |
| 6 | 34,91 s | 22,08 s |
| 7 | 45,11 s | 22,66 s |
| 8 | 41,03 s | 18,45 s |
| 9 | 36,79 s | 20,07 s |
| 10 | 32,86 s | 16,58 s |

## Var tiden gick

Cycles ägnade i snitt 38,99 s åt ljusberäkningen per bild, cirka 99,19 % av tiden. Förberedelsen föll från 1,80 s till i snitt 0,04 s för de följande nio bilderna. PNG-sparandet tog i snitt 0,06 s. Vinsten av att återanvända scendata är därför begränsad. Skillnaden mot den tidigare enstaka bilden kan inte tillskrivas bara optimeringen.

Eevee loggade två `EGL_BAD_MATCH` vid start men avslutades med kod 0. Alla tio PNG-filer kunde läsas. Första gången loggades sampling 1 efter 61,21 s, därefter i snitt efter 6,35 s. Det är tid inne i renderingen. Loggen isolerar inte tiden för kompilering av shaders.

## Bedömning

Efter NLMeans var samtliga tio Cycles-filer byte för byte identiska med referensen. Första Eevee-bilden skilde sig i 420 678 av 465 920 pixlar. Den genomsnittliga absoluta skillnaden var 9,71 av 255 per färgkanal. Molnen fick tydligare plana ytor och skuggorna under hakan och på marken förändrades. **Behåll Cycles och prioritera OptiX** för nästa separat godkända GPU-test enligt [[Docker]]. Tidsmålet är under 0,15 s per bild inklusive kodning.

Testkoden ligger i `tools/eli_benchmark.py` och `tools/eli_probe.py`. Den ingår inte i Docker-imagen. Inga fler CPU-renderingstester är beställda. Använd de sparade mätvärdena.

## RTX 4090 · statiskt grundprov

Användaren rapporterade en lyckad körning med Eli V4 i 512 × 910, 30 fps, Cycles OptiX, 36 samplingar och tre ljusstudsar. **150 bildrutor tog 29,89 s, alltså 0,199 s per färdig ruta** avrundat. Det är 7,39 s över tidsgränsen 22,50 s för samma antal rutor. Testet gick att slutföra men klarade inte produktionsmålet på under 0,15 s per bild. Behåll kvalitetsinställningarna.

[Rapporterade värden](../benchmarks/eli-v4/rtx4090.json). Den ursprungliga results.json och videon ingick inte i rapporten. Inga separata tider för Blender eller FFmpeg och ingen pixelkontroll på GPU kan utläsas. Jämför nästa körning med dessa värden, utan att upprepa grundprovet.
