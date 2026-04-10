import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


IMAGE_SIZE = 1600
CENTER = IMAGE_SIZE // 2
BEZEL_RADIUS = 760
FACE_RADIUS = 720
MINUTE_DOT_RADIUS = 680
MINUTE_NUMBER_RADIUS = 650
HOUR_NUMBER_RADIUS = 500
QUADRANT_LABEL_RADIUS = 370

HOUR_HAND_LENGTH = 330
HOUR_HAND_WIDTH = 40
MINUTE_HAND_LENGTH = 580
MINUTE_HAND_WIDTH = 32
HAND_TAIL_LENGTH = 56
HAND_BORDER_WIDTH = 4
CENTER_HUB_RADIUS = 24

DEGREES_PER_HOUR = 30
DEGREES_PER_MINUTE = 6
MINUTES_PER_REVOLUTION = 60

MINUTE_DOT_SIZE = 6
MINUTE_FONT_SIZE = 22
MINUTE_HIGHLIGHT_FONT_SIZE = 28
HOUR_FONT_SIZE = 220
QUADRANT_FONT_SIZE = 30

HOUR_COLORS = {
    12: "#dd2222",   # red
    1: "#2255cc",    # blue
    2: "#9b30a0",    # purple
    3: "#1a1a1a",    # black
    4: "#2eaa2e",    # green
    5: "#e87d20",    # orange
    6: "#dd2222",    # red
    7: "#2255cc",    # blue
    8: "#9b30a0",    # purple
    9: "#1a1a1a",    # black
    10: "#2eaa2e",   # green
    11: "#e87d20",   # orange
}

MINUTE_HIGHLIGHT_COLORS = {
    5: HOUR_COLORS[1],
    10: HOUR_COLORS[2],
    15: HOUR_COLORS[3],
    20: HOUR_COLORS[4],
    25: HOUR_COLORS[5],
    30: HOUR_COLORS[6],
    35: HOUR_COLORS[7],
    40: HOUR_COLORS[8],
    45: HOUR_COLORS[9],
    50: HOUR_COLORS[10],
    55: HOUR_COLORS[11],
    60: HOUR_COLORS[12],
}

HOUR_HAND_COLOR = "#cc2222"
MINUTE_HAND_COLOR = "#1a1a6e"
BEZEL_COLOR = "#d8d8d8"
FACE_COLOR = "#ffffff"
MINUTE_DOT_COLOR = "#333333"
MINUTE_NUMBER_COLOR = "#666666"
QUADRANT_LABEL_COLOR = "#888888"
CENTER_HUB_COLOR = "#33aa33"
CENTER_HUB_OUTLINE_COLOR = "#228822"

FONTS_DIRECTORY = Path(__file__).parent / "fonts"


def _polar_to_cartesian(angle_degrees, radius):
    """Convert angle (0 = 12 o'clock, clockwise) and radius to (x, y)."""
    angle_radians = math.radians(angle_degrees - 90)
    x = CENTER + radius * math.cos(angle_radians)
    y = CENTER + radius * math.sin(angle_radians)
    return x, y


def _load_font(bold=False, size=16):
    """Load a TrueType font, falling back to default if unavailable."""
    try:
        if bold:
            return ImageFont.truetype("arialbd.ttf", size)
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default(size)


def _draw_bezel(draw):
    bounding_box = [
        CENTER - BEZEL_RADIUS, CENTER - BEZEL_RADIUS,
        CENTER + BEZEL_RADIUS, CENTER + BEZEL_RADIUS,
    ]
    draw.ellipse(bounding_box, fill=BEZEL_COLOR, outline="#bbbbbb", width=2)


def _draw_face(draw):
    bounding_box = [
        CENTER - FACE_RADIUS, CENTER - FACE_RADIUS,
        CENTER + FACE_RADIUS, CENTER + FACE_RADIUS,
    ]
    draw.ellipse(bounding_box, fill=FACE_COLOR, outline="#cccccc", width=1)


def _draw_minute_dots(draw):
    for minute in range(MINUTES_PER_REVOLUTION):
        angle = minute * DEGREES_PER_MINUTE
        x, y = _polar_to_cartesian(angle, MINUTE_DOT_RADIUS)
        dot_box = [
            x - MINUTE_DOT_SIZE, y - MINUTE_DOT_SIZE,
            x + MINUTE_DOT_SIZE, y + MINUTE_DOT_SIZE,
        ]
        draw.ellipse(dot_box, fill=MINUTE_DOT_COLOR)


def _draw_minute_numbers(draw):
    regular_font = _load_font(bold=False, size=MINUTE_FONT_SIZE)
    bold_font = _load_font(bold=True, size=MINUTE_HIGHLIGHT_FONT_SIZE)

    for minute in range(1, MINUTES_PER_REVOLUTION + 1):
        angle = minute * DEGREES_PER_MINUTE
        x, y = _polar_to_cartesian(angle, MINUTE_NUMBER_RADIUS)

        is_highlight = minute % 5 == 0
        if is_highlight:
            color = MINUTE_HIGHLIGHT_COLORS[minute]
            font = bold_font
        else:
            color = MINUTE_NUMBER_COLOR
            font = regular_font

        draw.text(
            (x, y), str(minute),
            fill=color, font=font, anchor="mm",
        )


def _draw_hour_numbers(draw):
    font = _load_font(bold=True, size=HOUR_FONT_SIZE)

    for hour in range(1, 13):
        angle = hour * DEGREES_PER_HOUR
        x, y = _polar_to_cartesian(angle, HOUR_NUMBER_RADIUS)
        color = HOUR_COLORS[hour]

        draw.text(
            (x, y), str(hour),
            fill=color, font=font, anchor="mm",
        )


def _draw_quadrant_labels(image):
    """Draw rotated quadrant labels using separate rotated text images."""
    labels = {
        0: "O'clock",
        90: "Quarter Past",
        180: "Half Past",
        270: "Quarter To",
    }
    font = _load_font(bold=False, size=QUADRANT_FONT_SIZE)

    for angle, label in labels.items():
        bounding_box = font.getbbox(label)
        text_width = bounding_box[2] - bounding_box[0]
        text_height = bounding_box[3] - bounding_box[1]

        padding = 8
        text_image = Image.new("RGBA", (text_width + padding * 2, text_height + padding * 2), (0, 0, 0, 0))
        text_draw = ImageDraw.Draw(text_image)
        text_draw.text((padding, padding), label, fill=QUADRANT_LABEL_COLOR, font=font)

        # Rotate text to be readable: 0° stays upright, 90° rotates CW,
        # 180° and 270° are flipped to remain readable from outside the clock
        upside_down_threshold = 90
        if upside_down_threshold < angle < 270 + upside_down_threshold:
            rotation_angle = -(angle - 180)
        else:
            rotation_angle = -angle
        rotated = text_image.rotate(rotation_angle, expand=True, resample=Image.BICUBIC)

        x, y = _polar_to_cartesian(angle, QUADRANT_LABEL_RADIUS)
        paste_x = int(x - rotated.width / 2)
        paste_y = int(y - rotated.height / 2)
        image.paste(rotated, (paste_x, paste_y), rotated)


def _draw_hand_shape(draw, center_x, half_width, top_y, bottom_y, color):
    """Draw the rounded-rectangle shape of a clock hand."""
    cap_radius = half_width
    draw.rectangle(
        [center_x - half_width, top_y + cap_radius,
         center_x + half_width, bottom_y - cap_radius],
        fill=color,
    )
    draw.ellipse(
        [center_x - half_width, top_y,
         center_x + half_width, top_y + cap_radius * 2],
        fill=color,
    )
    draw.ellipse(
        [center_x - half_width, bottom_y - cap_radius * 2,
         center_x + half_width, bottom_y],
        fill=color,
    )


def _draw_hand(image, angle_degrees, length, width, color):
    """Draw a clock hand rotated to the given angle."""
    hand_total_height = length + HAND_TAIL_LENGTH
    hand_image_size = (hand_total_height + width) * 2
    hand_center = hand_image_size // 2

    hand_image = Image.new("RGBA", (hand_image_size, hand_image_size), (0, 0, 0, 0))
    hand_draw = ImageDraw.Draw(hand_image)

    half_width = width // 2
    top_y = hand_center - length
    bottom_y = hand_center + HAND_TAIL_LENGTH
    cap_radius = half_width

    _draw_hand_shape(hand_draw, hand_center, half_width + HAND_BORDER_WIDTH,
                     top_y - HAND_BORDER_WIDTH, bottom_y + HAND_BORDER_WIDTH, "white")
    _draw_hand_shape(hand_draw, hand_center, half_width, top_y, bottom_y, color)

    rotated_hand = hand_image.rotate(-angle_degrees, center=(hand_center, hand_center),
                                     resample=Image.BICUBIC, expand=False)

    paste_x = CENTER - hand_center
    paste_y = CENTER - hand_center
    image.paste(rotated_hand, (paste_x, paste_y), rotated_hand)


def _draw_center_hub(draw):
    hub_box = [
        CENTER - CENTER_HUB_RADIUS, CENTER - CENTER_HUB_RADIUS,
        CENTER + CENTER_HUB_RADIUS, CENTER + CENTER_HUB_RADIUS,
    ]
    draw.ellipse(hub_box, fill=CENTER_HUB_COLOR, outline=CENTER_HUB_OUTLINE_COLOR, width=2)


def _compute_hour_angle(hours, minutes):
    """Compute hour hand angle accounting for minutes past the hour."""
    hour_12 = hours % 12
    return hour_12 * DEGREES_PER_HOUR + minutes * (DEGREES_PER_HOUR / MINUTES_PER_REVOLUTION)


def _compute_minute_angle(minutes):
    """Compute minute hand angle."""
    return minutes * DEGREES_PER_MINUTE


def render_clock(hours, minutes):
    """Render a children's learning clock for the given time.

    Returns a PIL Image.
    """
    image = Image.new("RGBA", (IMAGE_SIZE, IMAGE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    _draw_bezel(draw)
    _draw_face(draw)
    _draw_minute_dots(draw)
    _draw_minute_numbers(draw)
    _draw_hour_numbers(draw)

    hour_angle = _compute_hour_angle(hours, minutes)
    minute_angle = _compute_minute_angle(minutes)

    _draw_hand(image, hour_angle, HOUR_HAND_LENGTH, HOUR_HAND_WIDTH,
               HOUR_HAND_COLOR)
    _draw_hand(image, minute_angle, MINUTE_HAND_LENGTH, MINUTE_HAND_WIDTH,
               MINUTE_HAND_COLOR)

    _draw_center_hub(draw)

    return image
