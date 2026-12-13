"""Offsets fichier, bornes incluses. Une entrée = un choix de la revue."""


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
    """Partitionne une table par indice TIA source (bit 0 ignoré)."""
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
    shots={30: "Titre", 150: "Animation", 480: "Départ", 570: "Chrono",
           780: "Slalom", 960: "Virage", 1260: "Portique"},
    keys=[[510, 518, 3], [540, 650, 4], [660, 700, 7], [705, 870, 4],
          [890, 940, 6], [960, 1280, 4]],
    note="Les lettres animées du titre lisent des octets de programme. Leur défilement reste brut. "
         "Le second ton du relief est calculé à partir du premier (+$02).",
    groups=[
        group("Fond du titre", 4, 0x177),
        # LDA $FA47,X → $EF…$F5 (boucle $F707).
        group("Neige", 14, 0xa47),
        group("Relief et chiffres", 10, 0xa48),
        group("Chronomètre", 12, 0xa49),
        group("Sélection", 8, 0xa4a),
        group("Ciel", 2, 0xa4b),
        group("Piquets et skis", 2, 0xa4c),
        group("Piquets opposés", 4, 0xa4d),
    ],
)

SURF = dict(
    name="Surf’s Up", standard="NTSC",
    sha="0dfcccfb4ff84f1fac97585f8f0185a1de6d4e0c7c0bd4a6840fcf767cd7413a",
    shots={30: "Titre", 110: "Santa Cruz", 400: "Malibu", 600: "Waimea",
           1050: "Départ", 1700: "Vague", 2300: "Score", 2600: "Surfeur"},
    keys=[[60, 70, 0], [90, 2000, 7], [950, 2100, 0], [2200, 2310, 4]],
    note="Les dégradés sont réduits à des bandes. Surveiller la silhouette jaune, "
         "le score et la séparation entre écume et eau. Certains effets restent calculés.",
    groups=[
        # F8, banque 1 : titre, plage et sélection.
        group("Ciel", 2, 0x136, 0x1078, 0x13b7),
        group("Logo", 12, 0x13ad),
        group("Surfeur du titre", 4, 0x1404),
        group("Planche du titre", 4, (0x18f0, 0x18f9)),
        group("Soleil", 12, 0x12c5),
        group("Horizon", 2, 0x12b2),
        gradient("Titre", 0x1602, 0x1695, {**ocean, 0x88: 2}),
        gradient("Sélection", 0x1a00, 0x1af9, ocean),
        # Banque 0 : jeu, écritures immédiates, RAM et tables indirectes.
        group("Surfeur", 12, 0xa9),
        group("Plage", 12, 0x7c7, 0x7d4),
        group("Palmier", 8, 0x77c),
        group("Décor", 12, 0x780),
        group("Bande sombre", 0, 0x770),
        group("Écume rouge", 4, 0x8d4),
        group("Eau", 2, 0x927),
        group("Obstacle sombre", 0, 0x46c),
        group("Obstacle vert", 8, 0x4cf),
        group("Obstacle rouge", 4, 0x55d),
        gradient("Vague", 0xc00, 0xcf0, ocean),
        gradient("Soleil couchant", 0xdb0, 0xdbe,
                 {0x40: 4, 0x42: 4, 0x44: 4, 0x46: 4, 0x48: 4, 0x4a: 12, 0x4c: 12, 0x0e: 14}),
        gradient("Île", 0xdc0, 0xdce,
                 {0xd8: 8, 0xd6: 8, 0xd4: 8, 0xc2: 0, 0xb2: 0, 0xa2: 0, 0xa0: 0}),
        gradient("Crépuscule", 0xee0, 0xeee,
                 {0x6c: 6, 0x7a: 6, 0x88: 2, 0x8a: 2}),
    ],
)

PROFILES = {p["sha"]: p for p in (MOGUL, SURF)}
