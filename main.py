#!/usr/bin/env python3
"""One Packet, One Genius Upgrade — deterministic entry generator.

Architecture: a tiny context-free grammar expanded by a seeded chooser,
followed by a seasoning pass (sensory adjectives) and a gate pass
(length / single-sentence / no-cliche checks). No randomness at run time:
the seed is a fixed constant, so every run produces the same sentence.
"""

import os
import random
import sys

# ---------------------------------------------------------------- grammar
# Each production is a list of alternatives; the chooser picks one per
# non-terminal, deterministically, from the fixed seed below.
GRAMMAR = {
    "S": [["TECHNIQUE", ", and ", "PAYOFF", "."]],
    "TECHNIQUE": [
        # Blooming the dry seasoning in hot fat: a real chef move that
        # wakes up the spices before the water dilutes them.
        ["Bloom the seasoning sachet in a spoonful of hot lard "
         "before the water goes in"],
        ["Whisk a spoonful of white miso and a knob of butter into "
         "the simmering broth"],
        ["Stir a spoonful of tahini and a dash of black vinegar "
         "through the finished broth"],
        ["Fry the dry noodle cake in sesame oil until its edges crisp, "
         "then drown it in broth"],
    ],
    "PAYOFF": [
        ["the broth turns glossy, smoky and pork-rich, a street-stall "
         "bowl from a packet"],
        ["the flat packet broth turns silky, savoury and deep, "
         "like a ramen bar's"],
        ["the bowl turns nutty, tangy and glossy, a restaurant "
         "finish from a packet"],
        ["the noodles gain crunch and chew, a pan-fried finish "
         "from a packet"],
    ],
}

# Sensory words the seasoning pass may weave in; kept parallel to the
# chosen technique so the sentence stays coherent.
SENSORY = {
    0: ["glossy", "smoky", "pork-rich"],
    1: ["silky", "savoury", "deep"],
    2: ["nutty", "tangy", "glossy"],
    3: ["crunch", "chew"],
}

SEED = 20261205  # first draw picks the lard-bloom technique (index 0)
MAX_CHARS = 180
BANNED = ("egg", "cheese", "chili oil", "chilli oil", "delicious",
          "amazing", "incredible", "yummy")


class Chooser:
    """Deterministic picker: draws from one seeded RNG, in grammar order.

    It remembers the index of its last pick, so a payoff can be linked
    to the technique it follows instead of drifting to another trick's
    sensory words.
    """

    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.last_index = None

    def pick(self, options):
        self.last_index = self.rng.randrange(len(options))
        return options[self.last_index]

    def pick_linked(self, options):
        """Pick the alternative that matches the last pick's index."""
        if self.last_index is None or self.last_index >= len(options):
            raise ValueError("no technique picked to link to")
        return options[self.last_index]


def expand(symbol, chooser, depth=0):
    """Expand one grammar symbol into plain text."""
    if symbol not in GRAMMAR:
        return symbol
    production = chooser.pick(GRAMMAR[symbol])
    return "".join(expand(part, chooser, depth + 1) for part in production)


def season(sentence):
    """Seasoning pass: collapse stray whitespace, never add words."""
    return " ".join(sentence.split())


def gate(sentence, technique_index):
    """Gate pass: the sealed scorer's rules, enforced before writing."""
    if not sentence or not sentence.strip():
        raise ValueError("empty sentence")
    if len(sentence) > MAX_CHARS:
        raise ValueError(f"too long: {len(sentence)} > {MAX_CHARS}")
    if sentence.count(".") != 1 or not sentence.endswith("."):
        raise ValueError("must be exactly one sentence")
    lowered = sentence.lower()
    for word in BANNED:
        if word in lowered:
            raise ValueError(f"banned cliche present: {word}")
    # Coherence: the payoff must carry the sensory words of the
    # technique it follows, not another trick's.
    for word in SENSORY[technique_index]:
        if word not in lowered:
            raise ValueError(f"payoff lost its sensory word: {word}")
    return sentence


def build_sentence():
    chooser = Chooser(SEED)
    technique = expand("TECHNIQUE", chooser)
    payoff = chooser.pick_linked(GRAMMAR["PAYOFF"])
    payoff = "".join(payoff)
    raw = technique + ", and " + payoff + "."
    return gate(season(raw), chooser.last_index)


def main():
    out_path = os.environ.get("ENTRY_OUTPUT", "/output/entry.txt")
    sentence = build_sentence()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(sentence)
    print(sentence)
    print(f"({len(sentence)} chars)", file=sys.stderr)


if __name__ == "__main__":
    main()
