from manim import *
import numpy as np

# Parameters
K = 1.79
k = 0.990
t0 = 2026.87

class FunctionGraph(Scene):
    def construct(self):
        axes = Axes(
            x_range=[2000, 2030, 5],
            y_range=[0, 5, 1],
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
                lambda t: K / (t0 - t)**k,
                x_range=[2000, t0 - 0.01],
                color="#B00B69",
                stroke_width = 10,
                use_smoothing=False
            )
        )

        self.wait()

        self.add(axes)

        self.play(Create(graph), run_time=2)

        self.wait()