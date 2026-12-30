# Skådespeleri

[[Manus och ljud]] · [[Modeller]] · [[Kvalitetskontroll]]

| Fält i repliken | Val |
|---|---|
| speaker | Kim eller Rio |
| emotion | calm, curious, proud, doubt, sheepish, surprise, amused, angry |
| reaction | Valfri känsla från samma lista för den som lyssnar |
| gesture | ask lyfter en arm, boast slår ut med armen, lean lutar sig fram, shrug rycker på axlarna |
| shot | pair visar båda, single följer talaren, reveal klipper tillbaka till båda efter repliken |

Lämna omkring 0,8 sekunder efter sista reveal så att reaktionen syns. Låt blicken gå före huvudet. Ge lyssnaren ett uttryck som svarar på repliken. Exempelvis kan självsäkerhet mötas med tvivel.

## Munformer

Rhubarb skapar tidsintervall per talare. Tre redigerbara ytor per mun visar munhåla, tänder och tunga. Basformen X är vila. A stänger läpparna, B visar tänder, C och D öppnar munnen, E och F rundar läpparna, G visar övertänder mot underläpp och H lyfter tungan. Närliggande former blandas i högst 20 ms på vardera sida av en gräns. Ljudstyrkan påverkar enbart talade öppna former. När den andra figuren talar är munnen i vila.

I Blender kan du välja exempelvis Kim.mouth.0 och öppna objektdata för att granska formnycklarna. Ändra återanvändbara uttryck i dialogue/facial.py och kroppsspråket i dialogue/direct.py. dialogue/performance.py innehåller kontroll av blick, ögonlock och bryn från School V2.
