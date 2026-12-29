# Projektregler för In This Town

Reglerna gäller alla framtida videor i hela projektet.

- Använd Blender för att animera och rendera riktiga 3D-scener.
- Ersätt aldrig Blender med enkel 2D-animation. Om renderingen misslyckas, felsök i Blender och rapportera kvarstående hinder.
- Använd FFmpeg för videoredigering och komposition av bildlager, klipp och ljud.
- Återanvänd karaktärsmodeller, miljöer och animationer mellan produktioner. Spara nya resurser separat så att de kan återanvändas.
- Låt användaren välja memes manuellt per video. Stöd en lista med valda filer och tidpunkter och respektera användarens urval.
- Förbruka aldrig betalda API-krediter utan användarens uttryckliga godkännande i förväg.

## Rendering i molnmiljön

Om Cycles rapporterar att OpenImageDenoise saknas, stäng av brusreduceringen med `bpy.context.scene.cycles.use_denoising = False` och testa en enskild bildruta.

## Arbetsflöde för In This Town

- Läs README.md. Använd town.py och scene.py med Blender 4.3.2 och FFmpeg 7.1.5. Behåll 1080 × 1920 och 30 bilder per sekund.
- Börja med synlig handling under första sekunden. Återanvänd actor, street och pose. Granska händer, fotkontakt, ansiktsuttryck och kamerautsnitt i flera provbilder.
- Spara privata avsnitt under local/. Använd exporterad ElevenLabs-röst och tidsdata lokalt. Kontrollera munformer mot tal innan godkännande.
- Kör python3 -m unittest -v vid ändringar. Rendera hela filmen först när användaren beställer den. Kontrollera då även ljud och rörelser med uppspelning och short_qa.py.
- Bevara licenser i vendor/reels. Kontrollera rättigheter separat för nya resurser.

## Godkänd stil

Använd assets/Town-1.blend, Town-2.blend och Town-3.blend som original.
Behåll figurernas geometri, ansikten, frisyrer, kläder, material och ljussättning.
Arbeta i kopior och jämför med motsvarande PNG. För Kim och Rio utgår
school.py direkt från Town-2.blend. Behåll fasta munformer vid tystnad.

## Godkänd referens för nya produktioner

School V2 (76c6ba5, assets/School-v2.blend) är stilreferens. Behåll referensfilerna oförändrade.
Använd dialogflödet för tal. Utgå från samma modeller i Town-2.blend och återanvänd
blickar, bryn och leder från School V2. Behåll helt stilla mun vid tystnad.
Använd inte den äldre rekvisitan i nya avsnitt om inte användaren ber om den.
