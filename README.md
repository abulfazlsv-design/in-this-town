# In This Town · Eli V4

Eli V4 är projektets enda godkända visuella standard. Den levererade bilden har återgivits exakt med Blender och FFmpeg. Båda figurerna är riggade i en separat kopia. [Hälsningen](knowledge/Halsningen.md) är en tyst femsekundersscen för OptiX med [färdiga Blender-nyckelbilder](shots/hello/Hello.blend). Visuell granskning återstår.

[Start](knowledge/Start.md) · [Senaste beslut](knowledge/VAL.md) · [Återuppta arbetet](RESUME.md) · [RTX 4090 och Docker](knowledge/Docker.md) · [Bildtider](knowledge/Eli-prestanda.md)

![Eli V4](assets/Eli-Soft-v4.png)

## Filer

- [Oförändrat Blender-original](assets/Eli-Soft-v4.blend) och [Poppins-licens](assets/Eli-Poppins-OFL.txt)
- [Statisk rigg med 22 kontroller](assets/Eli-V4-Rig.blend)
- [Bildjämförelse](benchmarks/eli-v4/comparison.json) och [riggprotokoll](benchmarks/eli-v4/rig-check.json)

## Kontrollera utan video

Använd den befintliga molnmiljön med Blender 4.3.2, FFmpeg 7.1.5 och Python med Pillow, NumPy och cryptography. Kör från projektroten.

```bash
python3 -m unittest -v
python3 dialogue/verify_eli.py
```

Skapa vid behov en ny statisk arbetskopia med `python3 town.py rig local/ny-rigg`. Mappen får inte redan innehålla en rigg. För tekniska detaljer, se [Modeller](knowledge/Modeller.md). För historik, se [backupgrenen](https://github.com/abulfazlsv-design/in-this-town/tree/backup/pre-eli-v4). Arkivet ingår inte i Docker-imagen.
