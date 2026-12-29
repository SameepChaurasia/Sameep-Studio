"""Manim scenes for maths a chart template cannot show: many paths at once, distributions, areas under curves.

  python tools/manim/manim_scene.py <Scene> <params.json> <out.mp4> [--portrait]

Text uses Text/DecimalNumber only (no LaTeX needed). Colours follow the channel theme in params["theme"]: night | slate | saffron.
Every scene lasts exactly params["seconds"], and each step starts at its time in params["at"], so it can follow word times.
"""
import json
import os
from pathlib import Path

import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Axes, Create, FadeIn, Line, Rectangle, Scene, Text, VGroup, VMobject, config, linear

PARAMS = json.loads(Path(os.environ['STUDIO_SCENE_PARAMS']).read_text(encoding='utf-8')) if os.environ.get('STUDIO_SCENE_PARAMS') else {}
THEMES = {
    'night': dict(bg='#0B1426', text='#F8FAFC', muted='#94A3B8', gain='#10B981', loss='#EF4444', key='#FBBF24', cool='#38BDF8'),
    'slate': dict(bg='#0B0E14', text='#F5F1E6', muted='#A3A8B1', gain='#2E8B57', loss='#C0392B', key='#F2D27A', cool='#5B84B1'),
    'saffron': dict(bg='#2A170C', text='#FFF3DC', muted='#D2B48C', gain='#9CC27F', loss='#D9664E', key='#FFC865', cool='#4F8FA8'),
}
C = THEMES[PARAMS.get('theme', 'night')]
config.background_color = C['bg']
PORTRAIT = config.pixel_height > config.pixel_width
if PORTRAIT:
    config.frame_width, config.frame_height = 8.0, 8.0 * config.pixel_height / config.pixel_width
BAND = UP * 1.3 if PORTRAIT else DOWN * 0.35   # portrait: the picture sits between the headline and the caption band


class TimedScene(Scene):
    """Scene whose steps start at absolute seconds and which ends at params['seconds']."""

    def at(self, name, default):
        target = PARAMS.get('at', {}).get(name, default)
        if target - self.renderer.time > 1 / config.frame_rate:
            self.wait(target - self.renderer.time)

    def finish(self, default):
        rest = PARAMS.get('seconds', default) - self.renderer.time
        if rest > 1 / config.frame_rate:
            self.wait(rest)

    @staticmethod
    def label(text, size=36, color=None, weight='BOLD'):
        return Text(text, font='Inter', font_size=size, color=color or C['text'], weight=weight)


class CoinFlipTraders(TimedScene):
    """N traders with no skill at all: every trade is a fair coin flip. Their paths spread out, and the last day forms a bell.
    params: traders 60, trades 100, seed 7, title, cost (share of one stake lost per trade, 0 = none), at {paths, bell, cost}"""

    def construct(self):
        n, steps, rng = PARAMS.get('traders', 60), PARAMS.get('trades', 100), np.random.default_rng(PARAMS.get('seed', 7))
        flips = rng.choice([-1.0, 1.0], size=(n, steps))
        fair = np.concatenate([np.zeros((n, 1)), flips.cumsum(axis=1)], axis=1)
        paid = fair - PARAMS.get('cost', 0) * np.arange(steps + 1)
        reach = float(max(np.abs(fair).max(), np.abs(paid).max())) * 1.08
        width, height = (5.0, 6.6) if PORTRAIT else (8.6, 4.9)
        ax = Axes(x_range=[0, steps, steps], y_range=[-reach, reach, reach], x_length=width, y_length=height, tips=False,
                  axis_config=dict(color=C['muted'], stroke_width=2, include_ticks=False)).shift(BAND + LEFT * (0.45 if PORTRAIT else 1.6))
        title = self.label(PARAMS.get('title', f'{n} traders, {steps} coin flips each'), 30 if PORTRAIT else 40).next_to(ax, UP, buff=0.35)
        start = self.label('start', 22, C['muted'], 'NORMAL').next_to(ax.c2p(0, 0), LEFT, buff=0.12)
        self.add(title, ax, start)

        def curves(paths):
            group = VGroup()
            for row in paths:
                line = VMobject(stroke_width=2.4, stroke_opacity=0.62, color=C['gain'] if row[-1] > 0 else C['loss'] if row[-1] < 0 else C['muted'])
                line.set_points_as_corners([ax.c2p(i, v) for i, v in enumerate(row)])
                group.add(line)
            return group

        def bell(paths):
            counts, edges = np.histogram(paths[:, -1], bins=13, range=(-reach, reach))
            unit = (1.5 if PORTRAIT else 3.0) / counts.max()
            bars = VGroup()
            for c, lo, hi in zip(counts, edges, edges[1:]):
                a, b = ax.c2p(steps, lo), ax.c2p(steps, hi)
                if c:
                    bars.add(Rectangle(width=c * unit, height=(b - a)[1] * 0.86, stroke_width=0, fill_opacity=0.9, fill_color=C['gain'] if lo + hi > 0 else C['loss']).move_to((a + b) / 2 + RIGHT * (0.12 + c * unit / 2)))
            return bars

        lines, first_bell = curves(fair), bell(fair)
        self.at('paths', 0.4)
        self.play(*[Create(q) for q in lines], run_time=PARAMS.get('draw', 3.0), rate_func=linear)
        self.at('bell', self.renderer.time + 0.2)
        self.play(FadeIn(first_bell, shift=RIGHT * 0.3), run_time=0.7)
        if PARAMS.get('cost'):
            self.at('cost', self.renderer.time + 0.8)
            ahead = int((paid[:, -1] > 0).sum())
            note = self.label(PARAMS.get('cost_label', f'after costs: {ahead} of {n} ahead'), 32, C['key']).next_to(ax, DOWN, buff=0.3)
            self.play(lines.animate.become(curves(paid)), first_bell.animate.become(bell(paid)), FadeIn(note, shift=UP * 0.2), run_time=1.4)
        self.finish(8)


class CompoundArea(TimedScene):
    """Two amounts over the years: money put in (straight) and money it became (curve). The gap fills in between.
    params: principal, rate, years, title, put_in_label, grown_label, at {put_in, grown, gap}"""

    def construct(self):
        p, r, years = PARAMS.get('principal', 10000), PARAMS.get('rate', 0.12), PARAMS.get('years', 30)
        top = p * (1 + r) ** years
        ax = Axes(x_range=[0, years, 5], y_range=[0, top * 1.05, top], x_length=6 if PORTRAIT else 10, y_length=7 if PORTRAIT else 4.9, tips=False,
                  axis_config=dict(color=C['muted'], stroke_width=2)).shift(BAND)
        self.add(self.label(PARAMS.get('title', 'Money put in, money it became'), 32 if PORTRAIT else 36).next_to(ax, UP, buff=0.35), ax)
        flat = Line(ax.c2p(0, p), ax.c2p(years, p), color=C['cool'], stroke_width=6)
        curve = ax.plot(lambda x: p * (1 + r) ** x, x_range=[0, years], color=C['gain'], stroke_width=7)
        self.at('put_in', 0.4)
        self.play(Create(flat), run_time=0.9)
        self.play(FadeIn(self.label(PARAMS.get('put_in_label', 'put in'), 28, C['cool']).next_to(ax.c2p(years * 0.72, p), UP, buff=0.12)), run_time=0.5)
        self.at('grown', self.renderer.time)
        self.play(Create(curve), run_time=2.4, rate_func=linear)
        self.at('gap', self.renderer.time)
        area = ax.get_area(curve, x_range=[0, years], bounded_graph=ax.plot(lambda x: p, x_range=[0, years]), color=C['gain'], opacity=0.28)
        self.play(FadeIn(area), FadeIn(self.label(PARAMS.get('grown_label', 'growth'), 34, C['gain']).move_to(ax.c2p(years * 0.62, top * 0.5))), run_time=0.8)
        self.finish(7)
