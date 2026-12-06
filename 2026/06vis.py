#!/usr/bin/env python3
"""Advent of Code 2026 – Day 6: Obscured Airfield, animated solution.

Run: python 06_vis.py                 (reads input/06.txt next to this file)
     python 06_vis.py --demo          (uses the example from the puzzle)
     python 06_vis.py --input path    (alternative input file)

Standard library only. GUI: Tkinter. All orientations and answers are computed
from the input. No puzzle answer is hard-coded. Press Space to pause/resume;
Left/Right to navigate phases. The timeline can be scrubbed in either direction.
"""

import argparse
import bisect
import math
import random
import sys
import time
from dataclasses import dataclass
from pathlib import Path
import tkinter as tk
from tkinter import ttk

DEMO = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
TARGETS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
DEMO_TARGETS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}

# Farben der Visualisierung
BG = "#0c1320"
PANEL = "#141f30"
PLOT = "#101a29"
LINE = "#293b50"
GRID = "#203247"
TEXT = "#e5edf7"
MUTED = "#9baec4"
ACCENT = "#5edac9"
CORNER = "#f6ba64"
EDGE = "#66b8f4"
INNER = "#718ba6"
GOOD = "#78dfa1"
BAD = "#ff8b89"
REF_COLORS = {1: "#f6ba64", 2: "#bd9cff", 3: "#66b8f4"}
FINAL = "#ff8ec8"


# ---------------------------------------------------------------------------
# 1. Der ursprüngliche Lösungsweg – Verbindungen und Gitterrekonstruktion
# ---------------------------------------------------------------------------


def parse(lines):
    paarungen = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        links, rechts = line.split("-")
        x = int(links)
        for val in rechts.split(","):
            paarungen.append((x, int(val)))

    bib = {}
    for x, y in paarungen:
        # Wie im Original: Jede Verbindung in beide Richtungen speichern.
        if x not in bib:
            bib[x] = []
        if y not in bib:
            bib[y] = []
        if y not in bib[x]:
            bib[x].append(y)
        if x not in bib[y]:
            bib[y].append(x)
    return paarungen, bib


@dataclass
class Placement:
    xy: tuple
    lamp: int
    parents: tuple = ()
    candidates: tuple = ()
    degree: int = 0


def jpgmodemrender(kord, koord, bib, seitenlaenge, used):
    """Originale Auswahlregeln; zusätzlich Infos für die Visualisierung."""
    x, y = kord
    if y == 0:
        parents = (koord[(x - 1, y)],)
        candidates = tuple(bib[parents[0]])
        degree = 2 if x == seitenlaenge - 1 else 3
        # Original wählt den letzten passenden Kandidaten.
        valid = [v for v in candidates if v not in used and len(bib[v]) == degree]
        if valid:
            return Placement(kord, valid[-1], parents, candidates, degree)
    elif x == 0:
        parents = (koord[(x, y - 1)],)
        candidates = tuple(bib[parents[0]])
        degree = 2 if y == seitenlaenge - 1 else 3
        valid = [v for v in candidates if v not in used and len(bib[v]) == degree]
        if valid:
            return Placement(kord, valid[-1], parents, candidates, degree)
    else:
        links, oben = koord[(x - 1, y)], koord[(x, y - 1)]
        parents = (links, oben)
        candidates = tuple(bib[links])
        for valx in candidates:
            if valx in used:
                continue
            if valx in bib[oben]:
                return Placement(kord, valx, parents, candidates, len(bib[valx]))
    raise ValueError(f"Kein passender Nachbar an Position {kord} gefunden.")


def reconstruct(bib):
    n = math.isqrt(len(bib))
    if n < 3 or n * n != len(bib) or n % 2 == 0:
        raise ValueError("Ein ungerades quadratisches Gitter ab 3×3 wird erwartet.")
    corner = next((v for v in bib if len(bib[v]) == 2), None)
    if corner is None:
        raise ValueError("Keine Ecke mit zwei Nachbarn gefunden.")
    koord = {(0, 0): corner}
    used = {corner}  # gleiche Auswahlregel wie koord.values(), schneller
    placements = [Placement((0, 0), corner, degree=2)]
    for y in range(n):
        for x in range(n):
            if (x, y) == (0, 0):
                continue
            p = jpgmodemrender((x, y), koord, bib, n, used)
            koord[p.xy] = p.lamp
            used.add(p.lamp)
            placements.append(p)
    # Prüfung, dass die rekonstruierte Topologie genau dem Input entspricht.
    for (x, y), lamp in koord.items():
        actual = {koord[p] for p in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)) if p in koord}
        if actual != set(bib[lamp]):
            raise ValueError(f"Gitterprüfung fehlgeschlagen: ID {lamp} bei {(x,y)}.")
    return n, koord, placements


# ---------------------------------------------------------------------------
# 2. Originale geometrische Transformationen
# ---------------------------------------------------------------------------


def translate(koord, s1):
    kord1 = next(kord for kord, val in koord.items() if val == 1)
    translx = s1[0] - kord1[0]
    transly = s1[1] - kord1[1]
    koordt = {}
    for kord in koord:
        xnew = kord[0] + translx
        ynew = kord[1] + transly
        koordt[(xnew, ynew)] = koord[kord]
    return koordt, (translx, transly)


def flip90(koord, s1):
    koordf = {}
    for kord in koord:
        diffx = s1[0] - kord[0]
        diffy = s1[1] - kord[1]
        xnew = s1[0] - diffy
        ynew = s1[1] + diffx
        koordf[(xnew, ynew)] = koord[kord]
    return koordf


def mirrorx(koord, x1):
    koordm = {}
    for kord in koord:
        xnew = kord[0] - 2 * (kord[0] - x1)
        ynew = kord[1]
        koordm[(xnew, ynew)] = koord[kord]
    return koordm


def check(koord, targets):
    actual = {val: kord for kord, val in koord.items() if val in targets}
    return all(actual.get(val) == xy for val, xy in targets.items())


@dataclass
class Phase:
    kind: str
    title: str
    seconds: float
    before: dict = None
    after: dict = None
    attempt: int = 0
    angle: int = 0
    mirrored: bool = False
    passed: bool = False
    motion: str = ""


class Solution:
    def __init__(self, lines, targets, final_id):
        self.pairs, self.bib = parse(lines)
        self.n, self.koord, self.placements = reconstruct(self.bib)
        self.total = len(self.bib)
        self.targets = targets
        self.final_id = final_id
        self.center = (self.n // 2, self.n // 2)
        self.answer1 = self.koord[self.center]
        self.original_by_id = {val: xy for xy, val in self.koord.items()}
        if not set(targets) | {final_id} <= set(self.bib):
            raise ValueError("Eine der Referenz- oder Ziel-IDs fehlt im Input.")
        self.translated, self.delta = translate(self.koord, targets[1])
        self.phases = [
            Phase("graph", "01  /  Verknäuelte Verbindungen", 4.5),
            Phase("degrees", "02  /  Ecken, Rand und Innenraum", 4.0),
            Phase("corner", "03  /  Eine Ecke als Ursprung", 3.0),
            Phase("build", "04  /  Gitter zeilenweise rekonstruieren", 21.0 if self.total > 100 else max(6.0, self.total * 0.75)),
            Phase("center", "05  /  Part One: Mittelpunkt", 5.0),
            Phase("translate", "06  /  ID 1 an den Anker verschieben", 3.2, self.koord, self.translated, motion="translate"),
        ]
        self.attempts = []
        self.final = None
        self._orient()
        self.answer2 = next(xy for xy, val in self.final.items() if val == final_id)
        self.phases.append(Phase("final", "08  /  Part Two: Zielkoordinate", 7.0, after=self.final))
        self.starts = [0.0]
        for phase in self.phases:
            self.starts.append(self.starts[-1] + phase.seconds)
        self.duration = self.starts[-1]
        # Fester Maßstab während Part Two, einschließlich aller gezeigten Lagen.
        self.translation_bounds = self.bounds(list(self.koord) + list(self.translated) + list(targets.values()), pad=2)
        points = list(self.translated) + list(targets.values())
        for p in self.phases:
            if p.kind != "translate":
                if p.before:
                    points.extend(p.before)
                if p.after:
                    points.extend(p.after)
        # Die Rotation läuft entlang eines Kreisbogens. Radiusreserve verhindert
        # Abschneiden der Ecken mitten in einer Drehung.
        ax, ay = targets[1]
        radius = max(math.hypot(x-ax, y-ay) for x, y in self.translated)
        points.extend([(ax-radius, ay-radius), (ax+radius, ay+radius)])
        self.world_bounds = self.bounds(points, pad=2 if self.n > 10 else 1.0)
        self.local_bounds = self.bounds(self.koord, pad=0.8 if self.n <= 10 else 1.5)
        self.sample_graph()

    @staticmethod
    def bounds(points, pad=1):
        xs, ys = zip(*points)
        return min(xs)-pad, max(xs)+pad, min(ys)-pad, max(ys)+pad

    def _trial(self, koord, angle, mirrored):
        passed = check(koord, self.targets)
        self.attempts.append((angle, mirrored, passed))
        self.phases.append(Phase("check", "07  /  Orientierung prüfen", 3.0, after=koord,
                                 attempt=len(self.attempts), angle=angle, mirrored=mirrored, passed=passed))
        if passed:
            self.final = koord
        return passed

    def _orient(self):
        # Identisch zur Suchreihenfolge von jumparound(), mit sichtbarer
        # Rücknahme der temporären Spiegelung und ohne redundanten 9. Test.
        koord = self.translated
        if self._trial(koord, 0, False):
            return
        for i in range(4):
            angle = i * 90
            koordm = mirrorx(koord, self.targets[1][0])
            self.phases.append(Phase("motion", "07  /  An der vertikalen Achse spiegeln", 1.6,
                                     koord, koordm, motion="mirror"))
            if self._trial(koordm, angle, True):
                return
            if i == 3:
                break
            self.phases.append(Phase("motion", "07  /  Spiegelung verwerfen", 0.95,
                                     koordm, koord, motion="restore"))
            koordf = flip90(koord, self.targets[1])
            self.phases.append(Phase("motion", "07  /  Um 90° im Uhrzeigersinn drehen", 1.8,
                                     koord, koordf, motion="rotate"))
            koord = koordf
            if self._trial(koord, angle+90, False):
                return
        raise ValueError("Keine der acht Orientierungen erfüllt alle Referenzkoordinaten.")

    def sample_graph(self):
        rng = random.Random(2026)
        all_edges = [(u, v) for u, vs in self.bib.items() for v in vs if u < v]
        # Bei großen Inputs repräsentativer Ausschnitt; keine künstlichen Kanten.
        self.graph_edges = all_edges if len(all_edges) <= 165 else rng.sample(all_edges, 165)
        nodes = sorted({v for pair in self.graph_edges for v in pair})
        self.graph_nodes = {v: (rng.uniform(.06, .94), rng.uniform(.07, .93)) for v in nodes}


# ---------------------------------------------------------------------------
# 3. Visualisierung: Zeitachse, Darstellung und interaktive Steuerung
# ---------------------------------------------------------------------------


def ease(p):
    p = max(0.0, min(1.0, p))
    return p*p*(3-2*p)


class Visualizer:
    def __init__(self, root, solution, demo=False):
        self.root, self.s, self.demo = root, solution, demo
        self.t = 0.0
        self.playing = True
        self.speed = tk.StringVar(value="1×")
        self.last = time.monotonic()
        self.scrubbing = False
        self.timeline_internal = False
        self.root.title("Advent of Code 2026 · Day 06 — Obscured Airfield")
        self.root.configure(bg=BG)
        self.root.geometry("1320x820")
        self.root.minsize(1000, 730)
        self.make_ui()
        self.root.bind("<space>", lambda e: self.toggle())
        self.root.bind("<Left>", lambda e: self.jump(-1))
        self.root.bind("<Right>", lambda e: self.jump(1))
        self.root.bind("<Home>", lambda e: self.restart())
        self.root.after(70, self.tick)

    def make_ui(self):
        root = self.root
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TButton", background="#24364b", foreground=TEXT, borderwidth=0,
                        padding=(12, 8), font=("Segoe UI", 10))
        style.map("TButton", background=[("active", "#39536d"), ("pressed", "#1c2a3a")])
        style.configure("TCombobox", fieldbackground=PANEL, background=PANEL, foreground=TEXT,
                        arrowcolor=TEXT, padding=4)
        style.map("TCombobox", fieldbackground=[("readonly", PANEL)], foreground=[("readonly", TEXT)])
        style.configure("Horizontal.TScale", background=BG, troughcolor=LINE)
        header = tk.Frame(root, bg=BG)
        header.pack(fill="x", padx=24, pady=(18, 12))
        tk.Label(header, text="ADVENT OF CODE 2026   /   DAY 06", font=("Segoe UI", 10, "bold"),
                 fg=ACCENT, bg=BG).pack(anchor="w")
        tk.Label(header, text="Obscured Airfield", font=("Segoe UI", 25, "bold"), fg=TEXT, bg=BG).pack(anchor="w")
        tk.Label(header, text=f"{self.s.total:,} Lampen  ·  {len(self.s.pairs):,} Verbindungen  ·  {self.s.n} × {self.s.n} Gitter"
                            + ("   ·   DEMO" if self.demo else "   ·   ORIGINALINPUT"),
                 font=("Segoe UI", 11), fg=MUTED, bg=BG).pack(anchor="w")
        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True, padx=24)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(body, bg=PLOT, highlightthickness=1, highlightbackground=LINE)
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        self.sidebar = tk.Frame(body, bg=PANEL, width=350, highlightthickness=1, highlightbackground=LINE)
        self.sidebar.grid(row=0, column=1, sticky="ns")
        self.sidebar.grid_propagate(False)
        self.side = tk.Canvas(self.sidebar, bg=PANEL, highlightthickness=0)
        self.side.pack(fill="both", expand=True)
        # Das Seitenpanel verwendet Canvas-Text: ein konsistentes Layout ohne
        # dynamische Höhenänderungen beim Wechsel von Erklärungen.
        controls = tk.Frame(root, bg=BG)
        controls.pack(fill="x", padx=24, pady=(12, 8))
        self.time_label = tk.Label(controls, text="", fg=MUTED, bg=BG, font=("Consolas", 10), width=15)
        self.time_label.pack(side="right")
        self.timeline = ttk.Scale(controls, from_=0, to=self.s.duration, command=self.seek)
        self.timeline.pack(side="left", fill="x", expand=True, padx=(0, 12))
        self.timeline.bind("<ButtonPress-1>", self.begin_scrub)
        self.timeline.bind("<ButtonRelease-1>", self.end_scrub)
        footer = tk.Frame(root, bg=BG)
        footer.pack(fill="x", padx=24, pady=(0, 18))
        ttk.Button(footer, text="Neustart", command=self.restart).pack(side="left", padx=(0, 8))
        ttk.Button(footer, text="◀ Phase", command=lambda: self.jump(-1)).pack(side="left", padx=(0, 8))
        self.play_button = ttk.Button(footer, text="Pause", command=self.toggle)
        self.play_button.pack(side="left", padx=(0, 8))
        ttk.Button(footer, text="Phase ▶", command=lambda: self.jump(1)).pack(side="left", padx=(0, 18))
        tk.Label(footer, text="Tempo", font=("Segoe UI", 10), fg=MUTED, bg=BG).pack(side="left", padx=(0, 6))
        combo = ttk.Combobox(footer, textvariable=self.speed, values=("0.25×", "0.5×", "1×", "2×", "4×", "8×"),
                             width=6, state="readonly")
        combo.pack(side="left")
        tk.Label(footer, text="Leertaste: Pause  ·  ← / →: Phasen", fg=MUTED, bg=BG,
                 font=("Segoe UI", 10)).pack(side="right")
        self.canvas.bind("<Configure>", lambda e: self.render())
        self.side.bind("<Configure>", lambda e: self.render())

    def phase_index(self):
        return min(len(self.s.phases)-1, bisect.bisect_right(self.s.starts, self.t)-1)

    def toggle(self):
        if self.t >= self.s.duration:
            self.t = 0.0
            self.playing = True
        else:
            self.playing = not self.playing
        self.last = time.monotonic()
        self.play_button.configure(text="Pause" if self.playing else "Weiter")

    def restart(self):
        self.t = 0.0
        self.playing = True
        self.last = time.monotonic()
        self.play_button.configure(text="Pause")
        self.render()

    def jump(self, delta):
        i = max(0, min(len(self.s.phases)-1, self.phase_index()+delta))
        self.t = self.s.starts[i] + 0.0001
        self.last = time.monotonic()
        self.render()

    def seek(self, value):
        if self.timeline_internal:
            return
        self.t = max(0, min(self.s.duration, float(value)))
        self.last = time.monotonic()
        self.render()

    def begin_scrub(self, event):
        self.scrubbing = True

    def end_scrub(self, event):
        self.scrubbing = False
        self.last = time.monotonic()

    def tick(self):
        now = time.monotonic()
        dt = min(now-self.last, 0.25)
        self.last = now
        if self.playing and not self.scrubbing:
            self.t = min(self.s.duration, self.t + dt*float(self.speed.get().replace("×", "")))
            if self.t >= self.s.duration:
                self.playing = False
                self.play_button.configure(text="Erneut abspielen")
            self.render()
        self.root.after(45, self.tick)

    def project(self, bounds):
        xmin, xmax, ymin, ymax = bounds
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.rect = (42, 42, w-34, h-49)
        l, top, r, b = self.rect
        scale = max(.01, min((r-l)/(xmax-xmin), (b-top)/(ymax-ymin)))
        cx, cy = (l+r)/2, (top+b)/2
        wx, wy = (xmin+xmax)/2, (ymin+ymax)/2
        self.scale = scale
        return lambda p: (cx+(p[0]-wx)*scale, cy-(p[1]-wy)*scale)

    def line(self, a, b, color=LINE, width=1, dash=None):
        self.canvas.create_line(*a, *b, fill=color, width=width, dash=dash)

    def dot(self, p, color, r=3, outline="", width=1):
        x, y = p
        self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=color, outline=outline, width=width)

    def label(self, p, text, color=TEXT, size=10, anchor="center", bold=False):
        self.canvas.create_text(*p, text=text, fill=color, anchor=anchor,
                                font=("Segoe UI", size, "bold" if bold else "normal"))

    def axis(self, proj, bounds):
        xmin, xmax, ymin, ymax = bounds
        step = 1 if self.s.n <= 10 else (5 if max(xmax-xmin, ymax-ymin) < 70 else 10)
        for x in range(math.ceil(xmin/step)*step, math.floor(xmax)+1, step):
            a, b = proj((x, ymin)), proj((x, ymax))
            self.line(a, b, GRID if x else "#52677e", 1, (2, 5) if x else None)
            self.label((a[0], a[1]+13), str(x), MUTED, 8)
        for y in range(math.ceil(ymin/step)*step, math.floor(ymax)+1, step):
            a, b = proj((xmin, y)), proj((xmax, y))
            self.line(a, b, GRID if y else "#52677e", 1, (2, 5) if y else None)
            self.label((a[0]-7, a[1]), str(y), MUTED, 8, "e")
        self.label((self.canvas.winfo_width()-16, self.canvas.winfo_height()-16), "x →   y ↑", MUTED, 9, "se")

    def degree_color(self, v):
        return {2: CORNER, 3: EDGE, 4: INNER}.get(len(self.s.bib[v]), INNER)

    def graph(self, colored):
        c, s = self.canvas, self.s
        w, h = c.winfo_width(), c.winfo_height()
        pos = {v: (30+x*(w-60), 38+y*(h-85)) for v, (x, y) in s.graph_nodes.items()}
        for u, v in s.graph_edges:
            self.line(pos[u], pos[v], "#37495d" if colored else "#3b4c60")
        r = 8 if len(pos) < 20 else 3.3
        for v, p in pos.items():
            self.dot(p, self.degree_color(v) if colored else EDGE, r)
            if len(pos) < 25:
                self.label((p[0]+12, p[1]-11), str(v), TEXT, 10, "w")
        title = "Topologischer Ausschnitt" if len(s.graph_edges) < len(s.pairs) else "Verbindungsgraph"
        self.label((16, 16), title+" · Positionen noch unbekannt", MUTED, 10, "nw")
        self.label((16, h-16), f"Gezeigt: {len(pos)} Lampen / {len(s.graph_edges)} echte Kanten", MUTED, 9, "sw")

    def build_count(self, progress):
        # Erste Schritte bewusst langsam, dann die übrigen Zeilen beschleunigt.
        n = self.s.total
        if n <= 100:
            return max(1, min(n, 1+int(progress*n)))
        first = min(7, n)
        if progress < .24:
            return min(first, 1+int(progress/.24*first))
        return min(n, first+int((progress-.24)/.76*(n-first))+1)

    def grid_build(self, count, center=False, corner=False):
        s = self.s
        proj = self.project(s.local_bounds)
        self.axis(proj, s.local_bounds)
        n = s.n
        # Gitterlinien als zusammenhängende Segmente, nicht N einzelne Kanten.
        full, partial = divmod(count, n)
        for y in range(full):
            self.line(proj((0, y)), proj((n-1, y)), "#435e75", 1)
        if partial > 1:
            self.line(proj((0, full)), proj((partial-1, full)), "#435e75", 1)
        for x in range(n):
            ymax = full-1+(1 if x < partial else 0)
            if ymax > 0:
                self.line(proj((x, 0)), proj((x, ymax)), "#435e75", 1)
        radius = max(1.25, min(4.5, self.scale*.19))
        for placement in s.placements[:count]:
            self.dot(proj(placement.xy), self.degree_color(placement.lamp), radius)
            if self.scale > 33:
                self.label((proj(placement.xy)[0], proj(placement.xy)[1]-12), str(placement.lamp), TEXT, 10)
        if count:
            p = s.placements[count-1]
            for parent in p.parents:
                a = proj(s.original_by_id[parent]); b = proj(p.xy)
                self.line(a, b, ACCENT, 3)
                self.dot(a, PLOT, max(6, radius+2), ACCENT, 2)
            if not center:
                q = proj(p.xy)
                self.dot(q, GOOD, max(5, radius+2), BG, 1)
                self.callout(q, f"ID {p.lamp} · {p.xy}", GOOD)
        if center:
            x, y = s.center
            self.line(proj((x, 0)), proj((x, n-1)), ACCENT, 2, (4, 4))
            self.line(proj((0, y)), proj((n-1, y)), ACCENT, 2, (4, 4))
            p = proj(s.center)
            self.dot(p, FINAL, 8, TEXT, 2)
            self.callout(p, f"Mitte · ID {s.answer1}", FINAL)
        self.label((16, 15), "Rekonstruktion · x nach rechts, y nach oben", MUTED, 10, "nw")

    def callout(self, p, text, color, offset=(13, -17)):
        c = self.canvas
        x, y = p[0]+offset[0], p[1]+offset[1]
        anchor = "w"
        if x + len(text)*7 > c.winfo_width()-10:
            x, anchor = p[0]-13, "e"
        y = max(20, min(c.winfo_height()-25, y))
        t = c.create_text(x, y, text=text, anchor=anchor, font=("Segoe UI", 10, "bold"), fill=color)
        # Bei eng beieinanderliegenden Referenzen alternative Labelpositionen.
        options = [(x, y, anchor), (p[0]-13, p[1]-20, "e"),
                   (p[0]+13, p[1]+24, "w"), (p[0]-13, p[1]+24, "e"),
                   (p[0]+13, p[1]-44, "w"), (p[0]-13, p[1]+46, "e")]
        for tx, ty, anch in options:
            c.coords(t, tx, ty)
            c.itemconfigure(t, anchor=anch)
            box = c.bbox(t)
            if box[0] < 8 or box[2] > c.winfo_width()-8 or box[1] < 8 or box[3] > c.winfo_height()-8:
                continue
            if not any(box[0] < b[2]+10 and box[2]+10 > b[0] and box[1] < b[3]+7 and box[3]+7 > b[1] for b in self.callout_boxes):
                break
        self.callout_boxes.append(box)
        rect = c.create_rectangle(box[0]-5, box[1]-3, box[2]+5, box[3]+3, fill=BG, outline=LINE)
        c.tag_lower(rect, t)

    def transform_plot(self, phase, progress):
        s = self.s
        p = ease(progress)
        bounds = s.translation_bounds if phase.kind == "translate" else s.world_bounds
        proj = self.project(bounds)
        self.axis(proj, bounds)
        anchor = s.targets[1]
        ax, ay = anchor
        before = phase.before if phase.before is not None else phase.after
        # Positionsfunktion für alle Punkte; Spiegelung als horizontale
        # Projektion (Zwischenframes sind ausdrücklich keine gültigen Gitter).
        def move(xy):
            x, y = xy
            if phase.motion == "translate":
                return x+s.delta[0]*p, y+s.delta[1]*p
            if phase.motion in ("mirror", "restore"):
                return ax+(x-ax)*(1-2*p), y
            if phase.motion == "rotate":
                a = -math.pi/2*p
                dx, dy = x-ax, y-ay
                return ax+dx*math.cos(a)-dy*math.sin(a), ay+dx*math.sin(a)+dy*math.cos(a)
            return xy
        # Rekonstruktionskoordinaten dienen als stabile Indizes der Gitterlinien.
        pos_by_id = {v: xy for xy, v in before.items()}
        def at(x, y):
            return proj(move(pos_by_id[s.koord[(x, y)]]))
        n = s.n
        for i in range(n):
            self.line(at(0, i), at(n-1, i), "#4a667e", 1)
            self.line(at(i, 0), at(i, n-1), "#4a667e", 1)
        # Bei kleinen Abständen sind die Linienkreuzungen bereits die Lampen.
        if self.scale >= 5 or s.total <= 100:
            r = max(1.1, min(3.5, self.scale*.17))
            for xy, v in before.items():
                self.dot(proj(move(xy)), self.degree_color(v), r)
        if phase.motion in ("mirror", "restore"):
            self.line(proj((ax, bounds[2])), proj((ax, bounds[3])), CORNER, 2, (5, 5))
        if phase.motion == "rotate":
            self.dot(proj(anchor), "", 17, CORNER, 2)
        # Sollpositionen als offene Zielkreise. Istpositionen gefüllt.
        for v, target in s.targets.items():
            q = proj(target)
            self.dot(q, "", 10, REF_COLORS[v], 2)
            self.line((q[0]-13, q[1]), (q[0]+13, q[1]), REF_COLORS[v], 1)
            self.line((q[0], q[1]-13), (q[0], q[1]+13), REF_COLORS[v], 1)
            if math.dist(move(pos_by_id[v]), target) > .05:
                self.callout(q, f"Soll {v}", REF_COLORS[v], (13, 16 if v != 2 else -16))
        for v in s.targets:
            xy = move(pos_by_id[v]); q = proj(xy)
            dest = proj(s.targets[v])
            if math.dist(xy, s.targets[v]) > .05:
                self.line(q, dest, REF_COLORS[v], 1, (3, 5))
            self.dot(q, REF_COLORS[v], 6, BG, 1)
            matched = math.dist(xy, s.targets[v]) <= .05
            self.callout(q, f"ID {v}" + (" ✓" if matched else ""), REF_COLORS[v], (13, -18 if v != 2 else 18))
        if phase.kind == "final":
            q = proj(s.answer2)
            self.dot(q, FINAL, 8, TEXT, 2)
            self.callout(q, f"ID {s.final_id} · {s.answer2}", FINAL, (13, -28))
        self.label((16, 15), "Kartesisches Koordinatensystem · " + ("Translationsansicht" if phase.kind == "translate" else "Fester Maßstab der Orientierungstests"), MUTED, 10, "nw")

    def side_text(self, phase, progress, count):
        c, s = self.side, self.s
        c.delete("all")
        w, h = max(320, c.winfo_width()), c.winfo_height()
        x, y = 18, 18
        def txt(value, size=11, color=TEXT, bold=False, gap=8):
            nonlocal y
            item = c.create_text(x, y, anchor="nw", text=value, width=w-36,
                                 fill=color, font=("Segoe UI", size, "bold" if bold else "normal"))
            y = c.bbox(item)[3] + gap
        def rule():
            nonlocal y
            c.create_line(x, y+1, w-18, y+1, fill=LINE)
            y += 14
        txt(phase.title, 15, ACCENT, True, 12)
        if phase.kind in ("graph", "degrees"):
            txt("PART ONE", 10, MUTED, True)
            txt("Der Input beschreibt ungerichtete Verbindungen. Die Nachbarschaftsliste bib speichert jede Kante in beide Richtungen.")
            rule()
            for d, name, color in [(2, "Ecken", CORNER), (3, "Randlampen", EDGE), (4, "Innenlampen", INNER)]:
                number = sum(len(v)==d for v in s.bib.values())
                txt(f"●  {name}: {number:,}   ·   {d} Nachbarn", 11, color, True)
            txt("Die Positionen im Graphen links sind zunächst beliebig. Nur die Verbindungen sind bekannt.", 10, MUTED)
            if phase.kind == "degrees":
                txt("Die Anzahl der Nachbarn verrät, welche Lampen am Rand liegen.", 11, TEXT)
        elif phase.kind in ("corner", "build", "center"):
            txt("PART ONE", 10, MUTED, True)
            txt(f"{count:,} / {s.total:,} Lampen platziert", 16, TEXT, True)
            c.create_rectangle(x, y, w-18, y+7, fill=LINE, outline="")
            c.create_rectangle(x, y, x+(w-36)*count/s.total, y+7, fill=ACCENT, outline="")
            y += 19
            if phase.kind == "corner":
                txt(f"ID {s.placements[0].lamp} hat zwei Nachbarn. Sie wird als beliebige Ecke auf (0, 0) gesetzt.")
                txt("Die Orientierung spielt für den Mittelpunkt noch keine Rolle.", 10, MUTED)
            elif phase.kind == "center":
                txt(f"Seitenlänge = √{s.total} = {s.n}")
                txt(f"Mittelpunkt: {s.center}")
                rule()
                txt(f"ID {s.answer1}", 27, FINAL, True)
                txt("Das Gitter ist vollständig rekonstruiert. Die Mitte bleibt bei jeder Drehung oder Spiegelung dieselbe Lampe.")
            else:
                p = s.placements[count-1]
                txt(f"Aktuell: {p.xy} → ID {p.lamp}", 12, GOOD, True)
                if len(p.parents) == 1:
                    txt(f"Nachbar: ID {p.parents[0]}")
                    txt(f"Regel: Noch nicht belegt und {p.degree} Verbindungen.")
                elif len(p.parents) == 2:
                    txt(f"Links: ID {p.parents[0]}  ·  vorherige Zeile: ID {p.parents[1]}")
                    txt("Regel: Gemeinsamer Nachbar, der noch nicht zugeordnet wurde.")
                else:
                    txt("Start an der gewählten Ecke.")
                if p.candidates:
                    txt("Kandidaten: " + ", ".join(map(str, p.candidates)), 10, MUTED)
                rule()
                for label, color, dx in [("● Ecke", CORNER, 0), ("● Rand", EDGE, 86), ("● Innen", INNER, 172)]:
                    c.create_text(x+dx, y, text=label, anchor="nw", fill=color, font=("Segoe UI", 10))
                y += 24
                txt("Grün: zuletzt platzierte Lampe. Türkis: für die Auswahl verwendete Verbindungen.", 10, MUTED)
        else:
            txt("PART TWO", 10, MUTED, True)
            if phase.kind == "translate":
                txt(f"ID 1: {s.original_by_id[1]} → {s.targets[1]}", 12, CORNER, True)
                txt(f"Translation: Δx = {s.delta[0]:+d}, Δy = {s.delta[1]:+d}")
                txt("Alle Lampen werden um denselben Vektor verschoben. ID 1 bleibt bei jeder weiteren Transformation fest.")
            elif phase.kind == "motion":
                if phase.motion == "rotate":
                    txt("Rotation im Uhrzeigersinn", 12, TEXT, True)
                    txt("Relativ zum Anker: (dx, dy) → (dy, −dx). Anschließend wieder zum Anker addieren.")
                elif phase.motion == "restore":
                    txt("Die gespiegelte Kopie passte nicht. Das unveränderte Gitter wird wieder als Ausgangspunkt angezeigt.")
                else:
                    txt(f"Spiegelachse x = {s.targets[1][0]}", 12, CORNER, True)
                    txt("x' = x − 2(x − x₁)\ny' = y")
                    txt("Die Animation zeigt die Spiegelung als Projektion. Nur Anfang und Ende sind gültige Gitter.", 10, MUTED)
            elif phase.kind == "check":
                txt(f"Versuch {phase.attempt} / 8", 15, TEXT, True)
                txt(f"{phase.angle}° im Uhrzeigersinn" + (" + Spiegelung" if phase.mirrored else " · ungespiegelt"), 11)
                rule()
                inv = {v: xy for xy, v in phase.after.items() if v in s.targets}
                for v, target in s.targets.items():
                    ok = inv[v] == target
                    txt(f"ID {v}   {'OK' if ok else 'NICHT PASSEND'}", 10, GOOD if ok else BAD, True, 3)
                    txt(f"Ist {inv[v]}  /  Soll {target}", 10, TEXT, False, 8)
                txt("Alle Referenzen passen." if phase.passed else "Mindestens eine Referenz stimmt nicht.", 11, GOOD if phase.passed else BAD, True)
            elif phase.kind == "final":
                txt(f"ID {s.final_id}", 13, FINAL, True)
                txt(f"{s.answer2[0]}, {s.answer2[1]}", 31, FINAL, True)
                txt("Alle drei Referenzlampen stimmen mit ihren Sollkoordinaten überein.")
                rule()
                txt(f"Part One     {s.answer1}", 12, GOOD, True)
                txt(f"Part Two     {s.answer2[0]},{s.answer2[1]}", 12, GOOD, True)
                txt(f"Orientierung nach {len(s.attempts)} von maximal 8 Versuchen gefunden.", 10, MUTED)
            # Kleine Übersicht der bereits wirklich ausgeführten Tests.
            if phase.kind in ("check", "final"):
                rule()
                txt("GETESTETE ORIENTIERUNGEN", 9, MUTED, True, 6)
                trials = s.attempts[:phase.attempt] if phase.kind == "check" else s.attempts
                lookup = {(a, m): ok for a, m, ok in trials}
                c.create_text(x+108, y, text="Original", fill=MUTED, anchor="n", font=("Segoe UI", 9))
                c.create_text(x+225, y, text="Gespiegelt", fill=MUTED, anchor="n", font=("Segoe UI", 9))
                y += 20
                for a in range(0, 360, 90):
                    c.create_text(x, y+8, text=f"{a}°", fill=TEXT, anchor="w", font=("Segoe UI", 10))
                    for m, cx in [(False, x+108), (True, x+225)]:
                        status = lookup.get((a,m))
                        col = GOOD if status is True else BAD if status is False else LINE
                        c.create_rectangle(cx-45, y, cx+45, y+18, fill=col if status is not None else PLOT, outline=LINE)
                        c.create_text(cx, y+9, text="OK" if status is True else "×" if status is False else "–",
                                      fill=BG if status is not None else MUTED, font=("Segoe UI", 9, "bold"))
                    y += 23

    def render(self):
        if self.canvas.winfo_width() < 100 or self.canvas.winfo_height() < 100:
            return
        i = self.phase_index()
        phase = self.s.phases[i]
        progress = max(0.0, min(1.0, (self.t-self.s.starts[i])/phase.seconds))
        self.canvas.delete("all")
        self.callout_boxes = []
        count = 0
        if phase.kind in ("graph", "degrees"):
            self.graph(phase.kind == "degrees")
        elif phase.kind in ("corner", "build", "center"):
            count = 1 if phase.kind == "corner" else self.s.total if phase.kind == "center" else self.build_count(progress)
            self.grid_build(count, phase.kind == "center", phase.kind == "corner")
        else:
            self.transform_plot(phase, progress)
        self.side_text(phase, progress, count)
        self.timeline_internal = True
        self.timeline.set(self.t)
        self.timeline_internal = False
        self.time_label.configure(text=f"{self.t:05.1f} / {self.s.duration:.1f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", type=Path, default=Path(__file__).resolve().parent / "input" / "06.txt")
    parser.add_argument("--demo", action="store_true", help="Beispiel aus der Aufgabenstellung statt Originalinput")
    parser.add_argument("--headless", action="store_true", help="Nur Lösung berechnen und ausgeben, ohne GUI")
    args = parser.parse_args()
    try:
        if args.demo:
            solution = Solution(DEMO.splitlines(), DEMO_TARGETS, 7)
        else:
            lines = args.input.read_text(encoding="utf-8-sig").splitlines()
            solution = Solution(lines, TARGETS, 2026)
    except (OSError, ValueError, StopIteration, KeyError) as e:
        print(f"Fehler: {e}", file=sys.stderr)
        if isinstance(e, FileNotFoundError):
            print("Lege 06_vis.py neben 06.py oder starte mit --demo.", file=sys.stderr)
        return 1
    print(f"Aufgabe 1: {solution.answer1}")
    print(f"Aufgabe 2: {solution.answer2[0]},{solution.answer2[1]}")
    if args.headless:
        return 0
    root = tk.Tk()
    Visualizer(root, solution, demo=args.demo)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
