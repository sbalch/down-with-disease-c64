"""Pack one editable SID voice into the event stream read by play_voice."""

import argparse
import re
from pathlib import Path

# Array position is the SID patch number in src/player.a. A rest has no pitch.
PATCHES = (
    "rest",
    "bass",
    "pop",
    "vocal",
    "guitar",
    "bend",
    "major",
    "fifth",
    "dom-shell",
    "minor",
    "kick",
    "snare",
    "hat",
    "open-hat",
    "tom",
    "crash",
    "ghost",
    "inversion",
    "clav",
    "organ",
)
CHROMATIC = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
# Highest interval added by the corresponding arpeggio or tom envelope.
UPWARD_SHIFT = {
    "major": 7,
    "fifth": 12,
    "dom-shell": 11,
    "minor": 7,
    "inversion": 8,
    "tom": 12,
}


def encode_event(fields):
    ticks, patch, *pitch = fields
    duration = int(ticks)
    if not 1 <= duration <= 255:
        raise ValueError("duration must be 1..255 ticks")
    if patch not in PATCHES:
        raise ValueError(f"unknown patch {patch!r}")
    event = bytearray((duration, PATCHES.index(patch)))
    if patch == "rest":
        if pitch:
            raise ValueError("a rest takes only its duration and patch name")
        return event
    if len(pitch) != 1:
        raise ValueError("a sounding event requires one pitch, e.g. F#3")
    match = re.fullmatch(r"([A-G]#?)(-?\d+)", pitch[0])
    if not match or match[1] not in CHROMATIC:
        raise ValueError(f"invalid pitch {pitch[0]!r}")
    # Scientific pitch notation uses MIDI note 60 for C4 and 69 for A4.
    note = 12 * (int(match[2]) + 1) + CHROMATIC.index(match[1])
    if not 0 <= note <= 127 - UPWARD_SHIFT.get(patch, 0):
        raise ValueError(f"{pitch[0]} exceeds the pitch-table range for {patch}")
    event.append(note)
    return event


def pack(source):
    result = bytearray()
    ticks = 0
    for number, line in enumerate(source.read_text().splitlines(), 1):
        # Semicolons start comments; '#' remains available for sharp pitches.
        fields = line.partition(";")[0].split()
        if not fields:
            continue
        try:
            event = encode_event(fields)
        except ValueError as exc:
            raise ValueError(f"{source}:{number}: {exc}") from exc
        ticks += event[0]
        result.extend(event)
    if ticks >= 65535:
        raise ValueError(
            f"{source}: score reaches the lighting cue sentinel at tick 65535"
        )
    result.append(0)  # A zero duration ends this voice independently of the others.
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        encoded = pack(args.source)
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    args.output.write_bytes(encoded)
