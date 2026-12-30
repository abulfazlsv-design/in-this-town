# Manus och ljud

[[Produktion]] · [[Skådespeleri]]

Kopiera `dialogue/example.json` till en privat mapp under local. En rad motsvarar en replik. Lägg replikerna i ordning. Fältet pause är tystnaden i sekunder efter en replik. Sekvensen börjar med 0,1 sekunds marginal. Motorn lägger ljudfilerna efter varandra utan överlappning.

```json
{
  "language": "sv",
  "lines": [
    {"speaker":"Kim","text":"Hann du plugga?","audio":"kim.wav","emotion":"curious","gesture":"ask","shot":"pair","pause":0.18},
    {"speaker":"Rio","text":"I sömnen.","audio":"rio.mp3","emotion":"sheepish","gesture":"shrug","shot":"reveal","pause":0.8}
  ],
  "memes": [{"file":"reaktion.png","start":1.2,"end":1.7}]
}
```

- **Engelska** med `language` satt till `en` kan använda FFmpegs inbyggda Flite-röster slt (Kim) och rms (Rio). Utelämna audio för sådana testrepliker. Rhubarb läser även den engelska texten.
- **Svenska och andra språk** kräver en lokal ljudfil per replik. Rhubarb använder fonetisk analys. Lyssna extra noga eftersom uttalet kan kräva korrigeringar.
- **Egen röst** kan komma från en befintlig ElevenLabs-export. Använd WAV, MP3, M4A, OGG eller FLAC i manusmappen. Ange hela den talade texten. Inga ljud skickas till någon tjänst.
- **Memes** är valfria PNG- eller JPEG-filer som du väljer. Ta bort memes om du inte vill ha något överlägg. Tider räknas från videons början. FFmpeg lägger bilden i nederkant vid export.

Välj eget eller licensierat material. Förvara privata ljud och manus i local.
