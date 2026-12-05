from pathlib import Path

from .canvas import Canvas

canvas = Canvas(width=200, height=200)

round_number = 0


def save_round():
    """Save the current canvas as a numbered iteration."""

    global round_number

    round_number += 1

    output_path = Path("output") / f"round_{round_number:03d}.png"

    canvas.save(output_path)

    print(f"[Canvas] Saved iteration {round_number}: {output_path}")

    return output_path