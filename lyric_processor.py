from fugashi import Tagger
from jamdict import Jamdict
from pykakasi import kakasi
import json
import os

def katakana_to_hiragana(text):
    return ''.join(
        chr(ord(ch) - 0x60) if 'ァ' <= ch <= 'ン' else ch
        for ch in text
    )

tagger = Tagger()
jam = Jamdict()
kks = kakasi()

GRAMMAR_NOUNS = {
    "様", "等", "事", "物", "所", "為", "時", "方"
}

os.makedirs("word_frequency", exist_ok=True)
definition_cache = {}

num_files = len(os.listdir("lyrics"))
for i, file in enumerate(os.listdir("lyrics")):
    print(f"\rProgress: {(i/num_files * 100):.2f}% ", end="")
    if not file.endswith(".txt"):
        continue

    with open(f"lyrics/{file}", "r", encoding="utf-8") as f:
        text = f.read()

    # lemma -> data
    freq = {}

    for token in tagger(text):
        lemma = token.feature.lemma
        pos = token.feature.pos1

        if lemma in GRAMMAR_NOUNS:
            continue

        if not lemma:
            continue

        if pos in ["助詞", "助動詞"]:
            continue

        # normalize lemma (remove conjugation suffixes)
        lemma = lemma.split("-")[0]

        if lemma not in freq:
            # reading / romaji computed once
            reading = katakana_to_hiragana(token.feature.lForm)
            romaji = "".join(item["hepburn"] for item in kks.convert(reading))

            if not reading and not romaji:
                continue

            definitions = []
            if lemma in definition_cache:
                definitions = definition_cache[lemma]
            else:
                definitions = [x.text().split(" : ")[1] for x in jam.lookup(lemma).entries]
                definition_cache[lemma] = definitions


            freq[lemma] = {
                "lemma": lemma,
                "reading": reading,
                "romaji": romaji,
                "definitions": definitions,
                "count": 1,
                "occurrences": [token.surface],

            }
        else:
            freq[lemma]["count"] += 1
            freq[lemma]["occurrences"].append(token.surface)

    if len(freq) == 0:
        continue
    
    # write per-song frequency file
    out_path = f"word_frequency/{file.removesuffix('.txt')}.json"

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(
            list(freq.values()),
            f,
            ensure_ascii=False,
            indent=4
        )

print("\rProgress: 100.00%")
print("Done")