# Renderingsprestanda och kvarvarande arbete

[[Start]] · [[Rendering]] · [[Kvalitetskontroll]]

**Status** – se [[Molnrendering]] för aktuella 540 × 960-prov i 30 fps. Nedan finns de äldre 60-fps-mätningarna.

## Faktiska mätningar

Blender 4.3.2, FFmpeg 7.1.5, AMD EPYC 9V45, CPU-kvot 4 kärnor. Inga CUDA-, OptiX-, HIP- eller andra GPU-enheter i Blenders enhetslista. Eevee kördes via mjukvarurendering. Scenen hade 371 objekt, två arealjus och inga bildtexturer. Det fanns därmed inga texturbilder att minska. Belysning, material, modeller, blickar och munformer är oförändrade.

Samma dialogfil i 1080 × 1920, 60 fps. Sekunder per Blender-ruta inklusive PNG, utan externt filter eller MP4. SSIM är medelvärdet för gråskalebilder efter filtrering mot Cycles-referensen. Högre innebär större likhet med just den referensen. Det mäter inte likheten med en TikTok-film.

| Metod | Bild 36 | Bild 121 | Bild 170 | SSIM |
|---|---:|---:|---:|---:|
| Cycles, 12 samplingar, 3 studsar | 14,36 | 14,87 | 14,20 | 1,000 |
| Eevee, 4 samplingar | 21,26 | 3,76 | 3,56 | 0,857 |
| Eevee, 2 samplingar | 2,99 | 2,06 | 2,04 | 0,846 |
| Cycles, 1 sampling, 2 studsar | 1,49 | 1,39 | 1,35 | 0,974 |
| Cycles, 2 samplingar, 2 studsar | 2,41 | 2,52 | 2,56 | 0,972 |
| Cycles, 3 samplingar, 2 studsar | 3,50 | 3,71 | 3,78 | ej mätt |
| Cycles, 1 sampling, 3 studsar, kameragallring | 1,33 | 1,37 | 1,32 | ej mätt |
| Cycles, 1 sampling, 3 studsar, fast60 | 1,35 | 1,33 | 1,29 | 0,968 |

Första Eevee-körningen inkluderade shaderkompilering. Tvåsamplingsprovet använde uppvärmd Mesa-cache. Skuggor behölls med halv skuggupplösning, fyra skuggsteg och 128 MiB pool. Eevee gav blankare hår och ögon, blekare hud och svagare kontaktskuggor. Enbart färre samplingar och FFmpegs vanliga nlmeans gav mycket brus (SSIM 0,386 på ruta 121). Fristående Intel Open Image Denoise 2.5.1 i CPU-läge fast, sRGB, fungerade betydligt bättre för Cycles. Små konturer blev något mjukare. Filtreringen är rumslig per bild och bör granskas för flimmer i längre klipp.

Valet fast60 behåller tre ljusstudsar och hela skolmiljön. Kameragallring av statisk geometri gav ingen tidsvinst och ändrade vissa pixlar. Därför är alternativet bara med i jämförelseverktyget. Cycles använder beständiga renderingsdata, en sampling, RGB och PNG-kompression 8. Äldre profiler är kvar. Inga kostnadsbelagda API:er används.

## Verifierad kortsekvens

Rutor 98–193, 96 unika bilder, 1,6 s i 1080 × 1920 vid 60 fps. Tiderna mättes på klockan för varje process separat. Redan färdig Blender-fil och lokal WAV användes.

| Del | Sekunder |
|---|---:|
| Blender med start och PNG-skrivning | 128,677 |
| OIDN med läsning och skrivning | 67,208 |
| FFmpeg med ljud och H.264 | 2,826 |
| Summa | 198,711 |

Det är 2,070 sekunder per färdig ruta i detta kortprov. Ingen svart eller frusen sekvens upptäcktes. Tre referensrutor är inte en komplett referensfilm. Ingen fullständig 60–120 sekunders film har tidtagits. Tidigare 78 minuter var en uppskattning för fem sekunder vid 60 fps.

## Fortsättning

- [x] Jämför 150 bilder i 540 × 960 vid 30 fps på CPU och kontrollera årsaken till avvikande ljus i en GLB-export.
- [ ] Verifiera GPU och regler i en kostnadsfri molnmiljö. Följ RESUME.md före nästa prov.
- [ ] Mät hela produktionstiden när renderingsmålet uppnåtts. Vänta med 1080 × 1920 vid 30 fps tills det finns marginal.
- [ ] Kontrollera stil mot avsedd referens. Användaren anger cirka 144 sekunder. Den lokalt tillgängliga komprimerade referensen var 512 × 910, 30 fps, 2 455 rutor och 81,833 sekunder. Jämför inte längder som om de avsåg samma fil.

Mätfiler och jämförelsebild ligger i benchmarks/dialogue i Git. Projektets äldre mätvärden finns kvar i [[Rendering]].
