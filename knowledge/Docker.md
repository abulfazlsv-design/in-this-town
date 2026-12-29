# Blender i Docker

[[Start]] · [[Molnrendering]] · [[Prestanda]]

Målet är tio unika filmer per dygn. Grundprofilen heter `preview` och ger stående 540 × 960 i 30 fps. Behåll [[Modeller]] och School V2. Byt inte produktionsprofil enbart på grund av en kort mätning. Jämför först bildrutorna 18, 61 och 85 samt hela rörelsen med [originalet](../benchmarks/cloud540/reference.mp4). Kontrollera munformer, hår, kläder, skuggor och flimmer.

## Hämta den testade bilden

Se [[Runpod-start]] för den nya bilden med krypterad lagring på FUSE. [[Dockertest]] gäller den tidigare versionen. Använd denna version på en redan tillgänglig Linuxvärd. Det lokala namnet town:gpu i exemplen ska peka på den hämtade bilden eller på ett eget kontrollerat bygge.

```bash
bild=ghcr.io/abulfazlsv-design/in-this-town@sha256:8b9de0cdfcb058f5ce2270cc607ed153f6920a5cb0a4f700611889a5c2c966f1
docker pull "$bild"
docker tag "$bild" town:gpu
```

## Bygg och kontrollera utan externa tjänster

Docker-imagen innehåller python3-cryptography. Vid fristående Python-tester i en annan Linuxmiljö krävs också paketet cryptography. `docker/check_pod.sh` provar både privat och krypterad lagring. Den andra containern kör med borttagen rätt att byta ägare och en testmapp med läge 0777. En riktig FUSE-montering behöver kontrolleras separat.

Kör i projektets rot på en Linuxvärd med Docker för AMD64. Ingen programvara behöver installeras på skolans Mac.

```bash
docker build -t town:gpu .
docker run --rm --network none town:gpu python3 -m unittest -v
docker run --rm --network none town:gpu python3 docker/smoke.py
bash docker/check_pod.sh town:gpu
```

Bygget kräver internet. Om molnets HTTPS-proxy har en egen betrodd CA, använd `docker build --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -t town:gpu .` med värdens kompletta certifikatkedja. Den monteras bara under installationen. Dockerfilen låser grundbilderna med SHA-256. Den kopierar Blender 4.3.2 ur LinuxServers bild för AMD64. Vår Debian-bild använder Python 3, Pillow, NumPy, FFmpeg och ffprobe 7.1.5, Flite både som program och som FFmpeg-filter, EGL, GLVND och bibliotek för X11. Rhubarb 1.14.0 och OIDN 2.5.1 hämtas med projektets kontrollsummor. Det äldre filtret OIDN används endast av fast60. Om Debian slutar erbjuda exakt paketversion ska bygget stoppa. Uppdatera då den verifierade paketkällan innan nästa bygge.

Testet använder lokala Flite-röster för Kim och Rio. Det bygger en kopia av Town-2, kontrollerar Rhubarb-former per bild i Blender, exporterar PNG och kodar H.264 med AAC. Det kontrollerar bildstorlek, antal, variation, ljudlängd och avkodning. Produktionskommandot sparar vald renderare i timing.json, samt Blenders uppgifter i render.json och render.log. Använd en ny utmatningsmapp per prov.

## GPU-prov på en redan tillgänglig kostnadsfri värd

Kräver en kompatibel NVIDIA-drivrutin, NVIDIA Container Toolkit, åtkomst till GPU 0 och fungerande OptiX respektive NVIDIA EGL med OpenGL 4.3+. Kommandona nedan bokar ingen server. Kör bara på en värd där användningen är godkänd och kostnadsfri. En GPU i nvidia-smi bevisar inte fungerande grafikacceleration.

```bash
docker volume create town-results
docker run --rm --network none --gpus device=0 town:gpu python3 dialogue/cloud_gpu.py
docker run --rm --network none --gpus device=0 -v town-results:/work town:gpu \
  python3 dialogue/cloud_bench.py /work/optix optix --workers 4
docker run --rm --network none --gpus device=0 -v town-results:/work town:gpu \
  python3 dialogue/cloud_bench.py /work/eevee eevee --workers 4
```

Kör i följd för att undvika konkurrens om GPU:n. Cycles väljer bara ett kort och behåller fem samplingar och tre studsar. Alternativet `cuda` är ett separat prov. Eevee väljer bara NVIDIA via EGL, med 16 samplingar och skuggor på. GPU-valen ska stoppa vid saknad enhet. De äldre metoderna eevee2, eevee4 och fast60 är jämförelseprofiler som inte kan användas som GPU-intyg.

Kommandona med /work använder en Docker-volym. För /workspace, webbhämtning och stopp på en Pod gäller [[Runpod]].

Varje prov mäter ruta 1–150 från samma sparade skoldialog. results.json visar Blender med processstart och PNG, FFmpeg med ljud och kontroll av filen, samt sekunder per färdig ruta. Förberedelse av nytt manus, ljud, scen och filöverföring mäts separat. Fem sekunder ska ta **under 22,5 s**. Realtid kräver högst 5 s. Bevara resultat, logg och Dialogue.mp4 utanför en tillfällig container.

## Samma val i produktion

Efter godkänd stil och tid kan man använda en sparad results.json med `--benchmark`. Här är ett exempel för en redan godkänd OptiX-mätning. Byt sökväg för Eevee. Använd en ny mapp och montera privata ljud och manus separat, skrivskyddat.

```bash
docker run --rm --network none --gpus device=0 -v town-results:/work \
  -v "$PWD/local/manus:/input:ro" town:gpu \
  python3 dialogue/produce.py /input/script.json /work/avsnitt-001 \
  --preset preview --benchmark /work/optix/results.json
```

Detta granskar tid, storlek, profil, 150 rutor och enhetsuppgift. Det gör ingen automatisk visuell bedömning. Använd samma maskin och bildversion som vid testet. Vid separata steg väljs motor i prepare, render läser det sparade valet och encode kontrollerar det. Ett motstridigt val stoppas. Explicit `--renderer` är ett manuellt val för tester. Utan val används Cycles på CPU.

## GitHub Actions och GHCR

[Arbetsflödet](../.github/workflows/render-image.yml) kör på den offentliga huvudgrenen vid relevanta ändringar eller manuell start. Det använder standardmaskinen ubuntu-24.04 och avstår om projektet är privat. Automatiska tester har nätverket avstängt i containern. Endast samma testade bild får publiceras efter lyckade tester. Taggen är hela Git-commitens SHA. Inga Runpod- eller ElevenLabs-nycklar behövs. Ett privat GHCR-paket kräver läsrättighet för hämtning.

Vid kontrollen anger GitHub att [standardmaskiner för offentliga projekt är kostnadsfria](https://docs.github.com/en/billing/concepts/product-billing/github-actions) och att [lagring och överföring av containerbilder är kostnadsfria](https://docs.github.com/en/billing/concepts/product-billing/github-packages). Kontrollera igen om GitHub ändrar villkoren, projektet blir privat eller annan maskintyp övervägs.
