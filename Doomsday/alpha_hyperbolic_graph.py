from manim import *
import numpy as np

class HyperbolicGraph(Scene):
    def construct(self):
        axes = Axes(
            x_range=[0, 10, 1],
            y_range=[0, 5, 1],
            x_length=6,
            y_length=6,
            axis_config={
                "include_ticks": False,
                "include_numbers": False,
            },
            tips=False
        ).shift(LEFT * 2)

        k = ValueTracker(4)

        graph = always_redraw(
            lambda: axes.plot(
                lambda x: x** (1 / k.get_value()),
                x_range=[0.01, 10],
                color="#B00B69",
                stroke_width = 10,
                use_smoothing=False
            )
        )

        k_label = always_redraw(
            lambda: Text(
                f"k = {k.get_value():.2f}",
                font="OpenDyslexic",
                font_size=40
            ).move_to(axes.get_right() + RIGHT * 4)
        )

        self.add(axes, graph, k_label)

        k_values = [2, 4, 3]

        self.wait(5.75)

        for value in k_values:
            self.play(
                k.animate.set_value(value),
                run_time=1.5
            )
            self.wait(0.5)

        self.wait()