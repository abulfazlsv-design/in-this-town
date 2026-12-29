# När port 8080 är stängd på Runpod

[[Runpod]] · [[Kodning]] · [Startkoden i den publicerade versionen](https://github.com/abulfazlsv-design/in-this-town/blob/87fd8db921608a2d8c2f008bb62bd7e0af95d2a2/docker/pod.py#L54-L90)

Webbterminalen fungerar på RTX 4090. Behåll imagen från `87fd8db`. Ändra bara den privata mallen inför en redan godkänd session. **Starta ingen Pod för felsökningen utan kostnadsgodkännande.** Att redigera en aktiv Pods miljövariabler startar om den och rensar bland annat `/tmp`. Säkra tillfälliga filer först. En sparad mall uppdaterar inte en redan körande process.

## 1. Ställ in mallen

| Fält | Värde |
|---|---|
| Runpod Secret med namnet `town_download` | 48 nya slumpmässiga bokstäver och siffror från en lösenordshanterare |
| Miljövariabel `TOWN_DOWNLOAD_TOKEN` | Välj hemligheten med nyckelikonen eller ange `{{ RUNPOD_SECRET_town_download }}` |
| Miljövariabel `TINI_SUBREAPER` | `1` |
| HTTP Ports | `8080` via HTTPS-proxyn. Ingen direkt TCP-port för 8080 |
| Volume mount path | `/workspace` på en befintlig skrivbar Volume Disk eller Network Volume |
| Container Start Command | Lämna tomt till att börja med |

Koden måste matcha `[A-Za-z0-9_-]{32,128}` i sin helhet. Med 26 tecken tömmer [serve](https://github.com/abulfazlsv-design/in-this-town/blob/87fd8db921608a2d8c2f008bb62bd7e0af95d2a2/docker/pod.py#L295-L311) sin lokala kopia och väntar utan att öppna porten. Därför följer två loggrader på varandra även när hemligheten kom fram. Dela aldrig koden i chatten, loggar eller URL.

Tini har PID 57 i loggen och kör alltså inte som den första processen (PID 1). Tini behöver då registrera sig för att ta hand om avslutade barnprocesser som förlorat sin förälder. Miljövariabeln ovan aktiverar det. Varningen blockerar inte servern.

## 2. Kontrollera port och lagring utan rendering

I nästa godkända session, leta efter `Hämtning på port 8080` i loggen. Öppna **Connect → HTTP 8080**. Adressen är `https://<pod-id>-8080.proxy.runpod.net/`. Följande kontroll i webbterminalen skriver aldrig ut hemligheten.

```bash
curl -sS --max-time 4 -o /dev/null -w 'HTTP %{http_code}\n' -H 'X-Forwarded-Proto: https' http://127.0.0.1:8080/
id -u
stat -c '%u:%g %a %n' /workspace /workspace/town-results
town job --help
```

- **HTTP 200** visar att den lokala startsidan fungerar. Testet efterliknar proxyn. Kontrollera även den riktiga HTTPS-länken. Utan HTTPS-huvudet ger lokal åtkomst normalt 403 när Pod-id finns. En anslutning som nekas redan lokalt tyder på att tjänsten inte lyssnar.
- Kör `town job --help` från webbterminalen som root (id 0). Programmet försöker då förbereda resultatmappen före hjälptexten. Det kan skapa eller rätta mappen men startar ingen rendering. Vid fel visas exakt kodrad. För `serve` fångar programmet i stället undantaget och skriver bara en kort varning.
- **Rad 70, os.fchown** betyder nekat ägarbyte. **Rad 72, os.fchmod** betyder nekad ändring av rättigheter. **os.mkdir** betyder problem att skapa undermappen. Det ursprungliga felet utan filnamn tyder på en operation via filbeskrivare, men räcker inte för att avgöra vilken. Kontrollera monteringen innan du ändrar något.
- Målet är **10001:10001 700 /workspace/town-results** och att användaren kan passera `/workspace`. Servern kan visa formuläret även om skrivning misslyckas. Rätt mapp måste också klara provet i steg 4.

## 3. Lös ett nekat ägarbyte utan att bygga om

**Om mappen saknas** och användare 10001 får skapa mappar på volymen kan du köra `town /usr/bin/mkdir -m 700 /workspace/town-results` en gång. Då får mappen rätt ägare direkt. För en ny sådan volym kan samma sak göras automatiskt med följande valfria **Container Start Command** i mallens JSON-format. Behåll miljövariablerna ovan. Kommandot hoppar över befintliga mappar. Använd inte detta som lösning för en redan skapad rotägd mapp.

```json
{"entrypoint":["/usr/bin/tini","--","/bin/bash","-c"],"cmd":["if [ -d /workspace ] && [ ! -e /workspace/town-results ] && [ ! -L /workspace/town-results ]; then /usr/local/bin/town /usr/bin/mkdir -m 700 /workspace/town-results; fi; exec /usr/local/bin/town serve"]}
```

**Om mappen är tom och ägs av root**, eller bara root får skapa mappar direkt under `/workspace`, kan du använda följande engångskommando i Bash i webbterminalen efter bekräftat fel på `os.fchown`. Använd bara på en egen, betrodd volym utan andra skrivande processer. Det skapar en privat mellanlagringsmapp och ger enbart kommandot `mkdir` tillfällig gruppåtkomst för att skapa en mapp med rätt ägare. En gammal tom mapp sparas under `.town-init.*/previous`. Skriptet avbryter vid länkar, innehåll eller oväntade behörigheter. Det ändrar inte rättigheter på hela volymen.

```bash
(
  set -eu
  umask 077
  cd /workspace
  test "$(id -u)" = 0
  python3 -I -c 'import runpy,sys; t=runpy.run_path("/usr/local/bin/town"); sys.exit(0 if t["persistent"](t["MOUNT"]) else "Avbrutet. Kontrollera monteringen.")'
  d=/workspace/town-results
  test ! -L "$d"
  if test -e "$d"; then
    test -d "$d"
    test "$(stat -c %u "$d")" = 0
    python3 -I -c 'import os,sys; sys.exit("Avbrutet. Mappen innehåller filer.") if os.listdir("town-results") else None'
  fi
  stage=$(mktemp -d /workspace/.town-init.XXXXXXXX)
  test "$(stat -c %u:%g "$stage")" = 0:0
  chmod 0730 "$stage"
  test "$(stat -c %a "$stage")" = 730
  env -i /usr/bin/setpriv --reuid=10001 --regid=10001 --groups=0 /usr/bin/mkdir -m 700 "$stage/new"
  test "$(stat -c %u:%g:%a "$stage/new")" = 10001:10001:700
  chmod 0700 "$stage"
  if test -e "$d"; then mv -T "$d" "$stage/previous"; fi
  mv -nT "$stage/new" "$d"
  stat -c '%u:%g %a %n' "$d"
)
```

Om det avbryts, om mappen innehåller data, eller om volymen nekar även detta, be volymadministratören eller Runpods support att bevara befintliga filer och ge UID/GID 10001 en privat resultatmapp med läge 0700 samt rätt att passera `/workspace`. Be dem bekräfta stöd för fillåsning, katalogsynkning och atomiskt namnbyte. Global Volume saknar stöd för bland annat fillåsning och atomiskt namnbyte. Använd inte `chmod 777`, rekursivt ägarbyte eller temporär lagring som ersättning.

## 4. Testa lagringen före GPU-arbete

Kör i webbterminalen. Testet använder en egen tillfällig mapp som städas bort. Vänta med rendering tills både lagring och hämtning fungerar.

```bash
town job --help >/dev/null && town python3 -I - <<'PY'
import os, fcntl, pathlib, runpy, tempfile
t = runpy.run_path('/usr/local/bin/town')
d = t['STORE']
if os.getuid() != 10001 or not t['persistent'](d.parent) or d.is_symlink():
    raise SystemExit('Kontrollera användare och montering.')
with tempfile.TemporaryDirectory(dir=d) as tmp:
    p = pathlib.Path(tmp) / 'test'
    with p.open('xb') as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        f.write(b'OK')
        f.flush()
        os.fsync(f.fileno())
    q = p.rename(p.with_name('saved'))
    t['sync_dir'](d)
    if q.read_bytes() != b'OK':
        raise SystemExit('Läsfel')
print('OK. Renderaren kan skriva, låsa, synka, byta namn och läsa.')
PY
```

## Verifiering

Den publicerade startkoden provades lokalt med Docker utan nätverk, på en separat testvolym. När vi tog bort rätten att ändra ägare kunde vi återskapa samma `Errno 1` från rad 70. Med 26 tecken var porten stängd. Med 32 tecken fick vi HTTP 200 med simulerat HTTPS-huvud trots kvarstående lagringsfel. Lagringsprovet gick igenom efter engångsåtgärden. Det valfria mallkommandot klarade två starter på samma volym när UID 10001 hade skrivrätt i volymroten. Tini-varningen försvann med `TINI_SUBREAPER=1`. Runpods faktiska filsystem och HTTPS-proxy behöver fortfarande bekräftas på plats.

[Runpods mallar](https://docs.runpod.io/pods/templates/manage-templates) · [Hemligheter](https://docs.runpod.io/pods/templates/secrets) · [Omstart](https://docs.runpod.io/pods/templates/environment-variables) · [Lagringstyper](https://docs.runpod.io/pods/storage/types) · [Global Volume](https://docs.runpod.io/storage/globalvolume/overview) · [Tini](https://github.com/krallin/tini#subreaping)
