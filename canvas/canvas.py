
from pathlib import Path

from PIL import Image, ImageDraw


class Canvas:
    """A persistent digital drawing canvas."""

    def __init__(
        self,
        width: int = 200,
        height: int = 200,
        background: tuple[int, int, int] = (255, 255, 255),
    ):
        self.width = width
        self.height = height

        # Create an RGB image with the specified background.
        self.image = Image.new(
            "RGB",
            (self.width, self.height),
            background,
        )

        # Create a drawing interface for the image.
        self.draw = ImageDraw.Draw(self.image)

    @classmethod
    def load(cls, path: str | Path):
        """Load an existing image into a Canvas instance."""

        image = Image.open(path).convert("RGB")

        canvas = cls(image.width, image.height)
        canvas.image = image
        canvas.draw = ImageDraw.Draw(canvas.image)

        return canvas

    def save(self, path: str | Path) -> Path:
        """Save the current canvas as a PNG image."""

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        self.image.save(path, format="PNG")

        return path
