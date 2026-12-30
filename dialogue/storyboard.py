"""Small offline intent classifier and reproducible shot planner for the seaside set."""
from collections import Counter
import hashlib
import json
from math import log
import random
import re

# Swedish and English examples. No external model, data upload or paid service.
EXAMPLES = {
    "lagoon": ["blue sky summer beach sea wind ice cream pier day sunny sail lighthouse",
               "sommar hav vind sol brygga strand glass båt fyr dag"],
    "sakura": ["pink spring park flowers garden cherry blossom picnic sakura petals",
               "rosa vår park blommor trädgård körsbär picknick blomblad"],
    "sunset": ["dusk warm sunset lanterns night lights fireworks golden evening moon",
               "skymning solnedgång lyktor kväll natt ljus fyrverkerier måne"],
}
PALETTES = {
    "lagoon": ["008BFF","67ECFF","FFE8B4","FF405C","04BBC5","FFAC11"],
    "sunset": ["5845CF","FF809D","FFCE63","FF5735","824DC7","FFD33B"],
    "sakura": ["7074FA","8AEBFF","FFDEDD","F83582","30C89B","FFC236"],
}

def words(text):
    return re.findall(r"[^\W\d_]+",text.casefold())

def classify(story):
    """Multinomial naive Bayes, fitted on short theme examples with Laplace smoothing."""
    counts={tag:Counter(words(" ".join(rows))) for tag,rows in EXAMPLES.items()}
    vocab=set().union(*counts.values())
    tokens=[t for t in words(story) if t in vocab]
    def score(tag):
        freq=counts[tag]
        return sum(log((freq[t]+1)/(sum(freq.values())+len(vocab))) for t in tokens)
    return max(counts,key=score)

def plan(data):
    config=data["cinema"]
    lines=data["lines"]
    if len(lines)!=3 or lines[0]["speaker"]!=lines[2]["speaker"] or lines[0]["speaker"]==lines[1]["speaker"]:
        raise ValueError("Ballongscenen kräver tre repliker i ordningen A, B, A.")
    story=config.get("story","")+" "+" ".join(line["text"] for line in lines)
    seed=int.from_bytes(hashlib.sha256(json.dumps([story,config.get("seed",0)],ensure_ascii=False).encode()).digest()[:8],"big")
    rng=random.Random(seed)
    theme=config.get("theme") or classify(story)
    color=PALETTES[theme]
    # The catch leads the second line. The final reveal lands on the third.
    catch=lines[1]["start"]-.13
    lift=lines[1]["end"]+.06
    return dict(theme=theme, colors=color, seed=seed, lead=lines[0]["speaker"],
                cuts=[catch*.72,lift+.07],catch=catch,lift=lift,
                sky_roll=rng.uniform(-.075,.075), orbit=rng.uniform(.78,1.22),
                gust=rng.uniform(.8,1.25), tower=rng.uniform(6,10),
                balloon=config.get("balloon",rng.choice(["FFAC0C","FF506D","FFA415"])))
