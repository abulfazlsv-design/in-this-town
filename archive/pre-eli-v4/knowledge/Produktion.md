# Från manus till MP4

[[Start]] · [[Manus och ljud]] · [[Rendering]]

Förutsättningar är Linux x86-64, Python 3.10+, Blender 4.3.2, FFmpeg 7.1.5 med ffprobe och Flite, curl, unzip samt sha256sum. Första installationen hämtar [Rhubarb Lip Sync 1.14.0](https://github.com/DanielSWolf/rhubarb-lip-sync/releases/tag/v1.14.0) och jämför arkivet med den låsta SHA-256-summan i installationsskriptet. Ingen API-nyckel behövs.

```bash
./install_rhubarb.sh
python3 dialogue/produce.py dialogue/example.json local/min-scen --preset draft
```

Filmen hamnar i `local/min-scen/Dialogue.mp4`. Där finns även en redigerbar Blender-fil med packat ljud, en WAV, bildrutor och tidsdata. Välj ett nytt mappnamn för varje version. Mappen local är undantagen från Git.

## Granska innan en större rendering

Förbered först manuset och öppna Dialogue.blend i Blender. Spela upp i kameravyn med ljud. Kontrollera blickar, gester, klipp och munrörelser. Den förberedda filen har tidslinjemarkörer. Ändringar som du sparar där används vid renderingen.

```bash
python3 dialogue/produce.py dialogue/example.json local/nasta --preset preview --stage prepare
python3 dialogue/produce.py dialogue/example.json local/nasta --preset preview --stage render
python3 dialogue/produce.py dialogue/example.json local/nasta --preset preview --stage encode
```

Använd samma profil i alla tre steg. Ändra text och ljud före prepare. Encode kan upprepas utan ny 3D-rendering om du först flyttar befintlig MP4. För en annan dator kan Rhubarb installeras om från skriptet. De lokala röstfilerna följer inte med Git.
