# In This Town på Runpod

[[Start]] · [[Kodning]] · [[Docker]] · [[Kvalitetskontroll]]

Använd inga betalda GPU-timmar eller röstkrediter utan godkännande. Den här guiden förutsätter en redan tillgänglig och godkänd miljö. Ingen del av verktyget skapar en Pod. En startad Pod kan debitera även när den står still. Lagring kan kosta även efter stopp.

## Kontrollera uppstarten först

Se [Runpod-start](Runpod-start.md) för de tre meddelandena från det senaste RTX 4090-provet. Webbterminalen fungerar. Kontrollera hämtningskod och lagring utan rendering innan du kör ett jobb.

## Innan nästa godkända prov

1. Använd bilden i [[Kodning]]. Behåll bildens startkommando. Ingen animering ska starta vid uppstart. Processen tini håller tjänsten under uppsikt, och Bash finns för interaktiva sessioner. Det tidigare kommandot körde ett test och avslutades.
2. Montera en **beständig volym på /workspace**. Enbart en mapp med det namnet räcker inte. Startprogrammet behöver kunna skapa den privata undermappen `/workspace/town-results`. Det ändrar inte ägare på hela volymen. Renderaren kör som användare 10001. Om volymen har egna behörighetsregler måste ägaren ge 10001 rätt att passera rotmappen och skriva i just undermappen. Inget jobb ska starta om lagringsprovet misslyckas.
3. För webbhämtning, använd en separat hemlighet `TOWN_DOWNLOAD_TOKEN`. Skapa exempelvis 48 slumpmässiga bokstäver och siffror i en lösenordshanterare. Koden måste ha 32–128 tecken. Tillåtna tecken är A–Z, a–z, 0–9, understreck och bindestreck. Dela den aldrig i chatt, Git, URL eller en skärmbild. Alla med koden och ett jobbnamn kan hämta det jobbets filer. Rotera koden mellan användare. Utan en giltig kod lyssnar ingen webbserver.
4. Tillåt bara **8080/http via Runpods HTTPS-proxy**. Öppna ingen publik TCP-port eller egen terminaltjänst. Servern förutsätter `X-Forwarded-Proto: https` på Runpod. Anslut via Connect och välj HTTP-tjänsten. Prova åtkomst innan någon rendering. Den adresseras som `https://<pod-id>-8080.proxy.runpod.net/`.
5. Kontrollera ledigt utrymme även i /tmp. Där mellanlagras PNG lokalt för att undvika tusentals nätverksoperationer. 3 600 bilder på 1,2 MB kräver ungefär 4,3 GB före marginal. Resultat sparas som MP4, mätvärden och kontrollsummor, utan råbilder eller privata manus.

## Köra, hämta och stoppa

Nedan visas ett kort prov för en redan godkänd GPU-session. Kommandot kör samma 150 bilder som i tidigare test, ingen helfilm. Kör det först när tid och eventuell kostnad är godkända.

```bash
town submit optix-test --renderer optix --workers 4 --encoder x264 --stop --grace 120
```

`town submit` startar en fristående process så att en stängd flik inte avbryter jobbet. Följ den utskrivna sökvägen med `tail -f`. `town job` kör i förgrunden. Använd ett nytt jobbnamn varje gång. Tillåtna tecken är bokstäverna a–z och A–Z, siffror, bindestreck och understreck, med bokstav eller siffra först. Jobben får inte skriva över varandra.

- Efter MP4-kontrollen kopieras resultatet till en tillfällig mapp på volymen. Verktyget synkar filer och kataloger, ger mappen sitt slutliga namn och läser tillbaka resultatet för att kontrollera SHA-256. Det skriver sedan ut `Verifierat /workspace/town-results/optix-test`.
- Öppna hämtningen i webbläsaren, ange `optix-test` och hämtningskoden och välj `Dialogue.mp4`, `results.json` eller `manifest.json`. Koden skickas med POST. Servern listar inga kataloger. Ingen fil skickas till tredje part.
- **Automatiskt stopp är valbart.** Använd `--stop` per jobb eller `TOWN_AUTO_STOP=1` för samtliga town-jobb. Utan något av dessa sker inget API-anrop. `--grace 120` ger två minuter för hämtning efter verifiering. Detta är fortsatt aktiv Pod-tid. Välj 0 för omedelbart stopp, vilket även stänger webbtjänsten. Verktyget väntar inte på att en påbörjad nedladdning ska slutföras. En fil kan återhämtas från volymen senare när den åter är tillgänglig.
- Automatiskt stopp kräver Runpods egna variabler `RUNPOD_POD_ID` och `RUNPOD_API_KEY` med rätt att stoppa just denna Pod. Dessa tas aldrig med i resultatet. Kör på en dedikerad Pod, eftersom stopp även avbryter andra processer på maskinen. Vid stopp skickas bara [Runpods stop-åtgärd](https://docs.runpod.io/pods/manage-pods) till den aktuella Podden. Ingen raderingsåtgärd används.
- **Kontrollera status i Runpod.** Om jobbet kraschar, skrivningen misslyckas, kontrollsumman ändras eller API:t nekar anropet kan Podden vara igång. Kontrollera loggen. Rädda då eventuell arbetskopia innan du stoppar manuellt. Använd Runpods oberoende [stopptid](https://docs.runpod.io/pods/pod-lifecycle) som skydd vid processfel och planera den med marginal för lagring. [Volymdisk](https://docs.runpod.io/pods/storage/types) överlever ett stopp men försvinner om Podden raderas. Lagringskostnad kan finnas kvar.

![Formulär utan hemlighet](../benchmarks/rtx4090/download.png)

## För produktion efter godkänd kvalitet

`town job` och `town submit` kan ta `--script /workspace/manus/script.json`. Utan manus körs provscenen. Filer som behövs måste vara läsbara för renderaren. Använd de godkända värdena för `--renderer`, `--workers` och `--encoder`. Båda kodvägarna använder samma Blender- och FFmpeg-funktioner. Den befintliga vägen `python3 dialogue/produce.py ... --benchmark ...` läser även kodarval och antal filterprocesser från ett godkänt v2-resultat. Den kräver fortfarande under 22,5 s per 150 bilder och manuell bildgranskning. Den direkta Python-vägen hanterar inte Pod-stopp eller webbserverns resultatmapp.
