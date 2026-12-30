# Molnrendering av dialogen

[[Start]] · [[Prestanda]] · [[Rendering]]

Aktuellt arbetsflöde och tester finns i [[Docker]] och [[Dockertest]]. Mätningarna här gjordes före Docker-bygget.

**Beslut** – behåll Blender, de godkända originalen och FFmpeg. Ingen uppmätt metod klarar ännu 0,15 sekunder per färdig bild. Nästa kandidat är Cycles på en kostnadsfri moln-GPU med originalets fem samplingar och tre ljusstudsar. Den behöver ingen konvertering av scenen. GPU-hastigheten är okänd.

## Vad tog fem sekunder att producera?

Vi körde metoderna efter varandra på fyra CPU-kärnor, AMD EPYC 9V45. Blender 4.3.2 läste ruta 1–150 från samma sparade skoldialog. Bilderna är 540 × 960 i 30 fps. FFmpeg 7.1.5 kodade H.264 med fast, CRF 15 och AAC-ljud. Klockan startade före Blender och stannade efter FFmpeg. Tiderna omfattar PNG-filer, filter, filhantering och ljud. Förberedelser som manus, tal, Rhubarb, scenbygge, molnkö, installation och uppladdning ingår inte. Detta är en del av den totala produktionstiden.

| Metod | Blender inkl. start | Brusfilter | FFmpeg | Totalt | s/ruta |
|---|---:|---:|---:|---:|---:|
| Cycles, 1 sampling och OIDN på CPU | 51,034 s | 27,376 s | 1,279 s | 79,693 s | 0,53129 |
| Eevee, 2 samplingar via llvmpipe | 146,444 s | – | 1,371 s | 147,816 s | 0,98544 |

Totalsiffrorna inkluderar korta pauser mellan stegen. Första bildens interna Blender-tid var 0,59 respektive 1,51 s. Resterande 149 bilder tog i snitt 0,325 respektive 0,960 s. Befintlig shadercache kunde användas. Originalets sparade Blender-logg ger 236,29 s för samma 150 bilder, 247,46 s för alla 158. Den äldre mätningen saknar separat kodningstid. Den återanvändes utan omrendering. Namnet fast60 i rådata väljer bara renderingsinställningar i det här provet.

Enbart det separata CPU-filtret tog 0,183 s per ruta. Det överskrider redan gränsen om stegen körs i följd. Börja därför GPU-provet med originalet utan detta extra filter. Eevee-provet använde halv skuggupplösning, fyra skuggsteg och 128 MiB skuggminne. Inga provinställningar har införts i produktionen.

## Kvalitet på samma kamerarutor

![Original, Cycles med OIDN, Eevee. Rutor 18, 61 och 85.](../benchmarks/cloud540/jamforelse.png)

Jämför vänster till höger. Originalet har synligt brus under hakan. Cycles med OIDN jämnar ut bruset och mjukar upp små detaljer. Eevee ger kraftigare reflexer i håret, blekare kläder och svagare skuggor vid skorna. Blickar och munposer följer samma sparade Rhubarb-nycklar. Gråskale-SSIM för de 150 kodade bilderna mot originalet var 0,909782 för Cycles med OIDN och 0,796398 för Eevee. 1 betyder identiska gråskalebilder. Måttet avgör varken färgåtergivning, flimmer eller likhet med en extern TikTok-film.

Båda filerna har 150 bilder och ljud. short_qa.py hittade inga svarta bilder, oplanerade vita bilder, frysningar på minst 12 bilder eller oväntade bildhopp utanför de planerade klippen. Nytt material, längre sekvenser och kontinuitet mellan tio olika videor är oprövade.

[Original](../benchmarks/cloud540/reference.mp4) · [Cycles](../benchmarks/cloud540/cycles1-oidn.mp4) · [Eevee](../benchmarks/cloud540/eevee2.mp4) · [Rådata](../benchmarks/cloud540/)

## Tidsbudget

| Antagen takt | 5 s prov | 60 s video | 120 s video |
|---|---:|---:|---:|
| 0,15 s/ruta | 22,5 s | 4,5 min | 9 min |
| 0,05–0,10 s/ruta | 7,5–15 s | 1,5–3 min | 3–6 min |
| Realtid | 5 s | 1 min | 2 min |
| Cycles med CPU-filter | 79,693 s | 15,94 min | 31,88 min |
| Eevee på CPU | 147,816 s | 29,56 min | 59,13 min |

Långfilmerna är raka uppräkningar från fem sekunder. Vid denna takt blir tio filmer 2,66–5,31 timmar för Cycles och 4,93–9,85 timmar för Eevee. Målet 10–15 minuter per film ger 100–150 minuter per dag. En maskin som används hela budgeten sju dagar i veckan behöver 11 h 40 min till 17 h 30 min per vecka. Vid 0,15 s/ruta återstår bara 1–6 minuter för övrig produktion av en tvåminutersfilm. Vänta med 1080 × 1920 vid 30 fps tills 540-provet har marginal. Tidigare 60-fps-prov finns i [[Prestanda]].

## Kan molnet leverera?

- **Den här maskinen** har ingen exponerad GPU. EGL rapporterade OpenGL 4.5 med Mesa llvmpipe. Det betyder att processorn gör grafikarbetet. Blender loggade två EGL_BAD_MATCH vid start men skrev alla 150 bilder. Cycles hittade ingen CUDA-enhet och denna Blender-byggnad saknar OptiX. [Lokal mätning](../benchmarks/cloud540/gpu.json).
- **Eevee** behöver i detta Linux-test en fungerande grafikkontext med [OpenGL 4.3 eller senare](https://github.com/blender/blender/blob/v4.3.2/source/blender/gpu/opengl/gl_backend.cc). Kontrollera vilket grafikkort EGL anger och att Blender verkligen använder det under körningen. CUDA eller nvidia-smi ensamt styrker bara tillgång till beräkning eller drivrutin. Cycles kan använda CUDA eller OptiX utan samma krav på grafisk acceleration.
- **Kaggle** är första miljön att undersöka för ett tillåtet gratisprov. [Officiella CLI-dokumentationen](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md) listar T4 och L4 samt kommandon för att starta körningar, läsa status och hämta resultat. [Containerfilen](https://github.com/Kaggle/docker-python/blob/main/Dockerfile.tmpl) visar stöd för CUDA och Mesa. Den bevisar ingen tilldelning av GPU eller NVIDIA OpenGL. Tekniskt stöd för kommandon avgör inte om återkommande videoproduktion tillåts. Kontrollera [gränser](https://www.kaggle.com/docs/notebooks) och [villkor](https://www.kaggle.com/terms) innan test eller schemaläggning.
- **Google Colab** är främst en [interaktiv notebook för utbildning och forskning](https://github.com/googlecolab/colabtools). [Paketlistan](https://github.com/googlecolab/backend-info/blob/main/apt-list.txt) visar Mesa-bibliotek. Fri GPU-tillgång kan variera. Planera ingen obevakad videokö där. Bekräfta först om renderingsarbete utanför maskininlärning och automatiserade körningar är tillåtna i [aktuell FAQ](https://research.google.com/colaboratory/faq.html).
- **Begränsning** – inga anslutna notebook-sessioner. Villkors- och kvotsidorna svarade med HTTP 403 här. Ingen verifierad GPU-modell, sessionslängd, veckokvot, rätt till produktionsautomatisering eller uppmätt tid från dessa två tjänster. Inga betal-API:er eller hyrda servrar användes. Extra kostnad för proven var 0 kr. Daglig kostnadsfri kapacitet är inte säkerställd.
- **Three.js och Godot** – ett tillfälligt Blender-test exporterade ruta 61 till GLB med kamera, ljusexport aktiverad och animation avstängd. 366 noder, 23 material, en kamera och noll ljus överfördes. Båda originalens AREA-ljus föll bort. [KHR_lights_punctual](https://github.com/KhronosGroup/glTF/tree/main/extensions/2.0/Khronos/KHR_lights_punctual) omfattar riktat ljus, punktljus och spotljus. Three.js r180 använder WebGL 2 i WebGLRenderer. Godot 4.7.2 behöver en fungerande grafikdrivrutin för bildproduktion, dess headless-läge med dummy-drivrutin räcker inte. Ingen stilmässigt jämförbar hastighet kunde mätas där. Ingen motor byttes och ingen rigg byggdes om.

Se RESUME.md i projektroten för nästa prov och villkor för fortsatt arbete.
