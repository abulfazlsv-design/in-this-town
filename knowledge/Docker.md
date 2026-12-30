# Docker för Eli V4

Dockerfilen och den krypterade lagringen är kvar. Endast Eli-originalet, den statiska Eli-riggen, referensbilden och fontlicensen tas med från assets. Äldre miljöer och testscener ligger utanför byggunderlaget. Den tidigare publicerade GHCR-versionen innehåller äldre grafik och ska inte användas som Eli-version.

[GitHub Actions](https://github.com/abulfazlsv-design/in-this-town/actions/runs/52741999041) bygger på en offentlig standardmaskin. Vid push genomförs Python-tester, en statisk riggkontroll och en laddningskontroll av den färdiga riggen utan att producera film.

Videotestet och publicering till GHCR kräver en manuell körning med `video_approved` efter uttryckligt tillstånd. Full publicering sker först när även videokontrollerna har lyckats. Ingen ny image ska startas på Runpod utan kostnadsgodkännande. Bevara inställningarna i [[Runpod-start]].
