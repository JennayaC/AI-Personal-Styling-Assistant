"""
main.py
Entry point for V1: Color Palette Explorer. Orchestrates the full workflow
by calling each module in order.
Maps to: FR-01 through FR-08 (ties all modules together)
"""
from src.v1_color_explorer.image_loader import load, ImageLoadError
from src.v1_color_explorer.region_selector import RegionSelector
from src.v1_color_explorer.color_extractor import extract_colors
from src.v1_color_explorer.color_theory import analyze
from src.v1_color_explorer.models import rgb_to_color
from src.v1_color_explorer.palette_display import show_palette


def run() -> None:
    """
    Run the full color palette pipeline: prompt for an image path, load it,
    let the user select a region, extract and analyze its colors, then
    print and display the results.
    """
    # FR-01: Get the image path from the user
    file_path = input("Enter the path to your outfit image: ").strip()

    # FR-01, FR-02, FR-03: Load and validate the image
    # NFR-05: If loading fails, show the clear error message and stop,
    # instead of crashing with a traceback.
    try:
        image = load(file_path)
    except ImageLoadError as error:
        print(error)
        return

    # FR-04: Let the user draw a rectangle around a clothing item
    selector = RegionSelector(image)
    x, y, w, h = selector.select_region()

    # Crop the image to the selected region (rows = y, columns = x)
    region = image[y:y + h, x:x + w]

    # FR-05: Extract dominant colors and convert them to Color objects
    rgb_colors = extract_colors(region)
    colors = [rgb_to_color(rgb) for rgb in rgb_colors]

    # FR-07, FR-08: Identify and describe the color relationship
    relationship = analyze(colors)
    print(f"\nColor relationship: {relationship.label.title()}")
    print(relationship.description)

    # FR-06: Display the visual color palette
    show_palette(colors, relationship)


if __name__ == "__main__":
    run()
