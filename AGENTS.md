# In This Town

Svara på svenska. Läs RESUME.md, knowledge/VAL.md och knowledge/Eli-v4.md innan du ändrar grafik. Projektet ska fungera i molnet utan installationer på användarens dator.

## Enda godkända visuella standard

- Använd endast Eli V4. Originalen är `assets/Eli-Soft-v4.blend` och `assets/Eli-Soft-v4.png`. Arbeta på kopior. `assets/Eli-V4-Rig.blend` är den kontrollerade arbetsriggen för Eli och bakgrundsfiguren Crowd.
- Bevara rundade armar, axlar, händer, byxor, skor, proportioner, hår, ansikten, stjärntröjor, material, shaders, sol, värld, byggnader, moln, skylt, profilikon, kamera och färghantering. Ändra inte originalen. Poppins-licensen ska följa filerna.
- Ladda inga modeller, miljöer, riggar eller grafiska förinställningar ur arkivet, tidigare testfilmer, äldre Docker-imager eller gamla arbetskopior. Importera inte kod från `archive/`. Tidigare godkännanden har ersatts. Låt äldre filer och licenser ligga kvar i arkivet.
- Referensen använder Blender 4.3.2, Cycles, 512 × 910, 36 samplingar, tre studsar och färghanteringen Standard. Efterbehandla med FFmpeg 7.1.5 och `nlmeans=s=6:p=5:r=11`. Lägg inte till färgmättnad eller andra filter vid referenskontroll.
- Originalbilden och formen är godkända. Rörelse, läppsynk och färdig video kräver egna beslut. Den tysta femsekundersscenen i shots/hello är beställd och förberedd. Använd knowledge/Halsningen.md för GPU-provet efter godkännande. Inga ytterligare CPU-renderingsexperiment eller röstjobb är beställda. Utgå från användarens senaste uttryckliga beställning.

## The Last 100 Words

Aktuell version är [120 sekunder](knowledge/The-Last-100-Words-120.md) i shots/last100/episode. Skydda även HTML-förhandsvisningen under local/. Håll arbetsmixen separat från slutmixen. Använd aldrig en ersättningsröst. Bevara den separata 450-rutorsversionen.

Läs knowledge/The-Last-100-Words.md för den beställda scenkopian. Den får egen garderob, miljöutbyggnad, biroller och kamera. Bevara Eli V4-originalen. Skydda inspelningar, mix, privata Blender-filer och paket under local/. Endast kontrollerad Silent.blend får sparas i Git för avsnittet. Använd den levererade berättarrösten och Favela-renare. Generera inga nya röster. För helversionens enda godkända slutrendering, se beslutet i knowledge/VAL.md och kontrollera jobbstatus i RESUME.md före start.

## Produktion och säkerhet

Använd Blender för verklig 3D och FFmpeg för komposition och export. Behåll Rhubarb, manuella memer, GPU-val, parallell kodning och krypterad lagring. Använd endast godkända lokala ljudfiler för produktion. Låt tysta figurers munnar vara stilla. Ersätt aldrig Blender med enkel 2D.

Starta ingen Pod, köp inga tjänster och använd inga betalda API- eller röstkrediter utan uttryckligt tillstånd. Skydda hemligheter och spara privata filer under local/. Håll videostegen i GitHub Actions avstängda tills en video har beställts. Säkerställ kostnadsfri tillgång före körning.

Kör `python3 -m unittest -v` och `python3 dialogue/verify_eli.py` efter ändringar. De behöver varken ny bildrendering eller video. Dokumentera resultat och kvarstående begränsningar i knowledge/ och RESUME.md. Spara verifierade ändringar på GitHub.
