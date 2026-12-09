from pathlib import Path
from html import escape

# The grid parameters
columns = 8
rows = 4
square_size = 100

line_thickness = 10
line_color = "#87ff78"

# Canvas size comes from the grid. The extra line_thickness leaves room
# for the closing line on the right and bottom edges
canvas_width = columns * square_size + line_thickness
canvas_height = rows * square_size + line_thickness

# Maybe set to None later
background_color = None

# Inner box 1 (centered in the open area of each cell)
inner_box_1_enabled = True
inner_box_1_width = 40
inner_box_1_height = 30
inner_box_1_thickness = 5
inner_box_1_color = "#87ff78"
# Positive moves right, negative moves left
inner_box_1_offset_x = 0
# Positive moves down, negative moves up
inner_box_1_offset_y = 0

# Inner box 2 (centered in the open area of each cell)
inner_box_2_enabled = True
inner_box_2_width = 40
inner_box_2_height = 20
inner_box_2_thickness = 2
inner_box_2_color = "#b00b69"
# Positive moves right, negative moves left
inner_box_2_offset_x = 0
# Positive moves down, negative moves up
inner_box_2_offset_y = -3

# Text (centered on innermost enabled box)
text_enabled = True
text_content = "AA - AA"
text_font_family = "OpenDyslexic"
text_size = 8
text_color = "#9ab5ff"
text_weight = "bold"
text_offset_x = 0
text_offset_y = 0
text_spacing = -2
text_spacing_alternate = -6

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
        stroke-width="{thickness}"/>
"""

def make_text(center_x, center_y, content, font_family, size, color, weight, spacing, alt_spacing):
    """Return an SVG text element centered on (center_x, center_y)"""
    # tspan for normal text
    # tspans = "".join(
    #     f'<tspan dx="{spacing if i > 0 else 0}">{escape(ch)}</tspan>'
    #     for i, ch in enumerate(content)
    # )
    
    # tspan for the text "AA-AA"
    tspans = ""
    for i, ch in enumerate(content):
        if i == 0:
            dx = 0
        elif ch == "-":
            dx = alt_spacing
        elif content[i - 1] == "-":
            dx = alt_spacing
        else:
            dx = spacing
        tspans += f'<tspan dx="{dx}">{escape(ch)}</tspan>'
    
    return f"""
        <text
            x="{center_x}"
            y="{center_y}"
            text-anchor="middle"
            dy="0.35em"
            font-family="{font_family}"
            font-size="{size}"
            font-weight="{weight}"
            fill="{color}">
            {tspans}</text>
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

# I know this is bad style since it's repeated code. I'll change later.
text_element = ""
if text_enabled:
    if inner_box_2_enabled:
        parent_center_x, parent_center_y = box_2_center_x, box_2_center_y
    elif inner_box_1_enabled:
        parent_center_x, parent_center_y = box_1_center_x, box_1_center_y
    else:
        parent_center_x, parent_center_y = cell_center_x, cell_center_y

    text_element = make_text(
        parent_center_x + text_offset_x,
        parent_center_y + text_offset_y,
        text_content,
        text_font_family,
        text_size,
        text_color,
        text_weight,
        text_spacing,
        text_spacing_alternate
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
        {text_element}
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