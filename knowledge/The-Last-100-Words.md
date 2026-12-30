# The Last 100 Words · öppningen

[Animerad scen utan ljud](../shots/last100/Silent.blend) · [Blender-kontroll](../shots/last100/timing.json) · [[VAL]] · [[Eli-v4]]

## Läget

15,00 sekunder i Blender 4.3.2. Alla 450 rutor har nyckelbilder. Inga bilder eller filmer har renderats för avsnittet. Inga rösttjänster behövs. Behåll de två privata inspelningarna och använd endast den kontrollerade mixen vid export.

| Tid | Handling |
|---|---|
| 0–5 s | Talaren i röd keps lutar sig mot Kai. Räknaren visar 9 i första rutan och minskar vid ruta 2, 8, 14, 41, 47, 69, 89, 95 och 108. Rött ljus i siffran vid noll. Fallet har fördröjda lemmar, markkontakt, två efterrörelser, duns och kameraskakning vid ruta 125. |
| 5–8 s | Kameran backar upp över staden. Upp till fyra räknare syns samtidigt. Bakgrundsfigurerna har egna korta samtalsrörelser. |
| 8–11 s | Klipp mellan Prince med guldkedja, Bea och Jay. Prince når 8,472,193 ord i bild. |
| 11–15 s | Kameran går mot Eli. På ”hundred” vid 12,50 s visas 100 WORDS LEFT. Rösten tar slut vid 13,08 s. Blicken och reaktionen får 1,92 s fram till klippet. |

## Godkända underlag och scenval

Utgå från [[Eli-v4]] och den verifierade riggen. Avsnittets kläder, utbyggda gata, ansiktsdetaljer och kamera gäller bara scenkopian. Eli har svart huvtröja, mörka vida jeans och vita sneakers. Fem nya figurer delar Crowds V4-geometri. Originalens referensbild, rigg, ljus och färghantering finns kvar. Scenens nya utseende behöver bedömas i den första GPU-filmen.

- Använd den renare Favela-tagningen på 3,96 s från ruta 1. Rhubarb 1.14.0 ger munformer. Första stavelsen och en m-stängning korrigerades manuellt. Fallet är nyckelbildsanimerat med markkontakt beräknad från figurens geometri.
- Använd den senast bifogade ElevenLabs-inspelningen på 8,08 s från ruta 151. Den innehåller den beställda engelska texten. Röstens konto-ID går inte att verifiera i ljudfilen. Eli och Kai har stängd mun. Berättarrösten driver inga munformer.
- Tiderna för de 36 orden är avlyssnade och avrundade till respektive bildruta. Vitt Poppins Bold med mörk kontur och aktivt ord i gult. Egenljud för tick, landning och avslöjande. Ingen musik.
- Privat projektfil i paketet är `local/words/master/Episode.blend`. Öppna den för redigering. Tre separata ljudspår är inpackade. Spara alltid ljudversionen under `local/`. GitHub och Docker får endast den ljudfria scenen. Publicera aldrig paketet, råfiler, mix eller privat Blender-fil.

## Kontroller som redan är gjorda

- Alla 43 enhetstester godkändes lokalt. Den sparade V4-referensbilden stämde byte för byte. Den kontrollen gäller originalgrafiken.
- Båda Blender-filerna öppnades på nytt. 450 rutor kontrollerades i den ljudfria filen med samma animation. Kontrollerna omfattade bland annat huvudpersonens placering, textens bildgränser, markerade ord, räknare, blinkningar, stängda munnar och stödben. Största uppmätta glid hos en planterad fot för Eli, Jay och Rue var 0,0000181 Blender-enheter.
- Ljudfilerna i den privata Blender-filen stämde byte för byte med källorna. Mixen innehåller 720 000 mono-ljudprov vid 48 kHz. Efter avdrag av effekterna var största avvikelsen från de två separat avkodade originalen under 0,00000002. Ingen tidssträckning.
- En provkörning avbröts avsiktligt före Blender-start med den kontrollerade mixen. Enhetstest kontrollerar argumenten för ruta 1–450 och OptiX utan att starta renderaren. En saknad eller ändrad mix stoppar exporten. Andra jobb behåller tidigare gräns.
- Återstår att visuellt bedöma synk, kontakt, kropparnas överlappning, blickar, ljus och läsbarhet i rörelse. Den statiska GPU-tiden från [[Eli-prestanda]] gäller en annan scen.

## Produktion enbart efter nytt godkännande

Befintlig V4-image enligt [[Docker]] och [[Runpod-start]]. Se tidigare problem med hämtningen i [RESUME](../RESUME.md). För inte över material till en Pod före godkännande. Använd då privat överföring till en åtkomstskyddad lokal katalog i containern. Lägg inte okrypterade ljudfiler på nätverksvolymen. Kör som användaren render (UID 10001) eller se till att render äger den privata katalogen med läge 0700. Skydda hemligheter och använd ett unikt jobbnamn.

Från roten av det uppackade privata projektet, kontrollera först att lagringsprovet säger encrypted och att hämtningen på HTTP 8080 är tillgänglig. Kör först därefter jobbet vid beviljad GPU-tid.

```bash
town storage-check
python3 -I shots/last100/run.py last100-01 --renderer optix --frames 450 --workers 4
```

Jobbet kräver krypterad lagring. Koden använder den ljudfria scenen och mixen i `local/words/master/dialogue.wav`. För en säker lokal fil på annan plats finns `TOWN_EPISODE_AUDIO`. Blender kör Cycles OptiX, 36 samplingar, tre studsar och 540 × 960 i 30 fps. FFmpeg 7.1.5 använder den befintliga parallella NLMeans-kedjan, x264 CRF 15 och AAC. Hämta Dialogue.mp4, mätvärden och manifest via ordinarie hämtning. Kontrollera stopp i RunPod. Kommandot i sig begär inget automatiskt stopp.

## Vid redigering

`shots/last100/` innehåller ord och räknare i story.py, rollbesättning och kläder i cast.py, ansikten och fall i action.py, kamera och text i camera.py. Gången delas med [[Halsningen]] via dialogue/motion.py. För att skapa en ny arbetskopia från de privata källorna och words.json i paketet behövs en tom målmapp som skapas av första kommandot. Ingen rendering sker.

```bash
python3 shots/last100/audio.py nytagning
blender -b -Y assets/Eli-V4-Rig.blend --python-exit-code 1 -P shots/last100/build.py -- local/words/nytagning
blender -b -Y local/words/nytagning/Silent.blend --python-exit-code 1 -P shots/last100/check.py
```

Kontrollen gäller den låsta ordtidslinjen. Varje ny sparad scen behöver sin egen kontrollsumma. Flytta endast kontrollerad Silent.blend och tillhörande timing.json till den publika scenmappen.
