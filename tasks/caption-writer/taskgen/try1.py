from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, ".")
from search import misread, report, search, valid  # noqa: E402

SPRITES = {
    "mushroom": ["WRRRRW", "RRWRRR", "RRRRWR", "WWYYWW", "WWYYWW", "WGGGGW"],
    "cat":      ["KWWWWK", "KKWWKK", "KYKKYK", "KKKKKK", "WKPPKW", "WWKKWW"],
    "rocket":   ["WWBBWW", "WBWWBW", "WBBBBW", "WBBBBW", "BBOOBB", "WOWWOW"],
    "tree":     ["WWGGWW", "WGGGGW", "GGGGGG", "WGGGGW", "WWOOWW", "WWOOWW"],
    "heart":    ["WRRWRR", "RRRRRR", "RRRRRR", "WRRRRW", "WWRRWW", "WWWRWW"],
}


def disjoint(name):
    return lambda t, d: not (misread(t, d, name) & valid(t, d))


def only_negative(t, d):
    return all(f[0] for f in valid(t, d))


for sprite, cond, colors in [("cat", disjoint("transpose"), "KWYP"), ("rocket", disjoint("vflip"), "WBO"),
                             ("tree", only_negative, "WGOR"), ("heart", disjoint("hflip"), "WRP")]:
    d = search(SPRITES[sprite], cond, colors)
    print(sprite, d)
    if d:
        report(SPRITES[sprite], d)
