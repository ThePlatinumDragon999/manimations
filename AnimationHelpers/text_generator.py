from pathlib import Path
from html import escape

# Text parameters
text_content = "AA - AA"
text_font_family = "OpenDyslexic"
ref_text_size = 8
text_size = 40
text_color = "#b00b69"
text_weight = "bold"
text_spacing = -2
text_spacing_alternate = -6

canvas_height = text_size * 10
canvas_width = text_size * 10
center_x = canvas_width / 2
center_y = canvas_height / 2

scale = text_size / ref_text_size

scaled_spacing = text_spacing * scale
scaled_alt_spacing = text_spacing_alternate * scale

output_filename = "text.svg"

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

# I know this is bad style since it's repeated code. I'll change later.
text_element = make_text(
    center_x,
    center_y,
    text_content,
    text_font_family,
    text_size,
    text_color,
    text_weight,
    scaled_spacing,
    scaled_alt_spacing
)

# Create SVG
svg = f"""<svg xmlns="http://www.w3.org/2000/svg"
    width="{canvas_width}" height="{canvas_height}"
    viewBox="0 0 {canvas_width} {canvas_height}">

    {text_element}

</svg>
"""

# Save the SVG in the same folder as this script
output_path = Path(__file__).parent / output_filename
output_path.write_text(svg, encoding="utf-8")

print(f"Text successfully created: {output_path}")