"""File offsets use inclusive ranges. Each entry is one review choice."""


def group(name, target, *ranges):
    offsets = []
    for item in ranges:
        if isinstance(item, int):
            offsets.append(item)
        else:
            start, end = item
            offsets.extend(range(start, end + 1))
    return name, target, offsets


def gradient(name, start, end, targets):
    """Split a table by source TIA color index, ignoring bit 0."""
    def expand(rom):
        table = {}
        for i in range(start, end + 1):
            code = rom[i] & 254
            table.setdefault(code, []).append(i)
        return [(name, targets[code], offsets) for code, offsets in sorted(table.items())]
    return expand


ocean = {
    0x82: 2, 0x84: 2, 0x86: 2, 0x88: 10, 0x8a: 10,
    0x90: 2, 0x92: 2, 0x94: 2, 0x96: 2, 0x98: 10, 0x9a: 10,
    0xa0: 2, 0xa2: 2, 0xa4: 2, 0xa6: 10, 0xa8: 10, 0xaa: 10, 0xac: 10,
    0x44: 4, 0x1a: 12,
}

MOGUL = dict(
    name="Mogul Maniac", standard="NTSC",
    sha="ccb92936fedff331520af14d5728730099b4ed5b5d0117a402566f09bfaef036",
    shots={30: "Title", 150: "Animation", 480: "Start", 570: "Timer",
           780: "Slalom", 960: "Turn", 1260: "Gate"},
    keys=[[510, 518, 3], [540, 650, 4], [660, 700, 7], [705, 870, 4],
          [890, 940, 6], [960, 1280, 4]],
    note="The animated title reads program bytes as colors, so its lettering keeps the raw SECAM colors. "
         "The game derives the second terrain shade from the first (+$02).",
    groups=[
        group("Title background", 4, 0x177),
        # LDA $FA47,X → $EF…$F5 (loop at $F707).
        group("Snow", 14, 0xa47),
        group("Terrain and digits", 10, 0xa48),
        group("Timer", 12, 0xa49),
        group("Selection", 8, 0xa4a),
        group("Sky", 2, 0xa4b),
        group("Poles and skis", 2, 0xa4c),
        group("Opposite poles", 4, 0xa4d),
    ],
)

SURF = dict(
    name="Surf’s Up", standard="NTSC",
    sha="0dfcccfb4ff84f1fac97585f8f0185a1de6d4e0c7c0bd4a6840fcf767cd7413a",
    shots={30: "Title", 110: "Santa Cruz", 400: "Malibu", 600: "Waimea",
           1050: "Start", 1700: "Wave", 2300: "Score", 2600: "Surfer"},
    keys=[[60, 70, 0], [90, 2000, 7], [950, 2100, 0], [2200, 2310, 4]],
    note="Gradients become bands of color. Check the yellow surfer, the score, "
         "and the contrast between foam and water. The game still computes some effects at runtime.",
    groups=[
        # F8, bank 1: title, beach, and selection.
        group("Sky", 2, 0x136, 0x1078, 0x13b7),
        group("Logo", 12, 0x13ad),
        group("Title surfer", 4, 0x1404),
        group("Title surfboard", 4, (0x18f0, 0x18f9)),
        group("Sun", 12, 0x12c5),
        group("Horizon", 2, 0x12b2),
        gradient("Title", 0x1602, 0x1695, {**ocean, 0x88: 2}),
        gradient("Selection", 0x1a00, 0x1af9, ocean),
        # Bank 0: gameplay, immediate writes, RAM, and indirect tables.
        group("Surfer", 12, 0xa9),
        group("Beach", 12, 0x7c7, 0x7d4),
        group("Palm tree", 8, 0x77c),
        group("Scenery", 12, 0x780),
        group("Dark band", 0, 0x770),
        group("Red foam", 4, 0x8d4),
        group("Water", 2, 0x927),
        group("Dark obstacle", 0, 0x46c),
        group("Green obstacle", 8, 0x4cf),
        group("Red obstacle", 4, 0x55d),
        gradient("Wave", 0xc00, 0xcf0, ocean),
        gradient("Sunset", 0xdb0, 0xdbe,
                 {0x40: 4, 0x42: 4, 0x44: 4, 0x46: 4, 0x48: 4, 0x4a: 12, 0x4c: 12, 0x0e: 14}),
        gradient("Island", 0xdc0, 0xdce,
                 {0xd8: 8, 0xd6: 8, 0xd4: 8, 0xc2: 0, 0xb2: 0, 0xa2: 0, 0xa0: 0}),
        gradient("Twilight", 0xee0, 0xeee,
                 {0x6c: 6, 0x7a: 6, 0x88: 2, 0x8a: 2}),
    ],
)

PROFILES = {p["sha"]: p for p in (MOGUL, SURF)}
