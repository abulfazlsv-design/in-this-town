# RTX 4090 och snabbare export

[[Runpod]] · [[Docker]] · [[Molnrendering]] · [[Prestanda]]

**Rekommendation** – prova OptiX, fyra parallella FFmpeg-filter och x264 fast med CRF 15 i 540 × 960 och 30 fps. Behåll färger, skuggor, originalets fem samplingar, tre studsar och brusfilter. Bildkvaliteten från den riktiga GPU:n är fortfarande öppen. Kontrollera resultat på samma kamera innan en längre produktion.

## Docker-bild för FUSE

Se [[Runpod-start]] för aktuell version med krypterad resultatlagring. Använd inte den äldre bilden nedan på volymen som nekar ägarbyte.

## Tidigare validerad Docker-bild

`ghcr.io/abulfazlsv-design/in-this-town:87fd8db921608a2d8c2f008bb62bd7e0af95d2a2`

[GitHub Actions](https://github.com/abulfazlsv-design/in-this-town/actions/runs/52603111004) körde på standardmaskinen ubuntu-24.04 för ett offentligt projekt. Bygge 57 s, validering 154 s, publicering 72 s. Kontrollerna körde i containrar utan nätåtkomst till externa tjänster. Bilden testades med verklig dialog, Rhubarb, Blender, ffmpeg, samma byte i båda MP4-filerna, terminal, beständig Docker-volym, omstart, hämtning och simulerade stopp. [Stegtider](../benchmarks/rtx4090/actions.json) · [Verifierad bildidentifierare](../benchmarks/rtx4090/ghcr.txt). Äldre version finns i [[Dockertest]].

## Användarens mätning på Runpod

150 bildrutor, fem sekunder, samma RTX 4090. [Inrapporterade tider](../benchmarks/rtx4090/user-runpod.json). Testvideorna fanns inte tillgängliga för granskning.

| Motor | Blender | FFmpeg och ffprobe | Totalt | s/ruta | 120 sekunder, uppskattat |
|---|---:|---:|---:|---:|---:|
| Cycles OptiX | 18,11 s | 28,17 s | 46,30 s | 0,3087 | 18,52 min |
| Eevee | 33,71 s | 30,05 s | 63,76 s | 0,4251 | 25,50 min |

OptiX var 17,46 s snabbare totalt. Kodning och kontroll utgjorde 60,8 % av den rapporterade OptiX-tiden. Det finns ingen separat mätning för ffprobe på den maskinen. Man kan inte fastställa fördelningen mellan GPU-värdens filter, kodare, disk och kontroll i efterhand.

## Vad tar tid?

Nya lokala mätningar med FFmpeg 7.1.5 på moln-CPU. Samma 150 tidigare renderade PNG-bilder och ljud användes. Ny Blender-rendering ingår inte i tabellen. Mätningarna är hela processers väggtid. Dra inte slutsatser om RTX 4090-tider från dessa siffror.

| Lokalt arbete | Sekunder |
|---|---:|
| PNG-avkodning, färg och format till testsänka | 2,434 |
| Samma steg med nlmeans | 72,013 |
| Ursprunglig komplett FFmpeg-kodning | 79,471 |
| Ursprunglig ffprobe-kontroll | 0,247 |
| Parallell x264 fast med fyra filterprocesser, inklusive kontroll | 37,316 |
| Parallell x264 veryfast CRF 14, inklusive kontroll | 29,456 |

Den isolerade skillnaden var 69,58 s när det rumsliga brusfiltret nlmeans lades till. Det jämför bildområden runt varje pixel. De gamla femsekundersproven med fast60 och eevee2 använde en annan filterkedja. Den vanliga produktionen har kvar nlmeans. Att ta bort det sänkte SSIM till 0,821761 i ett kontrollprov. Testet användes endast för felsökning.

FFmpeg får nu arbeta med sex bilder per block. En process läser ett färdigt block och kör samma rumsliga filter med en tråd. När Blender producerar fler bilder kan andra processer bearbeta andra block. Den sista FFmpeg-processen tar emot filtrerade bilder i rätt ordning, lägger till färgjustering, eventuella manuella bilder och originalljud och skriver en MP4. ffprobe kontrollerar format, spår, upplösning, bildfrekvens, antal bilder och längd. Resultatet byter namn först när kontrollen lyckats.

- Parallell fast gick från 79,718 till 37,316 s, cirka 53 % kortare tid. En extra körning under samtidig CPU-belastning gav 48,537 s. Diagnostiska kontrollprov utan filter överlappade det extra provet. Absoluta hastigheter varierar.
- De två fast-versionerna gav exakt samma MP4, 4 946 683 byte med identisk SHA-256. veryfast gav 5 349 989 byte och SSIM 0,991079 jämfört med fast. Det är en liten mätbar skillnad. Den versionen är ett manuellt alternativ.
- Kodaren ensam, tre upprepningar per metod på samma avkodade YUV420p-bilder till testsänka, tog i median 3,236 s med fast och 1,692 s med veryfast. Filtret, avkodningen och ljudet ingår inte i den mätningen.
- NVENC finns som h264_nvenc i FFmpeg. Ett riktigt försök med en bild gav `Cannot load libcuda.so.1` utan NVIDIA-drivrutin. Bilden begär även drivrutinsfunktionen video. Alternativet `--encoder nvenc` testar drivrutinen före rendering och väljer P5, HQ, VBR och CQ 15. Det avlastar H.264-kodningen. nlmeans ligger kvar på CPU. Varken tid eller kvalitet med NVENC har verifierats på 4090.
- Ett åttarutorsprov i Docker med två filterprocesser kördes med verklig överlappning. Blender tog 59,386 s och hela provet 61,246 s. 1,859 s återstod när Blender avslutades. Detta är ett funktionstest på en annan moln-CPU, inte en uppskattning av GPU-tiden.

## Läs tiderna rätt

I results.json är total_s väggtiden för hela femsekundersprovet. blender_s och ffmpeg_wall_s överlappar vid parallell körning och får inte adderas. ffmpeg_wall_s innefattar väntan på bilder. after_render_s visar återstående arbete efter Blender inklusive kontrollen. ffprobe_s är separat. filter_worker_sum_s är en summa av samtidiga processer, inte väntetid. Använd --workers 0 för ett sekventiellt kontrollprov. För en separat analys av befintliga bilder, kör följande i projektroten med en ny utmatningsmapp. Kontrollfilmerna utan filter är inte godkända för publicering.

```bash
python3 dialogue/profile_encode.py local/dialogue/frames benchmarks/dialogue/dialogue.wav local/profil
```

[Lokala rådata](../benchmarks/rtx4090/) · [Filterprofil](../benchmarks/rtx4090/local-profile.json) · [Kvalitet](../benchmarks/rtx4090/quality.json) · [Kodartider](../benchmarks/rtx4090/codec-only.json)

## Målet för två minuter

120 s × 30 fps är 3 600 bilder. Hela produktionen får i snitt ta 25–37,5 s per fem sekunders film för att rymmas inom 10–15 minuter. Med en oförändrad Blender-tid på 18,11 s får det återstå högst 6,89–19,39 s per prov inklusive allt annat. Delmålet under 0,15 s/ruta kräver under 22,5 s totalt eller mindre än 4,39 s utöver Blender. Då skulle 120 s från förberedd scen ta under nio minuter. Manus, röster, scenbygge, eventuell kötid, sparande och leverans behöver egen marginal.

En rent teoretisk perfekt överlappning av de tidigare 18,11 och 28,17 sekunderna ger 28,17 s, cirka 11,27 minuter för två minuter film. Det förutsätter oförändrad hastighet och inga start- eller slutkostnader. Ny verklig tid måste mätas i nästa uttryckligen godkända GPU-prov. Använd bilderna 18, 61 och 85 samt hela rörelsen för att granska hår, kläder, skuggor, synk och flimmer. Ingen ny grafik eller ändring av modellerna har gjorts.

## Granskningsfiler och tester

- [x264 fast, samma byte som tidigare](../benchmarks/rtx4090/cpu-x264.mp4) och [veryfast CRF 14](../benchmarks/rtx4090/cpu-veryfast.mp4) visar samma 150 CPU-renderade bilder med ljud, 5,000 s. De är lokala jämförelsefiler. Det finns ingen ny OptiX-video i mappen.
- [23 tester](../benchmarks/rtx4090/tests.txt) godkändes lokalt. Stopptesterna använder en simulerad HTTPS-klient. De kontrollerar att endast den aktuella Podden stoppas och att stopp uteblir vid exempelvis misslyckad synkning, bortfall av volym, skadad fil eller utan aktiverat stopp. Ingen riktig Pod kontaktades.
- Docker-provet använde en volym där rotmappen tillhörde root. Efter omstart öppnades en ny terminal. MP4 och resultat kunde laddas ner med samma SHA-256-värden. Ett första försök avvisade även Docker-volymer som låg på overlay. Kontrollen accepterar nu en explicit monterad Docker-volym där.
- [Chromium-testet](../benchmarks/rtx4090/browser.txt) använde en tillfällig lokal webbserver och slumpmässig kod. Formuläret levererade 4 946 683 byte med oförändrad SHA-256. Fel kod gav HTTP 403. Varken Runpods externa HTTPS-proxy eller deras webbterminal har provats live med den här bilden.
