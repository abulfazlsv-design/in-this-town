# Kvalitetskontroll

[[Start]] · [[Produktion]] · [[Rendering]]

## Varje gång

1. Kör `python3 -m unittest -v` i projektroten. Åtta tester täcker manus, tidsgränser, talarbyte, ljudlängd, exportinställningar och vila.
2. Förbered en scen. Under prepare läser Blender tillbaka filen och jämför munformernas vikter på varje bildruta med Rhubarbs analys. Kör om kontrollen med `blender -b local/min-scen/Dialogue.blend --python-exit-code 1 -P dialogue/check_sync.py`.
3. Kontrollera slutfilen med `python3 vendor/reels/short_qa.py local/min-scen/Dialogue.mp4 local/min-scen/qa local/min-scen/cuts.json`. Kräver NumPy och Pillow. Läs report.md och granska bilder kring klippen.
4. Spela upp med ljud. Kontrollera läppslut vid M, B och P, den lyssnande figurens mun och luft mellan replikerna. Kontrollera att inte händer eller överlägg täcker ansikten.

## Första dialogprovet

Kim undrar om Rio pluggat till provet. Rio säger att han pluggat hela natten, men avslöjar till sist att det var i drömmen. Ljudet kommer från två lokala Flite-röster. Filmen är 5,27 sekunder med fyra klipp. Alla 158 rutor matchade formnycklarna, med 57 rutor i gemensam vila. Ljudet i MP4-filen jämfördes mot WAV vid 48 kHz. Korrelationen var högst vid noll sampels förskjutning. Inga svarta eller frusna sekvenser upptäcktes.

Rhubarb räknar ut sannolika munformer. Synkkontrollen visar att analysen används vid rätt tidpunkt, men den kan inte avgöra om varje språkljud klassades rätt. Det korta ordet “Really?” fick en enda aktiv form. Käköppningen varierar dessutom med ljudnivån.
