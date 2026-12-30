# Rendering och kodning

[[Eli-v4]] använder Blender 4.3.2 och FFmpeg 7.1.5. Produktionsprofilen `eli` använder 512 × 910 vid 30 bilder per sekund. Profilen behåller originalets Cycles-inställningar och använder `nlmeans=s=6:p=5:r=11`. Den tidigare extra färgmättnaden är borttagen. 540 × 960 och stående 1080p i 30 eller 60 fps finns som tekniska leveransformat. Endast originalformatet har verifierats mot referensfilen.

Renderingsval för CPU, OptiX, CUDA och Eevee finns kvar. Använd Cycles för bildstandarden. Även parallell filtrering, val av kodare, OIDN för diagnostik och användarens manuella memer finns kvar. Föregående GPU-tider kan inte förutsäga prestandan för denna scen. Det nya grundprovet utan manus använder den statiska Eli-riggen och tyst ljud, så det mäter inte rörelsekostnaden.

För framtida godkänd dialog, se [manusformatet](../dialogue/example.json). De lokala ljudfilerna i exemplet är platshållare. Rhubarb 1.14.0 får verkligt ljud först efter beställning. Flite är reserverat för uttryckliga syntetiska tester. Använd Eli-versionen med taggen som börjar på `8260c54`. Se [[Docker]] och [[Runpod]].
