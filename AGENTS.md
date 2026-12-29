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
