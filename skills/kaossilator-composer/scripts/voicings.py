"""Musical intervals for the chord programs and the Stylophone note follower."""

from panel import PROGRAMS, key

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def intervals(p, y, mode="model"):
    # Represent the nominal voicing once. The model can add quieter octave layers.
    if p == 51 and mode == "model":
        return (3, 10, 12, 19)
    if p == 55:
        return (0, 7, 12)
    if p in (57, 59):
        minor = int(y < 0.5)
        if p == 57 and mode == "model":
            return (0, 12, 16 - minor, 19, 23 - minor)
        return (0, 4 - minor, 7, 11 - minor)
    if 50 <= p <= 59:
        return (0, 4, 7)
    return (0,)


def name(midi):
    return NAMES[midi % 12] + str(midi // 12 - 1)


def chords(root, mode):
    base = key(root) - 12
    for p in range(50, 60):
        row = PROGRAMS[p]
        for y in [0.25, 0.75] if p in (57, 59) else [0.5]:
            steps = intervals(p, y, mode)
            label = "low" if y < 0.5 else "high" if y > 0.5 else "any"
            print(
                row["id"],
                row["name"],
                "|",
                row["y"],
                label,
                "|",
                steps,
                "|",
                " ".join(name(base + i) for i in steps),
            )
