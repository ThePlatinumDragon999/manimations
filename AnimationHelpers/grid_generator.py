from pathlib import Path

# The grid parameters
canvas_width = 1920
canvas_height = 1080
square_size = 100

line_thickness = 20
line_color = "#000000"

# Maybe set to None later
background_color = "#ffffff"

output_filename = "perspective_grid_1.svg"

# Now make the SVG file
background = ""

if background_color is not None:
    background = f"""
    <rect width="100%" height="100%"
        fill="{background_color}"/>
    """

svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="{canvas_width}" height="{canvas_height}"
    viewBox="0 0 {canvas_width} {canvas_height}">

    <defs>
        <pattern id="grid"
            width="{square_size}"
            height="{square_size}"
            patternUnits="userSpaceOnUse">

        <path d="M {square_size} 0 H 0 V {square_size}"
        fill="none"
        stroke="{line_color}"
        stroke-width="{line_thickness}"/>

        </pattern>
    </defs>

    {background}

    <rect width="100%" height="100%"
        fill="url(#grid)"/>

</svg>
"""

# Save the SVG in the same folder as this script
output_path = Path(__file__).parent / output_filename
output_path.write_text(svg, encoding="utf-8")

print(f"Grid successfully created: {output_path}")