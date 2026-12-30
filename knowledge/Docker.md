# Eli V4 · Docker och RTX 4090

**För att köra den nya animationen, använd [[Halsningen|Hälsningen]].** Det statiska provet nedan är redan avklarat på RTX 4090 på 29,89 s enligt användaren. Upprepa det inte. Behåll [[Runpod-start|befintlig privat mall]], volym, lagringsnyckel, hämtningskod, port 8080 och tomt startkommando. Ingen Pod eller GPU har startats. Använd följande kommandon först efter ett eget kostnadsgodkännande för GPU-testet.

## Image

```text
ghcr.io/abulfazlsv-design/in-this-town:8260c540f2db8e719343f704002736ce5fc39ccd
```

[GitHub Actions](https://github.com/abulfazlsv-design/in-this-town/actions/runs/52745140744) · [Validering](../benchmarks/eli-v4/ghcr-actions.json) · [Publicerad version](../benchmarks/eli-v4/ghcr.txt)

Använd exakt tagg. GHCR svarade med HTTP 200 vid anonym hämtning av manifestet. Dess SHA-256 och bildens Git-version verifierades. Bygget är för Linux amd64 och innehåller Blender 4.3.2, FFmpeg 7.1.5, Rhubarb 1.14.0, Flite och endast Eli V4. Dockerfil, startpunkt, kryptering, webbserver och hämtning är oförändrade. Standardmaskinen i det offentliga projektet kontrollerade programmen, 35 tester, riggen och OptiX-stödet i Blender utan att rendera. GitHubs standardmaskin saknade NVIDIA-enhet. Användarens senare prov på RTX 4090 finns i [[Eli-prestanda]].

## I webbterminalen när provet har godkänts

Kontrollera att rätt kort är synligt, att lagringen är krypterad och att sidan på HTTP 8080 är tillgänglig via Runpods HTTPS-proxy. Vid fel ska jobbet inte startas.

```bash
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
town storage-check
```

Förväntat är ett RTX 4090 och `Lagringsprov OK (encrypted), UID 10001. Ingen rendering.` Kontrollera att nyckeln är densamma som tidigare. Kör först OptiX. Använd ett nytt jobbnamn vid upprepning.

```bash
town job eli-v4-optix-01 --renderer optix --frames 150 --encoder x264 --workers 4 --grace 120
```

Endast om en separat jämförelse behövs och GPU-tiden är godkänd, kör därefter Eevee. Ett avslutat jobb kan ha stoppat Podden.

```bash
town job eli-v4-eevee-01 --renderer eevee --frames 150 --encoder x264 --workers 4 --grace 120
```

Båda använder samma statiska rigg i 512 × 910, 30 fps med tyst ljud, NLMeans och fyra parallella filterprocesser. OptiX har 36 samplingar och tre studsar. Eevee är diagnostik med 16 samplingar. Se [[Eli-prestanda]] för kvalitetsavvikelserna. Ett femsekundersprov av en stillastående scen visar inte kostnaden för animation.

## Hämtning och stopp

Vänta på `Verifierat krypterat jobb` följt av jobbnamnet. Använd **Connect → HTTP 8080** med samma namn och hämtningskod. Hämta `results.json`, `Dialogue.mp4` och `manifest.json`. För ett fristående jobb går det att ersätta `town job` med `town submit` och följa loggsökvägen som skrivs ut.

`--grace 120` ger två minuter för hämtning enbart om automatiskt stopp är aktiverat med `TOWN_AUTO_STOP=1` eller `--stop`. Väntan räknas som aktiv Pod-tid. Utan automatiskt stopp måste Podden stoppas manuellt efter hämtning. Vid fel kan den fortsätta debiteras. Kontrollera alltid status i Runpod. Se [[Runpod]] för villkor och skydd.

## Bedöm resultatet

- Kontrollera `device`, `renderer`, `pipeline`, `resolution`, `samples` och `bounces`. Enhetsnamnet för OptiX ska innehålla RTX 4090.
- `total_s` ska ligga under 22,50 s för 150 bilder, alltså `seconds_per_frame < 0.15`. Tiden inkluderar Blender, filtrering, kodning och ffprobe. Kontroll av referensen, krypterad lagring, nedladdning och start av Pod tillkommer.
- `startup_s` och `load_s` ingår i `blender_s`. `frame_s` anger Blenders bildtider inklusive PNG. `warm_mean_s` gäller bild 2–150. `ffmpeg_wall_s` inkluderar väntan på Blender och överlappar därför renderingen. `after_render_s` visar hur mycket tid som tillkommer efter Blender.
- `reference_check` jämför filtrerad bild 1 före videokomprimering med originalet. Vid exakt matchning är `identical_pixels` 465 920 och `mae_rgb` noll. Granska även den hämtade filmen. Ett snabbt test godkänner inte automatiskt bildkvaliteten.

## Publicering

Vanliga ändringar i bildens byggunderlag valideras utan video. Endast en uttryckligen beställd benchmark-publicering får använda ägarens commitprefix `[publish-v4-benchmark] ` på main. Den publicerar det kontrollerade bygget utan videotest. Den separata manuella körningen med `video_approved` kräver fortfarande tillstånd för videoprovet.
