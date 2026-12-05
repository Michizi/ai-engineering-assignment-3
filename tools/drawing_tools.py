
from pathlib import Path

from canvas import Canvas


def create_drawing_tools(canvas: Canvas):
    """Create drawing tools bound to a shared Canvas instance."""

    def validate_color(color: list[int]) -> str | None:
        """Validate an RGB color."""

        if len(color) != 3:
            return "Error: Color must contain exactly three RGB values."

        if any(
            not isinstance(c, int) or isinstance(c, bool) or not 0 <= c <= 255
            for c in color
        ):
            return "Error: RGB values must be integers between 0 and 255."

        return None

    def validate_coordinates(*coordinates: int) -> str | None:
        """Validate coordinates without requiring them to be on the canvas."""

        limit = max(canvas.width, canvas.height) * 10

        if any(
            not isinstance(c, int) or isinstance(c, bool)
            for c in coordinates
        ):
            return "Error: Coordinates must be integers."

        if any(abs(c) > limit for c in coordinates):
            return f"Error: Coordinates cannot exceed +/-{limit}."

        return None

    def validate_width(width: int) -> str | None:
        """Validate line or brush thickness."""

        if not isinstance(width, int) or isinstance(width, bool):
            return "Error: Width must be an integer."

        if not 1 <= width <= 30:
            return "Error: Width must be between 1 and 30."

        return None

    def draw_rectangle(
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        color: list[int],
    ) -> str:
        """
        Draw a filled rectangle.

        Args:
            x1: Left coordinate.
            y1: Top coordinate.
            x2: Right coordinate.
            y2: Bottom coordinate.
            color: RGB color as [red, green, blue].
        """

        error = validate_coordinates(x1, y1, x2, y2) or validate_color(color)
        if error:
            return error

        if x1 > x2 or y1 > y2:
            return "Error: Rectangle coordinates are reversed."

        canvas.draw.rectangle(
            (x1, y1, x2, y2),
            fill=tuple(color),
        )

        return f"Successfully drew rectangle from ({x1}, {y1}) to ({x2}, {y2})."

    def draw_line(
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        color: list[int],
        width: int = 1,
    ) -> str:
        """
        Draw a line between two points.

        Args:
            x1: Starting X coordinate.
            y1: Starting Y coordinate.
            x2: Ending X coordinate.
            y2: Ending Y coordinate.
            color: RGB color as [red, green, blue].
            width: Line thickness in pixels.
        """

        error = (
            validate_coordinates(x1, y1, x2, y2)
            or validate_color(color)
            or validate_width(width)
        )
        if error:
            return error

        canvas.draw.line(
            (x1, y1, x2, y2),
            fill=tuple(color),
            width=width,
        )

        return f"Successfully drew line from ({x1}, {y1}) to ({x2}, {y2})."

    def draw_circle(
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        color: list[int],
    ) -> str:
        """
        Draw a filled circle or ellipse.

        Args:
            x1: Left coordinate.
            y1: Top coordinate.
            x2: Right coordinate.
            y2: Bottom coordinate.
            color: RGB color as [red, green, blue].
        """

        error = validate_coordinates(x1, y1, x2, y2) or validate_color(color)
        if error:
            return error

        if x1 > x2 or y1 > y2:
            return "Error: Circle coordinates are reversed."

        canvas.draw.ellipse(
            (x1, y1, x2, y2),
            fill=tuple(color),
        )

        return f"Successfully drew ellipse inside ({x1}, {y1}, {x2}, {y2})."

    def draw_brush(
        points: list[list[int]],
        color: list[int],
        width: int = 1,
    ) -> str:
        """
        Draw a continuous stroke through multiple points.

        Args:
            points: List of [x, y] coordinate pairs.
            color: RGB color as [red, green, blue].
            width: Brush thickness in pixels.
        """

        error = validate_color(color) or validate_width(width)
        if error:
            return error

        if len(points) < 2:
            return "Error: At least two points are required."

        for point in points:
            if len(point) != 2:
                return "Error: Each point must contain exactly [x, y]."

            error = validate_coordinates(*point)
            if error:
                return error

        canvas.draw.line(
            [tuple(point) for point in points],
            fill=tuple(color),
            width=width,
            joint="curve",
        )

        return f"Successfully drew brush stroke through {len(points)} points."

    return [
        draw_rectangle,
        draw_line,
        draw_circle,
        draw_brush,
    ]
