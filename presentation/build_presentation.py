"""Build the four-slide Campus Shuttle Route Planner presentation."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "presentation.pptx"
ASSET_DIR = Path(__file__).resolve().parent / "assets"
ASSET_DIR.mkdir(parents=True, exist_ok=True)

MAGENTA = RGBColor(164, 30, 81)
MAGENTA_DARK = RGBColor(132, 20, 62)
PINK = RGBColor(211, 106, 144)
INK = RGBColor(39, 42, 49)
GRAY = RGBColor(96, 101, 109)
LIGHT = RGBColor(245, 243, 245)
PALE_PINK = RGBColor(250, 241, 245)
WHITE = RGBColor(255, 255, 255)
GREEN = RGBColor(37, 119, 86)
FONT = "Arial"
SLIDE_W = 13.333
SLIDE_H = 7.5


def img(relative: str) -> Path:
    """Return a project image path and fail early if it is missing."""
    path = ROOT / relative
    if not path.is_file():
        raise FileNotFoundError(f"Required presentation image is missing: {path}")
    with Image.open(path) as opened:
        opened.verify()
    return path


def make_round_mark() -> Path:
    """Crop the supplied university lockup to the round mark used in the sample."""
    source = img("documentation/report_assets/itm_skills_university_logo.png")
    with Image.open(source) as opened:
        logo = opened.convert("RGBA")
    mark = logo.crop((8, 2, 133, 127))
    mask = Image.new("L", mark.size, 0)
    ImageDraw.Draw(mask).ellipse((2, 2, mark.width - 3, mark.height - 3), fill=255)
    mark.putalpha(mask)
    target = ASSET_DIR / "itm_university_round_mark.png"
    mark.save(target)
    return target


def set_background(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    *,
    size: float = 16,
    color: RGBColor = INK,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    font: str = FONT,
    margin: float = 0.02,
    line_spacing: float = 1.0,
):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    paragraphs = text.split("\n")
    for idx, line in enumerate(paragraphs):
        paragraph = frame.paragraphs[0] if idx == 0 else frame.add_paragraph()
        paragraph.text = line
        paragraph.alignment = align
        paragraph.space_before = Pt(0)
        paragraph.space_after = Pt(0)
        paragraph.line_spacing = line_spacing
        for run in paragraph.runs:
            run.font.name = font
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color
    return shape


def panel_title(slide, x, y, w, text, *, color=MAGENTA, size=17):
    return textbox(slide, x, y, w, 0.32, text, size=size, color=color, bold=True)


def add_rule(slide, x, y, w, color=MAGENTA):
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(0.025),
    )
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()
    return line


def add_footer(slide, source: str, mark: Path) -> None:
    textbox(slide, 0.62, 7.08, 10.9, 0.2, source, size=8.5, color=GRAY, valign=MSO_ANCHOR.MIDDLE)
    slide.shapes.add_picture(str(mark), Inches(12.22), Inches(6.86), width=Inches(0.48), height=Inches(0.48))


def add_picture_fit(slide, path: Path, x: float, y: float, w: float, h: float):
    """Place a picture inside a box without stretching or cropping evidence."""
    with Image.open(path) as opened:
        px_w, px_h = opened.size
    scale = min(w / px_w, h / px_h)
    final_w, final_h = px_w * scale, px_h * scale
    return slide.shapes.add_picture(
        str(path),
        Inches(x + (w - final_w) / 2),
        Inches(y + (h - final_h) / 2),
        width=Inches(final_w),
        height=Inches(final_h),
    )


def image_frame(slide, x, y, w, h, color=LIGHT, border=None):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = color
    if border:
        box.line.color.rgb = border
        box.line.width = Pt(0.7)
    else:
        box.line.fill.background()
    return box


def add_slide_one(prs: Presentation, mark: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, WHITE)
    left = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(4.12), Inches(SLIDE_H))
    left.fill.solid()
    left.fill.fore_color.rgb = MAGENTA
    left.line.fill.background()

    lockup = img("documentation/report_assets/itm_skills_university_logo.png")
    slide.shapes.add_picture(str(lockup), Inches(0.55), Inches(0.58), width=Inches(3.02), height=Inches(0.95))
    textbox(slide, 0.55, 2.03, 3.05, 1.34, "Campus Shuttle\nRoute Planner", size=28, color=WHITE, bold=True, line_spacing=0.95)
    textbox(slide, 0.58, 3.55, 3.2, 0.3, "CASE STUDY NO. 30", size=14, color=WHITE, bold=True)
    textbox(slide, 0.58, 3.91, 3.2, 0.36, "Dijkstra's Algorithm", size=18, color=WHITE)
    add_rule(slide, 0.58, 4.43, 2.85, PINK)
    textbox(slide, 0.58, 4.66, 3.0, 0.35, "Yuvraj Amit Mishra", size=16, color=WHITE, bold=True)
    textbox(slide, 0.58, 5.08, 3.05, 0.85, "Roll No. 150096725036\nCohort Jeff Bezos\nBTech CSE", size=13.5, color=WHITE, line_spacing=1.15)

    textbox(slide, 4.55, 0.48, 8.2, 0.28, "PROBLEM STATEMENT AND SCENARIO", size=12.5, color=MAGENTA, bold=True)
    textbox(slide, 4.55, 0.85, 8.15, 0.48, "Find the shortest-distance journey across campus", size=23, color=INK, bold=True)
    textbox(
        slide, 4.55, 1.43, 8.15, 0.63,
        "Represent each stop as a vertex and each road as a weighted edge in an adjacency list. Dijkstra's algorithm finds the route with the smallest sum of road distances.",
        size=14.5, color=GRAY, line_spacing=1.05,
    )

    network = img("graphs/campus_network.png")
    output = img("documentation/screenshots/menu_and_campus_network.png")
    image_frame(slide, 4.53, 2.23, 3.98, 3.55, LIGHT, RGBColor(225, 221, 224))
    add_picture_fit(slide, network, 4.59, 2.28, 3.86, 3.43)
    image_frame(slide, 8.67, 2.23, 4.08, 3.55, LIGHT, RGBColor(225, 221, 224))
    add_picture_fit(slide, output, 8.73, 2.28, 3.96, 3.43)
    textbox(slide, 4.58, 5.84, 3.9, 0.4, "Campus graph: 7 stops and 10 undirected roads", size=11.5, color=GRAY, align=PP_ALIGN.CENTER)
    textbox(slide, 8.71, 5.84, 4.0, 0.4, "Console output: stop list and road distances in km", size=11.5, color=GRAY, align=PP_ALIGN.CENTER)
    textbox(slide, 4.58, 6.42, 8.13, 0.46, "Objective: minimize total distance from a chosen source stop to a destination.", size=16.5, color=MAGENTA_DARK, bold=True, valign=MSO_ANCHOR.MIDDLE)
    textbox(slide, 4.58, 7.09, 7.0, 0.18, "Source: project Graph class, campus network image and console output", size=8.5, color=GRAY)


def add_algorithm_panel(slide, x, width, heading, description, pseudocode, time, space):
    panel_title(slide, x, 1.55, width, heading, size=18)
    textbox(slide, x, 1.96, width, 0.75, description, size=14, color=INK, line_spacing=1.05)
    code_bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(2.88), Inches(width), Inches(2.45))
    code_bg.fill.solid()
    code_bg.fill.fore_color.rgb = LIGHT
    code_bg.line.color.rgb = RGBColor(229, 225, 228)
    textbox(slide, x + 0.16, 3.02, width - 0.32, 2.18, pseudocode, size=12.2, color=INK, font="Courier New", line_spacing=1.0)
    textbox(slide, x, 5.55, width, 0.32, f"Time   {time}", size=14, color=MAGENTA_DARK, bold=True)
    textbox(slide, x, 5.94, width, 0.32, f"Auxiliary space   {space}", size=14, color=INK)


def add_slide_two(prs: Presentation, mark: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, WHITE)
    textbox(slide, 0.62, 0.43, 12.0, 0.48, "Two ways to select the next campus stop", size=28, color=MAGENTA_DARK, bold=True)
    textbox(slide, 0.64, 1.02, 12.0, 0.3, "Both relax the same non-negative road weights and update parents only for strictly shorter routes.", size=14.5, color=GRAY)
    add_rule(slide, 0.64, 1.42, 12.0)

    add_algorithm_panel(
        slide, 0.72, 5.75, "Array-based Dijkstra",
        "Scan all unvisited stops to select the smallest finite tentative distance. Then relax its adjacent roads.",
        "dist[*] = infinity; dist[s] = 0\nrepeat:\n  u = unvisited stop with min dist[u]\n      (found by linear scan)\n  if no finite u: stop\n  mark u visited\n  for each edge (u, v, w):\n    if dist[u] + w < dist[v]:\n      update dist[v], parent[v]",
        "O(V² + E), commonly O(V²)", "O(V)",
    )
    add_rule(slide, 6.66, 1.6, 0.025, RGBColor(225, 221, 224))
    add_algorithm_panel(
        slide, 6.98, 5.6, "Priority-queue Dijkstra",
        "A heapq min-heap pops the lowest distance. Push improvements and skip stale entries left by earlier updates.",
        "dist[*] = infinity; dist[s] = 0\nheap = [(0, s)]\nwhile heap is not empty:\n  (d, u) = pop minimum\n  if d > dist[u]: continue\n  for each edge (u, v, w):\n    if d + w < dist[v]:\n      update dist[v], parent[v]\n      push (dist[v], v)",
        "O((V + E) log V)", "O(V + E), including lazy heap entries",
    )
    textbox(slide, 0.72, 6.52, 11.65, 0.3, "Dijkstra requires non-negative weights. Zero-distance roads are valid; negative, NaN and infinite weights are rejected.", size=12.5, color=GRAY)
    add_footer(slide, "Source: src/dijkstra_array.py, src/dijkstra_heap.py and src/graph.py", mark)


def add_data_table(slide, x, y, w):
    cols = ["Graph", "Edges", "Array", "Heap", "Ratio"]
    rows = [
        ["Sparse", "2,964", "20.664 ms", "0.937 ms", "22.05x"],
        ["Dense", "100,677", "23.241 ms", "7.678 ms", "3.03x"],
    ]
    col_widths = [0.82, 0.95, 1.05, 1.0, 0.72]
    h_header, h_row = 0.32, 0.38
    total = sum(col_widths)
    scale = w / total
    x_pos = x
    for c, label in enumerate(cols):
        cw = col_widths[c] * scale
        cell = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x_pos), Inches(y), Inches(cw), Inches(h_header))
        cell.fill.solid()
        cell.fill.fore_color.rgb = MAGENTA
        cell.line.color.rgb = WHITE
        textbox(slide, x_pos + 0.03, y + 0.02, cw - 0.06, h_header - 0.04, label, size=10.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        x_pos += cw
    for r, row in enumerate(rows):
        x_pos = x
        yy = y + h_header + r * h_row
        fill = LIGHT if r == 0 else WHITE
        for c, value in enumerate(row):
            cw = col_widths[c] * scale
            cell = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x_pos), Inches(yy), Inches(cw), Inches(h_row))
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
            cell.line.color.rgb = RGBColor(220, 216, 219)
            textbox(slide, x_pos + 0.02, yy + 0.02, cw - 0.04, h_row - 0.04, value, size=9.6, color=INK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
            x_pos += cw


def add_slide_three(prs: Presentation, mark: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, WHITE)
    textbox(slide, 0.62, 0.42, 12.1, 0.5, "The heap was faster in all 10 saved benchmark cases", size=27, color=MAGENTA_DARK, bold=True)
    textbox(slide, 0.64, 1.0, 11.9, 0.3, "19 test cases passed. Benchmark averages use three runs on identical graphs and source vertices.", size=14.5, color=GRAY)
    add_rule(slide, 0.64, 1.4, 12.0)

    runtime = img("graphs/runtime_comparison.png")
    sparse = img("graphs/sparse_comparison.png")
    dense = img("graphs/dense_comparison.png")
    csv_screen = img("documentation/screenshots/benchmark_results_preview.png")
    add_picture_fit(slide, runtime, 0.55, 1.52, 7.35, 3.12)
    add_picture_fit(slide, sparse, 0.58, 4.77, 3.62, 2.03)
    add_picture_fit(slide, dense, 4.22, 4.77, 3.62, 2.03)

    panel_title(slide, 8.12, 1.54, 4.62, "Test validation", size=17)
    textbox(slide, 8.12, 1.93, 4.5, 0.47, "19 / 19 passed", size=23, color=GREEN, bold=True)
    textbox(slide, 8.12, 2.4, 4.52, 0.67, "Coverage includes connected and disconnected routes, zero weights, ties, cycles, invalid inputs and a larger graph. Both algorithms agree on expected distances.", size=12.5, color=INK, line_spacing=1.0)
    panel_title(slide, 8.12, 3.14, 4.62, "V = 1,000 actual averages", size=16)
    add_data_table(slide, 8.12, 3.52, 4.55)
    add_picture_fit(slide, csv_screen, 8.15, 4.78, 4.5, 1.85)
    textbox(slide, 8.15, 6.63, 4.48, 0.22, "Current CSV preview: density, repeats, mean runtime and seed", size=9.8, color=GRAY, align=PP_ALIGN.CENTER)
    add_footer(slide, "Sources: tests/test_dijkstra.py, results/benchmark_results.csv and graphs/*.png. Times are mean milliseconds.", mark)


def add_slide_four(prs: Presentation, mark: Path) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide, MAGENTA)
    textbox(slide, 0.66, 0.46, 8.8, 0.55, "Findings and conclusion", size=29, color=WHITE, bold=True)
    textbox(slide, 0.68, 1.1, 8.7, 0.34, "Measured results favor the heap as the network grows", size=15, color=RGBColor(255, 225, 236))
    slide.shapes.add_picture(
        str(img("documentation/report_assets/itm_skills_university_logo.png")),
        Inches(10.12), Inches(0.42), width=Inches(2.62), height=Inches(0.83),
    )
    add_rule(slide, 0.68, 1.57, 12.0, PINK)

    panel_title(slide, 0.74, 1.86, 5.25, "Recommendation", color=WHITE, size=18)
    textbox(slide, 0.74, 2.28, 5.45, 0.95, "Use the priority queue for a growing campus graph. It has the stronger sparse-graph bound and was faster in each saved benchmark case.", size=15, color=WHITE, line_spacing=1.05)
    panel_title(slide, 0.74, 3.42, 5.25, "Trade-offs", color=WHITE, size=18)
    textbox(slide, 0.74, 3.84, 5.45, 1.05, "Array version: simpler to explain and adequate for seven stops, with O(V² + E) time.\nHeap version: faster in measurements, with O((V + E) log V) time and extra heap storage.", size=14, color=WHITE, line_spacing=1.1)
    panel_title(slide, 0.74, 5.02, 5.25, "Limits and next steps", color=WHITE, size=18)
    textbox(slide, 0.74, 5.42, 5.48, 1.08, "Benchmarks use synthetic connected graphs from 50 to 1,000 stops, three repetitions and one machine. Add travel time, shuttle schedules, traffic and temporary road closures for a live planner.", size=13.5, color=WHITE, line_spacing=1.05)

    route = img("documentation/screenshots/array_and_heap_route_output.png")
    compare = img("documentation/screenshots/algorithm_comparison_output.png")
    image_frame(slide, 6.55, 1.88, 2.95, 3.95, WHITE)
    add_picture_fit(slide, route, 6.62, 1.95, 2.81, 3.81)
    image_frame(slide, 9.72, 1.88, 2.95, 3.95, WHITE)
    add_picture_fit(slide, compare, 9.79, 1.95, 2.81, 3.81)
    textbox(slide, 6.58, 5.91, 2.9, 0.42, "Array and heap route output", size=11.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    textbox(slide, 9.74, 5.91, 2.9, 0.42, "Side-by-side algorithm comparison", size=11.5, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    textbox(slide, 6.58, 6.45, 6.05, 0.43, "Main Gate to Hostel via Library and Cafeteria: 1.50 km. Both methods return the same shortest distance.", size=12.2, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    textbox(slide, 0.72, 7.1, 11.7, 0.18, "Sources: actual console screenshots and benchmark_results.csv. Dense V=1,000 heap speedup: 3.03x. Sparse V=1,000: 22.05x.", size=8.5, color=RGBColor(255, 225, 236))


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    prs.core_properties.title = "Campus Shuttle Route Planner | Case Study No. 30"
    prs.core_properties.subject = "BTech CSE DSA major assignment on Dijkstra's Algorithm"
    prs.core_properties.author = "Yuvraj Amit Mishra"

    mark = make_round_mark()
    add_slide_one(prs, mark)
    add_slide_two(prs, mark)
    add_slide_three(prs, mark)
    add_slide_four(prs, mark)
    prs.save(OUT)
    return OUT


if __name__ == "__main__":
    created = build()
    print(f"Created {created}")
