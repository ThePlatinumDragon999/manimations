import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from AnimationHelpers.frame_time import FrameTime

from manim import *
import numpy as np

# Parameters
K = 1.79
k = 0.990
t0 = 2026.87

y_max = 5

t_max = t0 - (k / y_max)**(1 / k)

class FunctionGraph(Scene):
    def construct(self):
        axes = Axes(
            x_range=[2000, 2030, 5],
            y_range=[0, y_max, 1],
            x_length=6,
            y_length=6,
            axis_config={
                "include_ticks": False,
                "include_numbers": False,
            },
            tips=False
        )

        graph = always_redraw(
            lambda: axes.plot(
                lambda t: 0.25 + K / (t0 - t)**k,
                x_range=[2000, t_max - 0.18],
                color="#B00B69",
                stroke_width = 10,
                use_smoothing=False
            )
        )

        # Track the x-coordinate
        x_tracker = ValueTracker(2005)

        horizontal_opacity_tracker = ValueTracker(0)

        # Vertical line
        vertical_line = always_redraw(
            lambda: Line(
                axes.c2p(x_tracker.get_value(), 0),
                axes.c2p(
                    x_tracker.get_value(),
                    0.25 + K / (t0 - x_tracker.get_value())**k
                ),
                color="#9ab5ff",
                stroke_width=5
            )
        ).set_z_index(-1)

        # Horizontal line
        horizontal_line = always_redraw(
            lambda: Line(
                axes.c2p(2000, 
                    0.25 + K / (t0 - x_tracker.get_value())**k),
                axes.c2p(x_tracker.get_value(), 
                    0.25 + K / (t0 - x_tracker.get_value())**k),
                color="#87ff78",
                stroke_width=5,
                stroke_opacity=horizontal_opacity_tracker.get_value()
            )
        ).set_z_index(-1)

        self.wait(FrameTime.duration(6, 21))

        self.add(axes)
        self.add(horizontal_line)

        # Create the axes
        self.play(Create(graph), run_time=2, rate_func=rate_functions.ease_in_out_quad)

        self.wait(FrameTime.duration(*FrameTime.subtract(8, 21, 11, 11)))

        # This happens at 11:11
        self.play(FadeIn(vertical_line))


        # Next transitions need to go from 11:11 to 14 seconds (2 seconds and 13 frames)

        self.play(
            x_tracker.animate.set_value(2018),
            run_time = FrameTime.duration(1, 13),
        )

        # This needs to happen at 14 seconds exactly.
        self.play(
            horizontal_opacity_tracker.animate.set_value(1)
        )

        self.play(
            x_tracker.animate.set_value(2026),
            run_time = 2,
        )

        self.wait(2)