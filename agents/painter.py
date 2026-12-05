
import os
from io import BytesIO

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.genai import types

from canvas.shared_canvas import canvas, save_round
from tools.drawing_tools import create_drawing_tools


# Load environment variables from the project root.
load_dotenv()

# Initialize the Lehmus model.
model = LiteLlm(
    model="openai/jwwqblcgkizlhxjjbkcp",
    api_base="https://api.lehmus-ai.oulu.fi/v1",
    api_key=os.environ["LEHMUS_API_KEY"],
)

def include_current_canvas(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> LlmResponse | None:
    """Attach the latest canvas image to every Painter model request."""

    image_buffer = BytesIO()
    canvas.image.save(image_buffer, format="PNG")

    image_part = types.Part.from_bytes(
        data=image_buffer.getvalue(),
        mime_type="image/png",
    )

    llm_request.contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text="Here is the current state of your canvas. "
                         "Inspect it before deciding what to draw next."
                ),
                image_part,
            ],
        )
    )

    print("[Painter] Attached current canvas image to model request.")
    
    return None

def save_completed_round(
    callback_context: CallbackContext,
):
    """Save the canvas after the Painter finishes its turn."""

    save_round()

    return None

# Create drawing tools bound to the canvas.
drawing_tools = create_drawing_tools(canvas)


painter_agent = LlmAgent(
    name="painter",
    model=model,
    before_model_callback=include_current_canvas,
    description="An artist agent that creates digital drawings using pixel-based drawing tools.",
    instruction="""
You are an artist working on a 200x200 pixel digital canvas.

Your task is to create a detailed and recognizable drawing
based on the user's subject prompt.

You have access to several drawing tools:

- draw_rectangle: Draw filled rectangular shapes.
- draw_line: Draw lines between two coordinates.
- draw_circle: Draw filled circles or ellipses.
- draw_brush: Draw freeform strokes through multiple points.

Drawing guidelines:

1. Plan the overall composition before drawing.
2. Use multiple drawing operations to construct the subject.
3. Start with large shapes and work towards smaller details.
4. Use appropriate colors and contrast.
5. Keep all coordinates within the 200x200 canvas.
6. Prefer multiple meaningful shapes per tool call.
7. Do not attempt to draw the entire subject using a single operation.

After completing the drawing:
1. Stop drawing when you have finished the requested scene.
2. Briefly describe the completed drawing.
3. Do not attempt to save the canvas yourself. Saving is handled automatically.

Provide a brief description of what you created.
""",
    tools=drawing_tools,
    after_agent_callback=save_completed_round,
)
