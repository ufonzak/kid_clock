import argparse
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

from lucas_clock.clock import parse_time
from lucas_clock.renderer import IMAGE_SIZE, render_clock


DEFAULT_DEFINITIONS = "definitions/definitions.md"
OUTPUT_DIRECTORY = Path("output")
ICON_SIZE = IMAGE_SIZE
ROW_PADDING = 40
ICON_PADDING = 20
BACKGROUND_COLOR = (255, 255, 255)

DEFINITION_PATTERN = re.compile(r"^\*\s+(\d{1,2}:\d{2})\s*-\s*(.+)$")


def parse_definitions(definitions_path):
    """Parse definitions.md and return list of (hours, minutes, [image_names])."""
    definitions_directory = definitions_path.parent
    rows = []

    with open(definitions_path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue

            match = DEFINITION_PATTERN.match(line)
            if not match:
                continue

            time_string = match.group(1)
            icons_string = match.group(2)

            hours, minutes = parse_time(time_string)
            icon_names = [name.strip() for name in icons_string.split(",")]
            icon_paths = [_resolve_icon_path(definitions_directory, name) for name in icon_names]
            rows.append((hours, minutes, icon_paths))

    return rows


def _resolve_icon_path(directory, name):
    """Find an image file matching the given name in the directory."""
    supported_extensions = [".png", ".jpg", ".jpeg", ".webp"]
    for extension in supported_extensions:
        candidate = directory / f"{name}{extension}"
        if candidate.exists():
            return candidate

    raise FileNotFoundError(
        f"No image found for '{name}' in {directory}. "
        f"Tried extensions: {', '.join(supported_extensions)}"
    )


def _load_and_resize_icon(icon_path, max_width, max_height):
    """Load an image and resize it to fit within the given bounds, preserving aspect ratio."""
    icon = Image.open(icon_path).convert("RGBA")
    icon.thumbnail((max_width, max_height), Image.LANCZOS)
    return icon


def _compose_row(clock_image, icon_paths):
    """Compose a single row: clock on top, icons arranged horizontally below."""
    icon_count = len(icon_paths)
    total_padding = ICON_PADDING * (icon_count - 1)
    slot_width = (IMAGE_SIZE - total_padding) // icon_count
    slot_height = slot_width

    icons = [_load_and_resize_icon(path, slot_width, slot_height) for path in icon_paths]
    icons_max_height = max(icon.height for icon in icons)

    total_height = IMAGE_SIZE + ICON_PADDING + icons_max_height
    row_image = Image.new("RGBA", (IMAGE_SIZE, total_height), BACKGROUND_COLOR)

    row_image.paste(clock_image, (0, 0), clock_image)

    cursor_x = 0
    icons_top = IMAGE_SIZE + ICON_PADDING
    for icon in icons:
        horizontal_offset = cursor_x + (slot_width - icon.width) // 2
        vertical_offset = icons_top + (icons_max_height - icon.height) // 2
        row_image.paste(icon, (horizontal_offset, vertical_offset), icon)
        cursor_x += slot_width + ICON_PADDING

    return row_image


def _prepare_output_directory(output_directory):
    """Delete and recreate the output directory."""
    if output_directory.exists():
        shutil.rmtree(output_directory)
    output_directory.mkdir(parents=True)


def render_schedule(definitions_path, output_directory):
    """Render each definition row as a separate image."""
    rows = parse_definitions(definitions_path)
    if not rows:
        print("No definitions found.", file=sys.stderr)
        sys.exit(1)

    for index, (hours, minutes, icon_paths) in enumerate(rows):
        clock_image = render_clock(hours, minutes)
        row_image = _compose_row(clock_image, icon_paths)

        row_path = output_directory / f"row_{index + 1}_{hours:02d}_{minutes:02d}.png"
        row_image.convert("RGB").save(row_path, "PNG")
        print(f"Row image saved to {row_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Render a visual schedule with clocks and activity icons.",
    )
    parser.add_argument(
        "-d", "--definitions",
        default=DEFAULT_DEFINITIONS,
        help=f"Path to definitions file (default: {DEFAULT_DEFINITIONS})",
    )

    arguments = parser.parse_args()
    definitions_path = Path(arguments.definitions)

    if not definitions_path.exists():
        print(f"Error: Definitions file not found: {definitions_path}", file=sys.stderr)
        sys.exit(1)

    _prepare_output_directory(OUTPUT_DIRECTORY)
    render_schedule(definitions_path, OUTPUT_DIRECTORY)


if __name__ == "__main__":
    main()
