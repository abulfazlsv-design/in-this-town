# Rendering

[[Produktion]] · [[Kvalitetskontroll]]

Välj profil med `--preset`. Tidslinjen samplas direkt vid vald bildfrekvens. Exempel för stående 60 bilder per sekund med granskning före rendering finns i [[Produktion]]. Byt då preview mot portrait60 i alla steg.

| Profil | Bredd × höjd | Bilder/s | Cycles-samplingar | Mätt tid per provbild |
|---|---:|---:|---:|---:|
| draft | 270 × 480 | 24 | 3 | 0,50 s |
| preview | 540 × 960 | 30 | 5 | 1,75 s |
| portrait30 | 1080 × 1920 | 30 | 12 | 15,35 s |
| portrait60 | 1080 × 1920 | 60 | 12 | 15,54 s |
| landscape60 | 1920 × 1080 | 60 | 12 | 14,11 s |

## Så mättes tiderna

Blender 4.3.2, Cycles på CPU, AMD EPYC 9V45 med en kvot motsvarande fyra kärnor. En provbild per profil vid två sekunder i dialogen inklusive PNG-skrivning, utan Blender-start och videokodning. Stående profiler använde samma pose från ruta 61 i förhandsversionen. Liggande använde ruta 121 i 60-fps-scenen med bredare inramning. Råvärden finns i benchmark.json.

Alla 158 bildrutor i preview tog tillsammans 247,46 sekunder enligt Blender, median 1,52 sekunder per ruta. 60 bilder per sekund kräver dubbelt så många rutor som 30. Fem sekunder stående 60 fps skulle ta cirka 78 minuter om varje ruta tog samma tid som provbilden. Detta är en uppskattning. Endast förhandsversionen renderades som hel dialogfilm.

## Upprepa mätningen

Ange en ny resultatmapp. Mätningen väljer profiler med samma orientering som den förberedda scenen.

```bash
blender -b local/min-scen/Dialogue.blend --python-exit-code 1 -P dialogue/benchmark.py -- local/tider
python3 dialogue/produce.py dialogue/example.json local/bred --preset landscape60 --stage prepare
blender -b local/bred/Dialogue.blend --python-exit-code 1 -P dialogue/benchmark.py -- local/tider-bred
```

## Prestandatest

För nya mätningar och återstående 30-fps-arbete, läs [[Prestanda]].
