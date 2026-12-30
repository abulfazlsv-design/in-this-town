# Säker lagring på Runpods FUSE-volym

[[Runpod]] · [[Docker]] · [[Kodning]]

**Utgå från den befintliga volymen.** Ingen ny lagring behöver beställas för att prova lösningen. Starta ingen Pod utan godkännande av kostnaden. Att redigera en aktiv Pods miljövariabler kan starta om den och rensa filer i `/tmp`. Säkra arbetskopior först.

## Vad är bekräftat på RTX 4090?

Webbterminalen fungerar, port 8080 svarar och Tini-varningen är löst. Behåll de inställningarna. Den gamla imagen `87fd8db` försökte överföra ägarskap på rad 70. Den verkliga volymen är monterad via FUSE från `mfs#eur-is-2.runpod.net:9421` med `rw,nosuid,nodev,relatime,user_id=0,group_id=0,allow_other`.

- `rw` tillåter skrivning enligt filsystemets regler. Det ger ingen garanti att ägarbyte fungerar. `user_id=0,group_id=0` beskriver monteringen. `allow_other` gör att FUSE kan släppa fram andra lokala användare. Dessa värden visar inte att volymen är publik på internet.
- `os.fchown` gav `EPERM`. Efter `chmod 0730` rapporterade `stat` fortfarande `0:0 777`. Ingen av de två metoderna gav en verifierbart privat resultatmapp. Exakt vilken serverregel som ligger bakom går inte att avgöra av monteringsflaggorna.
- **Använd inte den gamla mellanlagringslösningen, chmod 777 eller rekursivt ägarbyte.** Att köra Blender som root löser inte det saknade skyddet. Vi använder en separat krypterad mapp och låter gamla resultat ligga kvar orörda.

## 1. Förbered den privata mallen

Användaren har verifierat rendering, krypterad lagring och hämtning på RTX 4090 före övergången till Eli V4. Behåll dessa inställningar. Vänta med en ny Pod tills en Eli-version finns publicerad och kostnaden är godkänd. Se [[Docker]].

| Fält | Värde |
|---|---|
| Container Start Command | Lämna tomt. Ta bort tidigare anpassade startkommandon |
| Volume mount path | `/workspace` med befintlig beständig volym |
| HTTP Ports | `8080` via Runpods HTTPS-proxy. Ingen direkt TCP-port för 8080 |
| `TINI_SUBREAPER` | `1` |
| `TOWN_DOWNLOAD_TOKEN` | Behåll den fungerande hämtningskoden på 32–128 tecken, A–Z, a–z, 0–9, understreck eller bindestreck |
| `TOWN_STORAGE` | `encrypted` |
| `TOWN_STORAGE_KEY` | Välj den nya hemligheten med nyckelikonen, exempelvis `{{ RUNPOD_SECRET_town_storage }}` |

Skapa **en ny slumpmässig nyckel med exakt 64 hextecken** i en betrodd lösenordshanterare. Välj tecknen 0–9 och a–f. Det motsvarar 32 slumpbyte. Spara en återställningskopia i lösenordshanteraren och skapa därefter en Runpod Secret som heter `town_storage`. Dela aldrig nyckeln i chatt, Git, URL, logg eller skärmbild. Använd aldrig hämtningskoden som lagringsnyckel.

**Behåll samma lagringsnyckel vid omstart och byte av Pod.** Runpods hemligheter kan inte visas igen i gränssnittet. Om nyckeln försvinner kan filmerna inte återställas från den krypterade volymen. Hämtningskoden kan bytas separat.

## 2. Kontrollera utan att rendera

Använd webbterminalen under nästa godkända session. Provet startar ingen Blender-process och gör inget anrop för att stoppa Podden. En aktiv Pod kan ändå kosta pengar.

```bash
town storage-check
```

Förväntad utskrift är `Lagringsprov OK (encrypted), UID 10001. Ingen rendering.` Kontrollera dessutom **Connect → HTTP 8080**. Adressen är `https://<pod-id>-8080.proxy.runpod.net/`. Under en senare redan godkänd omstart, kör samma kontroll med samma volym och hemlighet.

Provet skapar `/workspace/town-vault-v1`, en låsfil och en krypterad nyckelkontroll. Det testar fillås, skrivning, synkning, återläsning, autentisering och borttagning av en egen temporär testfil. Kontrollen går även automatiskt före varje jobb. En lyckad lokal återläsning kan inte ensam bevisa hållbarhet efter en serverkrasch eller att lås fungerar mellan flera värdar. Använd en dedikerad Pod och en skrivande instans per volym.

**Vid fel, vänta med rendering.** Anteckna den sista felraden och operationen utan att skriva ut miljövariabler. Vid fel nyckel, återställ rätt hemlighet och bevara hela katalogen inklusive `.keycheck`. Vid problem med skrivning, `flock` eller `fsync`, kontrollera volymtypen med Runpods support. Avaktivera inte kontrollen. Om lagring eller stopp misslyckas kan Podden vara igång. Kontrollera då status manuellt och säkra eventuella lokala arbetskopior innan stopp.

## 3. Skydd och begränsningar

- Vanliga `town job` och `town submit` kör som UID 10001. Renderingen arbetar i en privat katalog i `/tmp`. Utanför den katalogen skrivs resultat till volymen först efter kryptering med AES-256-GCM via Python-biblioteket cryptography. Lagringsnyckeln tas bort ur den miljö som skickas till Blender och FFmpeg.
- Jobbnamnets SHA-256 används som katalognamn. Använd neutrala unika jobbnamn. Namn kan gissas, filstorlekar och tidpunkter är synliga. En befintlig jobbkatalog får inte skrivas över. Ett avbrutet jobb kan lämna en ofullständig katalog. Välj då ett nytt namn.
- Filernas identitet och jobbnamnet ingår i autentiseringen. Det krypterade manifestet skrivs sist. Filinnehåll kontrolleras mot SHA-256 efter lagring och vid hämtning. Vid `--stop` läses resultatet tillbaka igen efter eventuell väntetid innan stopp begärs. Endast den godkända hämtningskoden och jobbnamnet behövs i webbläsaren. Lagringsnyckeln lämnar aldrig servern via formuläret.
- En MP4 får vara högst 512 MiB och results.json högst 16 MiB. Hela filen kontrolleras i minnet innan några filbyte skickas. Ladda ned en fil i taget. Vid samtidig hämtning kan servern svara 503. Vänta då tills den första är klar.
- Skyddet omfattar filmer, resultat och manifest som sparas via `town`. Äldre klartextfiler och egna indata krypteras inte automatiskt. Lägg privata manus och ljud på en betrodd separat plats. Direkta Python-kommandon omfattas inte av den här lagringsfunktionen.
- Kryptering skyddar innehållet mot den som bara kan komma åt volymen. Den hindrar inte radering, återställning av gamla kopior eller åtkomst för en administratör med kontroll över Podden. Håll Podden privat. Spara även en separat säkerhetskopia av godkända filmer.

## 4. Alternativ

| Typ | Bedömning |
|---|---|
| Befintlig beständig volym via FUSE | Förstahandsval med kryptering om provet går igenom. FUSE identifierar inte ensamt vilken lagringsprodukt som är vald |
| Volume Disk | Lokal, kvar efter stopp men försvinner om Podden raderas. Runpod erbjuder kryptering vid skapande. Kontrollera verkliga rättigheter även här |
| Network Volume | Överlever radering av Podden och kan monteras av flera Poddar. Kan ersätta Volume Disk på /workspace. Använd en betrodd skrivande Pod. Köp ingen ny volym utan godkännande |
| Container Disk och /tmp | Bra för lokala arbetsfiler. Rensas vid stopp eller återskapande |
| Global Volume | Saknar enligt Runpod fillås och atomiskt namnbyte. Olämplig för projektets lagringskrav |
| S3-kompatibelt gränssnitt | Kan komma åt Network Volume utan aktiv Pod i vissa datacenter. EUR-IS-2 finns inte i den granskade listan. Ingen åtkomst har testats. Kopierade krypterade filer kräver fortfarande nyckeln |

Volymer kan kosta även efter stopp. Runpods lagringssidor anger olika prisuppgifter för nätverksvolymer. Kontrollera erbjudandet för aktuellt datacenter före ett eventuellt köp.

[Runpods lagringstyper](https://docs.runpod.io/pods/storage/types) · [Network Volume](https://docs.runpod.io/storage/network-volumes) · [Global Volume](https://docs.runpod.io/storage/globalvolume/overview) · [S3](https://docs.runpod.io/storage/s3-api) · [Hemligheter](https://docs.runpod.io/pods/templates/secrets) · [FUSE](https://docs.kernel.org/filesystems/fuse/fuse.html) · [AESGCM](https://cryptography.io/en/latest/hazmat/primitives/aead/#cryptography.hazmat.primitives.ciphers.aead.AESGCM)

## Historiska testprotokoll före Eli V4

30 tester passerade lokalt. En tidigare CPU-renderad MP4 på 4 946 683 byte sparades fem gånger med simulerat nekat ägarbyte och en mapp med läge 0777. Medianen för lagringsprov, kryptering, skrivning och återläsning var 0,103055 sekunder lokalt. Hämtad fil var identisk byte för byte. Fel hämtningskod gav HTTP 403. Efter ändring av en byte i den krypterade filen fick vi HTTP 404. [Mätvärden](../benchmarks/rtx4090/vault-local.json). Detta säger inget om överföringstiden på Runpods FUSE. Användaren har senare bekräftat lagring och hämtning på Runpod.

[GitHub Actions](https://github.com/abulfazlsv-design/in-this-town/actions/runs/52613791132) byggde imagen på 57 sekunder och godkände den efter 173 sekunders validering. Kontrollerna körde utan nätverk i containrarna. Båda lagringslägena klarade en åtta bildrutor lång CPU-rendering, omstart och hämtning av MP4, mätvärden och manifest med verifierade kontrollsummor. Testet av det krypterade läget använde en separat Docker-volym med rotägd resultatkatalog i läge 0777 och utan rätt att byta ägare. Ingen Runpod-tjänst eller röstkredit användes.

Vid ett separat lokalt prov med simulerad FUSE-information från monteringen avvisades okrypterat läge, saknad hemlighet och fel nyckel. Två kontroller i följd med samma nyckel lyckades. Testet bekräftar programmets beteende i de fallen. Ett lyckat lagringsprov bevisar inte att lås fungerar mellan flera värdar.

Publiceringen av `590915f` tog 79 sekunder efter godkända kontroller. Den publicerade imagen verifierades via GHCR. [Stegtider](../benchmarks/rtx4090/vault-actions.json) · [SHA-256 för imagen](../benchmarks/rtx4090/vault-ghcr.txt)
