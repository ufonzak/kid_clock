import argparse
import sys

from lucas_clock.renderer import render_clock


DEFAULT_OUTPUT = "clock.png"


def parse_time(time_string):
    """Parse a time string in HH:MM format and return (hours, minutes)."""
    parts = time_string.split(":")
    expected_parts = 2
    if len(parts) != expected_parts:
        raise ValueError(f"Invalid time format: '{time_string}'. Use HH:MM.")

    try:
        hours = int(parts[0])
        minutes = int(parts[1])
    except ValueError:
        raise ValueError(f"Invalid time format: '{time_string}'. Use HH:MM.")

    max_hours = 23
    max_minutes = 59
    if not 0 <= hours <= max_hours:
        raise ValueError(f"Hours must be 0-{max_hours}, got {hours}.")
    if not 0 <= minutes <= max_minutes:
        raise ValueError(f"Minutes must be 0-{max_minutes}, got {minutes}.")

    return hours, minutes


def main():
    parser = argparse.ArgumentParser(
        description="Render a children's learning clock as a PNG image.",
    )
    parser.add_argument(
        "time",
        help="Time to display in HH:MM format (e.g. 10:35)",
    )
    parser.add_argument(
        "-o", "--output",
        default=DEFAULT_OUTPUT,
        help=f"Output PNG file path (default: {DEFAULT_OUTPUT})",
    )

    arguments = parser.parse_args()

    try:
        hours, minutes = parse_time(arguments.time)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

    image = render_clock(hours, minutes)
    image.save(arguments.output, "PNG")
    print(f"Clock image saved to {arguments.output}")


if __name__ == "__main__":
    main()
