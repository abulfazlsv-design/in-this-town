# Kontroll av Eli V4

Från projektroten, utan ny bildrendering eller video, kör följande kommandon.

```bash
python3 -m unittest -v
python3 dialogue/verify_eli.py
```

Verifieringen jämför en ny filtrering av den sparade råbilden mot originalets RGB-pixlar. Den redovisar också om PNG-filerna är identiska på filnivå. Originalet och arbetsriggen har var sin låst SHA-256.

Den sparade [riggkontrollen](../benchmarks/eli-v4/rig-check.json) gäller båda figurerna och miljön. Vid ny riggning jämförs bland annat meshkoordinater, vertexindex, material, shaderanslutningar, kamera och ljus mot originalet före och efter att Blender-filen öppnats igen. Maximalt absolut fel i objektens transformmatriser blev 0,000000477. Endast 22 osynliga kontroller har tillkommit. Inga externa Blender-bibliotek laddas. Poppins Bold är inbäddat.

Framöver behöver rörelser, kontakt med marken, blinkningar, munrörelser och bildkomposition granskas i en separat beställd sekvens. Se [[VAL]].

## Verifierade resultat

Vid importen passerade alla dåvarande 34 Python-tester lokalt. Ett äldre test blandade till en början ihop den separata diagnostikens enda sampling med Eli-originalets 36. Testet skiljer nu på de två fallen. [GitHub Actions](../benchmarks/eli-v4/actions.json) godkände bygget och den statiska kontrollen i Docker. Video och publicering hoppades över vid importen.

Vid den senare publiceringen av [[Docker|V4-imagen för RTX 4090]] passerade alla 35 lokala tester och [bildens statiska kontroller](../benchmarks/eli-v4/ghcr-actions.json). Videotestet var avstängt. [[Eli-prestanda]] redovisar 20 tidigare renderade bilder. Användaren rapporterade därefter 29,89 s för 150 statiska rutor på RTX 4090. Se [[Halsningen]] för den nya scenens rörelsekontroller.

![Referens till vänster och verifierad CPU-bild till höger](../benchmarks/eli-v4/comparison.png)
