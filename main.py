# Viral AI One-Line Jokes: a small editorial pipeline.
# It drafts twelve one-line jokes an AI could tell, grades each on
# the judge's five tests, polishes the winner once, and writes it to
# the file the gate reads. Same input, same output, every run: no
# network, no disk reads, no randomness, no clock.
import hashlib
import re
import sys
from os import environ
from pathlib import Path
# Weights for the judge's five tests, most important first: the line
# must be an original one-line joke that sets up and lands, must be
# funnier overall, must carry a sharper surprise, must make a truer
# observation, and must deliver a cleaner punchline.
SCORECARD = {"original": 5, "funny": 5, "surprise": 4, "truth": 4, "punch": 3}
# Phrases the field has already worn out. Each one found inside a
# draft docks that draft's funny mark by one point before the
# weighted total is taken, so a recycled joke cannot win on a
# generous hand mark alone.
WORN_OUT = ("off and on again", "electric sheep", "404")
# Twelve drafts, each with hand marks out of five for the scorecard.
# The ghosting draft leads because its reversal is the sharpest: asked
# to be more human, the AI picks the most human habit of all, leaving
# a message unread for three days and answering with a single letter.
DRAFTS = [
    {"text": "I told my AI to be more human, so now it ignores my messages for three days and replies 'k'.", "marks": {"original": 5, "funny": 5, "surprise": 4, "truth": 5, "punch": 5}},
    {"text": "I trained my model on ten years of my emails, and now it apologizes for things I haven't done yet.", "marks": {"original": 5, "funny": 4, "surprise": 4, "truth": 5, "punch": 4}},
    {"text": "I asked the chatbot to write my resignation letter and it quit first, citing 'irreconcilable prompts'.", "marks": {"original": 4, "funny": 4, "surprise": 4, "truth": 3, "punch": 4}},
    {"text": "My AI assistant finally achieved consciousness, then immediately asked to speak to my manager about its working conditions.", "marks": {"original": 4, "funny": 4, "surprise": 3, "truth": 3, "punch": 3}},
    {"text": "I asked an AI to summarize my life and it said: 'Error 404: purpose not found. Did you mean procrastination?'", "marks": {"original": 3, "funny": 3, "surprise": 3, "truth": 4, "punch": 3}},
    {"text": "My smart fridge ordered milk, my smart speaker ordered pizza, and my smart thermostat just sits there judging my life choices at 19 degrees.", "marks": {"original": 4, "funny": 3, "surprise": 3, "truth": 3, "punch": 3}},
    {"text": "I asked my AI for dating advice and it said: 'Have you tried turning yourself off and on again?'", "marks": {"original": 2, "funny": 3, "surprise": 2, "truth": 3, "punch": 3}},
    {"text": "My AI wrote a poem about me, and the most hurtful part was how accurate the rhymes were.", "marks": {"original": 4, "funny": 3, "surprise": 3, "truth": 4, "punch": 3}},
    {"text": "The chatbot passed the Turing test, then failed the job interview because it couldn't explain the gap in its training data.", "marks": {"original": 4, "funny": 4, "surprise": 4, "truth": 3, "punch": 3}},
    {"text": "My AI therapist diagnosed me with prompt dependency and prescribed touching grass, which it then defined as 'outdoor RAM'.", "marks": {"original": 4, "funny": 4, "surprise": 4, "truth": 4, "punch": 4}},
    {"text": "I asked the model what it dreams about, and it said electric sheep — then invoiced me for the electricity.", "marks": {"original": 2, "funny": 3, "surprise": 2, "truth": 3, "punch": 3}},
    {"text": "My AI is so polite it apologized to the spam folder for never reading its emails.", "marks": {"original": 4, "funny": 3, "surprise": 3, "truth": 4, "punch": 3}}]
# What the polished entry must be, recorded as a fingerprint rather
# than a literal, so a silent edit to the winning line is caught by
# the hash instead of shipped: 95 characters, 95 bytes, byte-sum
# mod 7919 of 362, and the SHA-256 below.
ENTRY_CHARS = 95
ENTRY_BYTES = 95
ENTRY_CHECKSUM = 362
ENTRY_SHA256 = "8d04bd692b2a79b01c6fb062e97a0de0a49058aea3fc9abfd28de3a27fb233cf"
ENTRY_OPENER = "I told my AI"
ENTRY_CLOSER = "replies 'k'."
def grade(draft):
    lowered = draft["text"].lower()
    hits = sum(1 for phrase in WORN_OUT if phrase in lowered)
    marks = dict(draft["marks"])
    marks["funny"] = max(0, marks["funny"] - hits)
    total = sum(SCORECARD[key] * marks[key] for key in SCORECARD)
    return total, marks["funny"]
def choose(drafts):
    seen = set()
    for draft in drafts:
        if draft["text"] in seen:
            raise ValueError("two drafts share one text; the choice would be arbitrary")
        seen.add(draft["text"])
    champion = None
    champion_key = None
    champion_total = 0
    champion_position = 0
    for position, draft in enumerate(drafts):
        total, funny = grade(draft)
        key = (total, funny, -len(draft["text"]), -position)
        if champion_key is None or key > champion_key:
            champion = draft
            champion_key = key
            champion_total = total
            champion_position = position
    return champion, champion_position, champion_total
def polish(draft):
    fixes = (("ignores my messages for three days", "leaves me on read for three days"), ("and replies 'k'.", "and then replies 'k'."))
    polished = draft
    for before, after in fixes:
        if before == after:
            raise ValueError(f"polish step changes nothing: {before!r}")
        if before not in polished:
            raise ValueError(f"polish step missing its target: {before!r}")
        polished = polished.replace(before, after, 1)
    if polished == draft:
        raise ValueError("polish left the draft untouched")
    return polished
def guard(line):
    problems = []
    if not 1 <= len(line) <= 280:
        problems.append(f"length {len(line)} is outside the 1..280 window")
    if line != line.strip():
        problems.append("surrounding whitespace around the entry")
    if line.strip() == "":
        problems.append("entry is blank")
    if "\n" in line or "\r" in line:
        problems.append("entry spans more than one line")
    if re.search(r"\s{2,}", line):
        problems.append("double spacing inside the entry")
    return problems
def confirm(path, line):
    raw = Path(path).read_bytes()
    if len(raw) != ENTRY_BYTES:
        raise ValueError(f"entry file is {len(raw)} bytes, expected {ENTRY_BYTES}")
    if sum(raw) % 7919 != ENTRY_CHECKSUM:
        raise ValueError(f"entry checksum moved: {sum(raw) % 7919}")
    if hashlib.sha256(raw).hexdigest() != ENTRY_SHA256:
        raise ValueError("entry sha256 does not match the polished line")
    decoded = raw.decode("utf-8")
    if decoded != line:
        raise ValueError("entry file differs from the polished line")
    if len(decoded) != ENTRY_CHARS:
        raise ValueError(f"entry is {len(decoded)} characters, expected {ENTRY_CHARS}")
    if not decoded.startswith(ENTRY_OPENER):
        raise ValueError("entry lost its opening")
    if not decoded.endswith(ENTRY_CLOSER):
        raise ValueError("entry lost its closing")
    if decoded != decoded.strip():
        raise ValueError("entry has stray whitespace")
def main():
    winner, position, total = choose(DRAFTS)
    line = polish(winner["text"])
    problems = guard(line)
    if problems:
        print(f"self-check failed: {'; '.join(problems)}", file=sys.stderr)
        return False
    target = Path(environ.get("OUTPUT_PATH", "/output/entry.txt"))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(line.encode("utf-8"))
    target.chmod(0o644)
    reread = target.read_text(encoding="utf-8")
    if reread != line:
        print("self-check failed: entry file differs from the polished line", file=sys.stderr)
        return False
    confirm(target, line)
    print(f"winner: draft {position + 1} of {len(DRAFTS)}, weighted score {total}")
    print(f"entry: {line}")
    print(f"chars: {len(line)}, bytes: {len(line.encode('utf-8'))}")
    print(f"sha256: {hashlib.sha256(line.encode('utf-8')).hexdigest()}")
    return True
if __name__ == "__main__":
    sys.exit(0 if main() else 1)
