"""One colour per quantity, the same across a whole chapter (students learn the colour language).

A chapter store (chapters/<chapter>.colors.json) remembers symbol -> colour. A new symbol gets the first colour of
its kind (length, force, pressure ...) that is not already used in the same question.
"""
import json
import os

from .units import dims

PALETTE = {
    "blue": "#58c4dd", "teal": "#4dd0a1", "green": "#83c167", "yellow": "#ffd166", "orange": "#ff8c42", "pink": "#f06595",
    "violet": "#b388ff", "red": "#ff6b6b", "sky": "#74c0fc", "lime": "#c0eb75", "peach": "#ffa8a8", "sand": "#e9c46a",
    "grey": "#aab4c3", "cyan": "#3bc9db", "rose": "#faa2c1", "mint": "#96f2d7",
}
# preferred colours per kind of quantity (by pint dimensionality string)
BY_DIM = {
    "[length]": ["blue", "teal", "sky", "cyan", "mint"],
    "[mass]": ["pink", "rose", "peach"],
    "[time]": ["sand", "peach"],
    "[length] / [time]": ["green", "lime", "mint"],
    "[length] / [time] ** 2": ["grey", "sand"],
    "[length] * [mass] / [time] ** 2": ["orange", "red", "peach"],
    "[mass] / [length] / [time] ** 2": ["yellow", "sand", "orange"],
    "[length] ** 2": ["violet", "cyan", "rose"],
    "[length] ** 3": ["violet", "rose"],
    "[mass] / [length] ** 3": ["violet", "rose", "pink"],
    "[length] ** 2 * [mass] / [time] ** 2": ["lime", "green", "yellow"],
    "[mass] / [time] ** 2": ["cyan", "teal"],
    "[mass] / [length] / [time]": ["peach", "rose"],
    "1 / [time]": ["sky", "cyan"],
    "[temperature]": ["red", "orange"],
    "[substance]": ["teal", "mint"],
    "[mass] / [substance]": ["violet", "rose"],
    "1 / [substance]": ["sky", "blue"],
    "dimensionless": ["yellow", "grey", "mint"],
}
ORDER = ["blue", "orange", "green", "yellow", "pink", "violet", "teal", "sky", "red", "lime", "sand", "cyan", "peach", "rose", "mint", "grey"]


class ChapterColors:
    def __init__(self, chapter, folder):
        self.path = os.path.join(folder, f"{chapter or 'default'}.colors.json")
        self.map = json.load(open(self.path)) if os.path.exists(self.path) else {}

    def assign(self, quantities):
        """quantities: list of (id, symbol tex, pint unit, role) -> {id: hex colour}"""
        used, out = set(), {}
        for qid, sym, u, role in quantities:
            if qid == "pi":
                out[qid] = PALETTE["grey"]; continue
            name = self.map.get(sym)
            if name and name not in used:
                out[qid] = PALETTE[name]; used.add(name); continue
            d = str(dims(u)) if dims(u) else "dimensionless"
            pref = BY_DIM.get(d, []) + ORDER
            name = next((c for c in pref if c not in used), "grey")
            used.add(name)
            out[qid] = PALETTE[name]
            self.map.setdefault(sym, name)
        return out

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        json.dump(self.map, open(self.path, "w"), indent=1, ensure_ascii=False)
