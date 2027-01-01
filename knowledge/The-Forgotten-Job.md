# The Forgotten Job

[[Start]] · [[VAL]] · [[Eli-v4]] · [[Runpod-start]] · [[Docker]] · [[Kodning]]

## Leveransläge

40,00 sekunder, 1 200 bildrutor, 30 fps och 540 × 960. Scenen bygger på Eli V4 och Sunny Buns i den befintliga staden. Användaren har beställt helversionen. Privat arbetskopia med den bifogade musiken och egna ljud från köket. Inga ersättningsröster. De nio verkliga tagningarna, deras ordtider, slutlig läppsynk och slutrendering återstår. Ingen publicering ingår.

## Manus och reserverade ljudfönster

| Sekunder | Roll | Exakt replik |
|---|---|---|
| 0,06–1,87 | Boss | ELI! WHAT ARE YOU DOING?! |
| 2,00–3,97 | Eli | Wait… I work here? |
| 4,00–9,99 | Narrator | In this town, every Monday, everyone loses one random memory. And today, Eli forgot how to do his job. |
| 10,00–16,91 | Narrator | He'd worked here for three years, but now he couldn't even remember how to make a burger. |
| 17,00–22,65 | Narrator | Then he noticed his coworker. So he copied every single move he made. |
| 27,00–28,94 | Narrator | Somehow, it actually worked. |
| 29,12–33,65 | Boss | Congratulations, Eli! You're our new manager! |
| 34,00–37,08 | Boss | Your first assignment? Train the new guy. |
| 38,00–39,29 | Eli | I'm cooked. |

De sista sekunderna i härmningen är avsiktligt utan tal. Max kliar sig, Eli följer efter med 0,48 sekunders fördröjning. Brödet landar och en serveringsklocka hörs. Chefens erbjudande följs av en ny namnbricka. Den sista kamerarörelsen återgår till öppningens grill. Se [25 kamerainställningar](../shots/forgotten/storyboard.py).

## Till ChatGPT med anslutna tjänster

Kör stegen i en privat arbetskopia av projektet. Behåll mappstrukturen i det privata paketet. Blender 4.3.2, FFmpeg 7.1.5, Python 3.11 eller senare och Rhubarb 1.14.0 krävs i förberedelsemiljön. Använd befintlig infrastruktur. Starta ingen GPU under ljudförberedelsen.

1. Kontrollera anslutningarna, rösten mot namn och id i `local/forgotten/voice-plan.json`, RTX 4090, befintlig mall, volym, privat transport, hämtning och rätt att stoppa just denna Pod. Hämta pris inklusive avgifter, saldo och modellens verkliga kreditpris. Redovisa beräkningen för användaren före start. Högst 500 ElevenLabs-krediter och 1 USD för avsnittet. Inga påfyllningar, abonnemang eller betalda omtagningar. 428 tecken ger 428 krediter vid 1 kredit per tecken före eventuella påslag. 15 minuter är ett föreslaget tak inklusive start, kontroll, hämtning och stopp. Beräkna högsta pris som timpriset delat med fyra plus samtliga övriga avgifter. Det gamla statiska provet ger cirka 239 sekunders GPU-tid vid samma hastighet. Ny scen och större bild kan kräva mer tid. Ingen aktuell prisuppgift finns här.
2. Anropa `python3 shots/forgotten/handoff.py check`. Kontrollera offerterna med `python3 shots/forgotten/handoff.py quote --usd-hour TIMPRIS --other-usd AVGIFTER --credits KREDITER`. Detta är en beräkning. Säkerställ ett oberoende stopp på leverantörssidan inom taket innan GPU kan debiteras. Om pris, överföring eller stopp inte kan säkras, avbryt innan köp.
3. Använd anslutningen till ElevenLabs med teckentider. Kontrollera historik och tidigare svar först. En tagning per text i den privata planen med exakt dess text och samma godkända röst. Inga tillagda regianvisningar i talet. Låt chefen låta bestämd, Eli förvirrad och berättaren snabb. Under `local/forgotten/voices/` ska varje svar sparas som filnamnet i planen. Varje JSON innehåller `voice_id` från den verifierade beställningen, `audio_base64` för ljudet samt originalets `alignment` med `characters`, `character_start_times_seconds` och `character_end_times_seconds`. Ett oklart svar får aldrig utlösa en ny debitering.
4. Kör `python3 shots/forgotten/handoff.py prepare`. Verktyget läser tagningarna lokalt, kontrollerar text och tid, skapar talmix och läppsynk för chefens och Elis fem repliker och bakar samma animation med rätt undertexter. Endast korta överskridanden justeras med FFmpeg, högst 18 procent med bibehållen tonhöjd. Kontrollera särskilt sådana ordstarter i mixen. Vid fel, bevara tagningarna och rätta lokalt. Kontrollera det färdiga paketets SHA-256. Endast den godkända mixen och den tysta scenen behövs på GPU:n.
5. Kontrollera pris och tillgång igen. Använd endast en dedikerad RTX 4090 i befintlig In This Town-mall. Ingen ny image. Använd autentiserad privat filöverföring av `local/forgotten/Forgotten-GPU.zip` till skyddad temporär katalog under /tmp, UID 10001, läge 0700. Vid förkonfigurerad SSH med verifierad värdnyckel kan anslutningen köra `python3 shots/forgotten/transfer.py SSH_ALIAS PODID` som kontrollerar Pod-id, SHA-256 och ZIP och skriver ut den nya mappen. Vid annan privat transport, jämför SHA-256 efter överföring och packa upp där. Lägg aldrig klartext på FUSE-volymen. Bekräfta GPU-modell, OptiX, tillräckligt utrymme, `town storage-check` med encrypted, privat HTTPS-hämtning på 8080 och separata hemligheter för lagring, hämtning och Pod-stopp. Avbryt och stoppa vid fel.
6. Starta mottagaren från den anslutna miljön med `python3 shots/forgotten/receive.py PODID` och hämtningskoden i dess skyddade miljö. Starta därefter i projektroten på Podden med kommandot nedan. Mottagaren verifierar manifest, scen, fil, spår, dimensioner, antal rutor och full avkodning.

```bash
python3 -I shots/forgotten/run.py
```

7. Övervaka båda processerna. RunPod-integrationen ska stoppa direkt efter verifierad hämtning och även vid fel. Kontrollera faktiskt stopp i tjänsten. Det befintliga skriptet begär dessutom stopp efter 90 sekunders hämtningsfönster när krypterad lagring verifierats. Det skyddar inte mot alla fel och ersätter inte den oberoende stopptiden. Radera ingen Pod eller volym. Leverera `local/forgotten/master/The-Forgotten-Job.mp4` privat efter granskning av synk, kontakt, flimmer, klipp och loop. Redovisa faktisk kostnad. Ingen manuell terminalhantering för användaren.

## Teknik och avgränsning

V4-material och ljus, 36 samplingar, tre studsar, Cycles OptiX, fyra parallella NLMeans-arbetare, x264 fast CRF 8 och AAC. Arbetsmixen innehåller endast den levererade 45-sekundersfilen med loopövergång och effekter. 1 920 000 ljudprov vid 48 kHz. Inget ljud från referensfilmerna ingår. Undertexterna använder preliminära ordstarter i arbetsversionen. Den får inte skickas till slutrendering. De anslutna tjänsterna ansvarar för verklig röstgenerering, pris, överföring och Podens livscykel. Detta arbetsutrymme saknar dessa anslutningar.

## Verifiering · 2027-01-01

- 49 befintliga tester och fyra lokala avsnittstester passerade efter rättning av en feltext och separata utmappar i testet. Kör avsnittstesterna med `python3 shots/forgotten/test_forgotten.py`. Ingen röst eller rendering ingår i testerna.
- Originalets referenskontroll gav 465 920 identiska pixlar. Sex rollfigurer kontrollerades över 1 200 bildrutor. Samtliga 7 200 vilolägen var stängda. Det verifierar inte läppsynk med tal. Handkontakten justerades med kollisionskontroll mot hår och keps under 30 respektive 31 bildrutor. Alla andra interaktioner behöver fortsatt granskas i rörelse.
- Privata Blender-kopian öppnades på nytt. Inbäddat ljud överensstämde byte för byte med den lokala mixen. Förberedelsepaketets 64 filer kontrollerades i en separat katalog. Originalet ligger privat, Git innehåller arbetsversionen utan ljud. Direkt åtkomst till RunPod MCP gav HTTP 401. Ingen livekontroll av RTX 4090, priser, debitering, SSH eller stopp var möjlig. Kostnad i denna miljö för RunPod och ElevenLabs var noll.
- Tre Cycles-bilder från riktiga scener i arbetsversionen. Blick och munnar följer ännu inget tal. Ruta 8 och 1158 togs före korrigeringen av handkontakten i mitten. Ruta 686 visar korrigeringen. Bildtexten har preliminära ordtider.

![Öppning](Forgotten/8.png)
![Eli härmar Max](Forgotten/686.png)
![Den nya chefen](Forgotten/1158.png)
