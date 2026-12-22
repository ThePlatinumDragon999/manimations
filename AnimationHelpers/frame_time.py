# Since my workflow involves combining Manim videos with frame-by-frame traditional 2D animation, I created this class
# to help convert between seconds (what things like Manim's self.wait() uses) and frames (what Adobe products use (such as 6 seconds and 9 frames))
# I use 24 frames per second for every video, so FPS is set as 24 in this class rather than specified as a parameter in every Manim scene I make

class FrameTime:
    FPS = 24

    @staticmethod
    def subtract(start_seconds, start_frames, end_seconds, end_frames):
        start = start_seconds * FrameTime.FPS + start_frames
        end = end_seconds * FrameTime.FPS + end_frames

        difference = end - start

        seconds = difference // FrameTime.FPS
        frames = difference % FrameTime.FPS

        return seconds, frames

    @staticmethod
    def duration(seconds=0, frames=0):
        return seconds + frames / FrameTime.FPS

    @staticmethod
    def to_frames(seconds, frames=0):
        return seconds * FrameTime.FPS + frames