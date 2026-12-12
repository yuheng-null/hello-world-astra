"""The music and the film share this clock. Each bar lasts two seconds."""

from bisect import bisect_right

# cut / world / camera / particle field / weight of impact
CUTS = [
    (0, "pulse", 0, 0, 0),
    (8, "clock", 0, 0, 0.1),
    (12, "clock", 1, 0, 0.4),
    (16, "eclipse", 0, 13, 0.9),
    (24, "iris", 0, 0, 0.3),
    (30, "machine", 0, 0, 0.8),
    (36, "machine", 1, 0, 0.38),
    (40, "signal", 0, 0, 0.18),
    (48, "signal", 1, 1, 0.27),
    (56, "signal", 2, 2, 0.45),
    (64, "ocean", 0, 0, 1.0),
    (72, "city", 0, 0, 0.45),
    (76, "city", 1, 0, 0.2),
    (80, "crystal", 0, 0, 0.42),
    (86, "grid", 0, 0, 0.13),
    (96, "crystal", 1, 3, 0.72),
    (104, "dust", 0, 4, 0.6),
    (112, "dust", 1, 5, 0.6),
    (120, "library", 0, 0, 0.42),
    (124, "library", 1, 0, 0.48),
    (130, "dust", 2, 6, 0.18),
    (136, "dust", 3, 7, 0.3),
    (144, "dust", 4, 8, 0.38),
    (152, "pulse", 1, 0, 0.05),
    (160, "dunes", 0, 0, 0.27),
    (170, "dunes", 1, 0, 0.12),
    (176, "machine", 2, 0, 0.3),
    (180, "machine", 3, 0, 0.25),
    (186, "city", 2, 0, 0.42),
    (190, "library", 2, 0, 0.22),
    (196, "signal", 3, 9, 0.35),
    (200, "clock", 2, 0, 0.16),
    (204, "pulse", 2, 0, 0),
    (208, "tunnel", 0, 10, 1.1),
    (212, "hole", 0, 0, 0.73),
    (216, "city", 3, 0, 0.5),
    (218, "iris", 1, 0, 0.4),
    (220, "dust", 5, 11, 0.71),
    (224, "fract", 0, 0, 0.9),
    (226, "tunnel", 1, 10, 0.4),
    (228, "machine", 4, 0, 0.7),
    (230, "dust", 6, 12, 0.53),
    (232, "hole", 1, 0, 0.66),
    (234, "ocean", 1, 0, 0.3),
    (235, "clock", 3, 0, 0.27),
    (236, "iris", 2, 0, 0.45),
    (237, "crystal", 2, 3, 0.25),
    (238, "tunnel", 2, 10, 0.6),
    (240, "planet", 0, 0, 0.35),
    (250, "planet", 1, 0, 0.18),
    (256, "pulse", 3, 0, 0.1),
    (260, "eclipse", 1, 0, 0.56),
    (272, None, 0, 0, 0),
]
MARKS = [r[0] for r in CUTS]


def current(t):
    i = bisect_right(MARKS, t) - 1
    start, name, camera, particle, hit = CUTS[i]
    return start, MARKS[i + 1] - start, name, camera, particle, hit
