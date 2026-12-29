# Testprotokoll för renderingsbilden

[[Docker]] · [[Molnrendering]] · [[Kvalitetskontroll]]

## Vad kontrollerades?

Projektet är offentligt. GitHubs prisinformation bekräftade kostnadsfri användning av standardmaskiner i offentliga projekt och kostnadsfri lagring och överföring av containerbilder. Körningen använde ubuntu-24.04. Administrations-API:t för Actions-behörigheter gav HTTP 403. Att jobbet faktiskt startade bekräftade att Actions var tillgängligt. Inga betalda GPU-resurser, Runpod-jobb, externa röster eller nycklar användes.

- [Första körningen](https://github.com/abulfazlsv-design/in-this-town/actions/runs/52517178708) byggde bilden. Valideringen misslyckades och publiceringen hoppades över. Nedladdning av hela Actions-loggen gav HTTP 403. Vid lokal körning påträffades en tom inledande rad i Rhubarbs versionsutskrift och returvärde 1 från Flites versionskommando. Den nya kontrollen ignorerar omgivande blanktecken och kräver en verklig WAV från Flite.
- Blender 4.3.2, byggrevision 32f5fdce0a0a, listar både CUDA och OptiX. Vi använde Debian 13 och FFmpeg 7.1.5 med Flite 2.2 och Rhubarb 1.14.0. Docker körde som användaren render, utan nätverk under funktionstesterna. Källfilerna under assets är oförändrade.
- Lokal rättad bild har ID `sha256:8a6cdd5a3b176e1e92ba90e81aafa89d4d7d0cf22bc8daae3412fcc560b91688`. Den identifieraren gäller den lokala Docker-bilden. Den är inte ett registerdigest.
- [17 enhetstester](../benchmarks/docker/unittest.txt) passerade. Testerna täcker bland annat tystnad, kameraklipp, bildklocka, renderarval och avslag av ofullständiga eller för långsamma resultat.
- [EGL](../benchmarks/docker/egl.json) rapporterade Mesa llvmpipe 4.5. Värden hade ingen NVIDIA-enhet. [Tre negativa prov](../benchmarks/docker/gpu-checks.json) med eevee, optix och cuda avbröt alla före första PNG och lämnade inga lyckade GPU-resultat. Prestandakravet under 0,15 s/ruta är öppet.

## Hur mättes tiden?

Det lokala dialogprovet körde det rättade testskriptet via standardindata i första containern. De två lokala bilderna skiljer sig i testskriptet. Skriptets SHA-256 kontrollerades mot den ombyggda bilden. Tider inkluderar start av processer i respektive steg. Annat arbete på samma molndator, bland annat Docker-bygget, överlappade detta prov. Det visar att flödet fungerar. Jämför inte hastigheten med ett isolerat GPU-prov.

[Det tidiga provet på värden](../benchmarks/docker/host-3frames.json) körde tre rutor samtidigt som grundbilden packades upp. Detta var ett separat funktionstest, utanför Docker. Använd femsekundersprovet i [[Docker]] för jämförbara framtida hårdvarumätningar.

## Resultat och publicering

[GitHub Actions 52517598319](https://github.com/abulfazlsv-design/in-this-town/actions/runs/52517598319) lyckades efter rättningen. Bygget tog 58 s, den isolerade CPU-valideringen 123 s och publiceringen 76 s. [Stegtider](../benchmarks/docker/actions.json) kommer från GitHubs jobb-API. Valideringen omfattade enhetstester, hela dialogprovet och tre rutor ur den arkiverade scenen. Samma bild publicerades efter godkänt resultat. GitHubs paket-API gav HTTP 403 för integrationen, men Docker hämtade [manifestet](../benchmarks/docker/ghcr-manifest.json) och verifierade dess digest via registret.

- **Tagg** `ghcr.io/abulfazlsv-design/in-this-town:9059f202c72bd60e7c8b04140c8a2f973fa38039`
- **Digest** `sha256:1f19adc3e0e9ff2fc107e8148a8625969f1c67b89d8a9109632cccd08e8e781e`
- **Källkod** [9059f20](https://github.com/abulfazlsv-design/in-this-town/commit/9059f202c72bd60e7c8b04140c8a2f973fa38039)

| Lokalt dialogprov | Uppmätt tid |
|---|---:|
| Ljud, Rhubarb, animation och kontroll | 9,9975 s |
| Rendering och PNG inklusive start av Python | 251,7963 s |
| FFmpeg, filter och exportkontroll | 18,3828 s |
| Totalt för 30 bildrutor | 280,1766 s |

[MP4](../benchmarks/docker/smoke.mp4) · [Mätvärden](../benchmarks/docker/smoke.json) · [Bild- och ljudkontroll](../benchmarks/docker/qa.txt)

Kim säger ”Hey!” och Rio svarar ”What?”. Båda spåren är 1,000 sekund långa. 30 bilder i 540 × 960, H.264, AAC, 48 kHz. Blender kontrollerade munformerna B, C och F samt 15 vilorutor. Bildanalysen hittade inga svarta bilder, oplanerade vita bilder, oväntade hopp eller frysta partier på minst 12 rutor. Stickprov på rutorna 7 och 20 visade skolmiljön, olika munformer och kameravinklar.

[Självständigt CPU-prov](../benchmarks/docker/cpu-3frames.json) med den slutliga lokala bilden använde tre rutor från den arkiverade dialogen. Blender tog 16,7694 s och kodning med kontroll tog 1,6497 s. Hela provet tog 18,4217 s inklusive mellanliggande arbete, i snitt 6,1406 s/ruta. Det är för kort för ett produktionsbeslut. Hårdvaruaccelererad tid och bildkvalitet återstår att verifiera.
