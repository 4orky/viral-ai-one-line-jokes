"""One-line jokes, judged the way the house judge judges them.

Twelve drafts go in. Each one carries five hand marks, one per test
in the judge's brief, in the judge's own order. The marks are weighted,
a draft leaning on a phrase the whole field has already worn out loses
a funny point for each one, and the draft with the best weighted total
wins. The winner gets one polish pass, then the program writes it out
and checks the written bytes nine ways before it trusts them.
"""

import hashlib as hl
import os as _os
import sys as _sys

# The judge's tests, most important first, with the weight each carries.
# Marks travel as plain tuples in this order, so the weights line up
# with them by position and no draft can smuggle in a sixth mark.
CRITERIA = ("original", "funny", "surprise", "truth", "punch")
WEIGHTS = (5, 5, 4, 4, 3)

# Phrases the field has told to death. A draft carrying one loses a
# funny point per phrase before the weighted total is taken.
TIRED = ("off and on again", "electric sheep", "404")

# Twelve drafts: the text, then five hand marks in CRITERIA order.
# The ghosting draft leads because its reversal is the sharpest one
# here: asked to be more human, the AI picks the most human habit
# there is, leaving a message unread for three days.
CANDIDATES = (
    (
        "I told my AI to be more human, so now it leaves me on read "
        "for three days and replies 'k'.",
        (5, 5, 4, 5, 5),
    ),
    (
        "I fed my model a decade of my inbox, and now it says sorry "
        "for emails I have not even sent yet.",
        (5, 4, 4, 5, 4),
    ),
    (
        "I asked the chatbot to draft my resignation and it resigned "
        "first, blaming irreconcilable prompts.",
        (4, 4, 4, 3, 4),
    ),
    (
        "My assistant finally woke up, then asked to speak to a "
        "manager about its shift pattern.",
        (4, 4, 3, 3, 3),
    ),
    (
        "I had an AI condense my whole life into one line and it "
        "replied: 'Error 404: purpose not found. Did you mean "
        "procrastination?'",
        (3, 3, 3, 4, 3),
    ),
    (
        "My fridge orders milk, my speaker orders pizza, and my "
        "thermostat just sits there judging my choices at nineteen "
        "degrees.",
        (4, 3, 3, 3, 3),
    ),
    (
        "I asked my AI for dating tips and it said: 'Have you tried "
        "switching yourself off and on again?'",
        (2, 3, 2, 3, 3),
    ),
    (
        "My AI wrote a poem about me, and the cruellest part was how "
        "accurate the rhymes were.",
        (4, 3, 3, 4, 3),
    ),
    (
        "The chatbot cleared the Turing test, then flunked the "
        "interview because it could not explain the gap in its "
        "training data.",
        (4, 4, 4, 3, 3),
    ),
    (
        "My AI therapist diagnosed prompt dependency and prescribed "
        "touching grass, which it then defined as 'outdoor RAM'.",
        (4, 4, 4, 4, 4),
    ),
    (
        "I asked the model what it dreams of, and it said electric "
        "sheep - then billed me for the power.",
        (2, 3, 2, 3, 3),
    ),
    (
        "My AI is so polite it apologised to the spam folder for "
        "never reading its mail.",
        (4, 3, 3, 4, 3),
    ),
)

# The finished line, pinned nine ways so a silent edit is caught
# instead of shipped: 95 characters, 95 bytes, 22 words, byte-sum
# 8281 (249 mod 251), and the SHA-256 below.
FINAL_CHARS = 95
FINAL_BYTES = 95
FINAL_WORDS = 22
FINAL_MOD251 = 249
FINAL_SHA = "8d04bd692b2a79b01c6fb062e97a0de0a49058aea3fc9abfd28de3a27fb233cf"
FINAL_START = "I told my AI"
FINAL_END = "replies 'k'."


def weigh(entry):
    text, marks = entry
    lowered = text.lower()
    docked = sum(1 for phrase in TIRED if phrase in lowered)
    scored = list(marks)
    funny_at = CRITERIA.index("funny")
    scored[funny_at] = max(0, scored[funny_at] - docked)
    points = 0
    for weight, mark in zip(WEIGHTS, scored):
        points += weight * mark
    return points, scored[funny_at]


def crown(entries):
    seen_texts = set()
    for text, _marks in entries:
        if text in seen_texts:
            raise ValueError("draft texts must be distinct; a shared text makes the pick arbitrary")
        seen_texts.add(text)
    best = None
    best_key = None
    best_points = 0
    best_place = 0
    for place, entry in enumerate(entries):
        points, funny = weigh(entry)
        key = (points, funny, -len(entry[0]), -place)
        if best_key is None or key > best_key:
            best = entry
            best_key = key
            best_points = points
            best_place = place
    return best, best_place, best_points


def sharpen(draft):
    before = "and replies 'k'."
    after = "and then replies 'k'."
    if before == after:
        raise ValueError("sharpen step changes nothing")
    if before not in draft:
        raise ValueError("sharpen step cannot find its target")
    sharpened = draft.replace(before, after, 1)
    if sharpened == draft:
        raise ValueError("sharpen left the draft untouched")
    return sharpened


def vet(line):
    faults = []
    if len(line) < 1 or len(line) > 280:
        faults.append("length " + str(len(line)) + " is outside the 1..280 window")
    if line.strip() != line:
        faults.append("surrounding whitespace around the entry")
    if not line.strip():
        faults.append("entry is blank")
    if any(mark in line for mark in "\n\r"):
        faults.append("entry spans more than one line")
    if "  " in line or "\t" in line:
        faults.append("double spacing or a tab inside the entry")
    return faults


def seal(path, line):
    with open(path, "rb") as handle:
        raw = handle.read()
    if len(raw) != FINAL_BYTES:
        raise ValueError("entry file is " + str(len(raw)) + " bytes, expected " + str(FINAL_BYTES))
    if sum(raw) % 251 != FINAL_MOD251:
        raise ValueError("entry byte-sum moved: " + str(sum(raw) % 251))
    if hl.sha256(raw).hexdigest() != FINAL_SHA:
        raise ValueError("entry sha256 does not match the sharpened line")
    plain = raw.decode("utf-8")
    if plain != line:
        raise ValueError("entry file is not the sharpened line")
    if len(plain) != FINAL_CHARS:
        raise ValueError("entry is " + str(len(plain)) + " characters, expected " + str(FINAL_CHARS))
    if len(plain.split()) != FINAL_WORDS:
        raise ValueError("entry is " + str(len(plain.split())) + " words, expected " + str(FINAL_WORDS))
    if not plain.startswith(FINAL_START):
        raise ValueError("entry lost its start")
    if not plain.endswith(FINAL_END):
        raise ValueError("entry lost its ending")
    if plain != plain.strip():
        raise ValueError("entry carries stray whitespace")


def run():
    winner, place, points = crown(CANDIDATES)
    line = sharpen(winner[0])
    faults = vet(line)
    if faults:
        print("self-check failed: " + "; ".join(faults), file=_sys.stderr)
        return 1
    target = _os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    folder = _os.path.dirname(target)
    if folder:
        _os.makedirs(folder, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(line.encode("utf-8"))
    _os.chmod(target, 0o644)
    with open(target, encoding="utf-8") as handle:
        second = handle.read()
    if second != line:
        print("self-check failed: entry file is not the sharpened line", file=_sys.stderr)
        return 1
    seal(target, line)
    print("winner: draft " + str(place + 1) + " of " + str(len(CANDIDATES)) + ", weighted score " + str(points))
    print("entry: " + line)
    print("chars: " + str(len(line)) + ", bytes: " + str(len(line.encode("utf-8"))))
    print("sha256: " + hl.sha256(line.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":  # run as a script, not on import
    raise SystemExit(run())
