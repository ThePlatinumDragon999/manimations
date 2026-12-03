from pathlib import Path

# The grid parameters
canvas_width = 1920
canvas_height = 1080
square_size = 100

line_thickness = 20
line_color = "#000000"

# Maybe set to None later
background_color = "#ffffff"

# Stuff for making an inner box
inner_box_1_enabled = True
inner_box_1_width = 50
inner_box_1_height = 30
inner_box_1_thickness = 2
inner_box_1_color = "#000000"

output_filename = "perspective_grid_1.svg"

# Now make the SVG file
background = ""

if background_color is not None:
    background = f"""
    <rect width="100%" height="100%"
        fill="{background_color}"/>
    """

inner_box_1 = ""

if inner_box_1_enabled:
    open_start = line_thickness
    open_size = square_size - line_thickness

    offset_x = open_start + (open_size - inner_box_1_width) / 2
    offset_y = open_start + (open_size - inner_box_1_height) / 2
    inner_box_1 = f"""
        <rect 
            x="{offset_x}"
            y="{offset_y}"
            width="{inner_box_1_width}"
            height="{inner_box_1_height}"
            fill="none"
            stroke="{inner_box_1_color}"
            stroke-width="{inner_box_1_thickness}"/>
    """

half = line_thickness / 2

svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="{canvas_width}" height="{canvas_height}"
    viewBox="0 0 {canvas_width} {canvas_height}">

    <defs>
        <pattern id="grid"
            width="{square_size}"
            height="{square_size}"
            patternUnits="userSpaceOnUse">

        <path d="M {square_size} {half} H {half} V {square_size}"
        fill="none"
        stroke="{line_color}"
        stroke-width="{line_thickness}"/>

        {inner_box_1}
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