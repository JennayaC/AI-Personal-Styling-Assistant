import pytest
import numpy as np
from unittest.mock import patch, MagicMock

from src.v1_color_explorer.models import ColorRelationship
from src.v1_color_explorer.image_loader import ImageLoadError
from src.v1_color_explorer.main import run


def test_run_successful_flow(capsys):
    """Test that main.run() completes the full pipeline on valid inputs."""

    # 1. Create fake data for each step
    fake_img = np.zeros((100, 100, 3), dtype=np.uint8)
    fake_roi = (0, 0, 50, 50)
    fake_rgb_colors = [(255, 0, 0)]
    fake_relationship = ColorRelationship("monochromatic", "The colors are monochromatic.")

    # 2. Mock external interactions using patch
    with patch("builtins.input", return_value="outfit.jpg"), \
         patch("src.v1_color_explorer.main.load", return_value=fake_img), \
         patch("src.v1_color_explorer.main.RegionSelector") as mock_selector_cls, \
         patch("src.v1_color_explorer.main.extract_colors", return_value=fake_rgb_colors), \
         patch("src.v1_color_explorer.main.analyze", return_value=fake_relationship), \
         patch("src.v1_color_explorer.main.show_palette"):

        # Configure the RegionSelector mock instance
        mock_instance = MagicMock()
        mock_instance.select_region.return_value = fake_roi
        mock_selector_cls.return_value = mock_instance

        # 3. Call the orchestrator
        run()

    # 4. Check terminal output
    captured = capsys.readouterr()
    assert "monochromatic" in captured.out.lower()


def test_run_handles_bad_file_path(monkeypatch, capsys):
    """Test that run() prints a clear error and stops (no crash) when the image fails to load. (NFR-05)"""

    error_message = "File not found: 'missing.jpg'. Please check the path and try again."

    # A list that records which later steps get called (it should stay empty)
    steps_called = []

    # 1. Write simple fake versions of each step
    def fake_input(prompt):
        return "missing.jpg"

    def fake_load(file_path):
        raise ImageLoadError(error_message)

    def fake_region_selector(image):
        steps_called.append("RegionSelector")

    def fake_show_palette(colors, relationship):
        steps_called.append("show_palette")

    # 2. Swap the real functions for the fakes (undone automatically after the test)
    monkeypatch.setattr("builtins.input", fake_input)
    monkeypatch.setattr("src.v1_color_explorer.main.load", fake_load)
    monkeypatch.setattr("src.v1_color_explorer.main.RegionSelector", fake_region_selector)
    monkeypatch.setattr("src.v1_color_explorer.main.show_palette", fake_show_palette)

    # 3. Run the program (it should NOT crash)
    run()

    # 4. The user sees the error message
    output = capsys.readouterr().out
    assert error_message in output

    # 5. The program stopped: no region selection and no palette window
    assert steps_called == []
