from pathlib import Path

# The grid parameters
canvas_width = 1920
canvas_height = 1080
square_size = 100

line_thickness = 20
line_color = "#000000"

# Maybe set to None later
background_color = "#ffffff"

# Inner box 1 (centered in the open area of each cell)
inner_box_1_enabled = True
inner_box_1_width = 50
inner_box_1_height = 30
inner_box_1_thickness = 2
inner_box_1_color = "#000000"
# Positive moves right, negative moves left
inner_box_1_offset_x = 0
# Positive moves down, negative moves up
inner_box_1_offset_y = 0

# Inner box 2 (centered in the open area of each cell)
inner_box_2_enabled = True
inner_box_2_width = 20
inner_box_2_height = 10
inner_box_2_thickness = 2
inner_box_2_color = "#000000"
# Positive moves right, negative moves left
inner_box_2_offset_x = 0
# Positive moves down, negative moves up
inner_box_2_offset_y = 0

output_filename = "perspective_grid_1.svg"

def make_box(center_x, center_y, width, height, thickness, color):
    """"Return an SVG rect centered on (center_x, center_y)"""
    x = center_x - width / 2
    y = center_y - height / 2
    return f"""
        <rect
        x="{x}"
        y="{y}"
        width="{width}"
        height="{height}"
        fill="none"
        stroke="{color}"
        stroke-width="thickness"/>
"""

# Now make the SVG file
background = ""

if background_color is not None:
    background = f"""
    <rect width="100%" height="100%"
        fill="{background_color}"/>
    """

# Center of the open area inside a cell (the part not covered by grid lines)
cell_center_x = line_thickness + (square_size - line_thickness) / 2
cell_center_y = line_thickness + (square_size - line_thickness) / 2

# Box 1 center = cell center + its offset
box_1_center_x = cell_center_x + inner_box_1_offset_x
box_1_center_y = cell_center_y + inner_box_1_offset_y

# Box 2 center = cell center + its offset
box_2_center_x = cell_center_x + inner_box_2_offset_x
box_2_center_y = cell_center_y + inner_box_2_offset_y

inner_box_1 = ""

if inner_box_1_enabled:
    inner_box_1 = make_box(
        box_1_center_x, box_1_center_y,
        inner_box_1_width, inner_box_1_height,
        inner_box_1_thickness, inner_box_1_color,
    )

inner_box_2 = ""
if inner_box_2_enabled:
    inner_box_2 = make_box(
        box_2_center_x, box_2_center_y,
        inner_box_2_width, inner_box_2_height,
        inner_box_2_thickness, inner_box_2_color,
    )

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
        {inner_box_2}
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