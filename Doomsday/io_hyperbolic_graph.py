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

        self.wait()

        self.add(axes)

        self.play(Create(graph), run_time=3, rate_func=rate_functions.ease_in_quad)

        self.wait()