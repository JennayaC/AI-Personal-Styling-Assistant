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


def select_region_with_retry(image) -> tuple[int, int, int, int] | None:
    """
    Let the user select a region, and offer to try again if they cancel.

    Args:
        image: The loaded image as a NumPy array.

    Returns:
        The selected region as an (x, y, w, h) tuple, or None if the user
        chose not to try again.
    """
    selector = RegionSelector(image)

    # Keep asking until the user draws a region or decides to stop
    while True:
        try:
            return selector.select_region()
        except ValueError as error:
            print(error)
            answer = input("Would you like to try again? (y/n): ").strip().lower()
            if answer not in ("y", "yes"):
                return None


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
    # NFR-05: If they cancel, offer to try again instead of crashing
    region_box = select_region_with_retry(image)
    if region_box is None:
        print("No region selected. Exiting the program.")
        return
    x, y, w, h = region_box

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
