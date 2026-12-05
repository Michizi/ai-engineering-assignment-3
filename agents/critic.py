
import os
from io import BytesIO

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.adk.models.lite_llm import LiteLlm
from google.genai import types
from google.adk.tools import exit_loop

from canvas.shared_canvas import canvas


load_dotenv()

model = LiteLlm(
    model="openai/jwwqblcgkizlhxjjbkcp",
    api_base="https://api.lehmus-ai.oulu.fi/v1",
    api_key=os.environ["LEHMUS_API_KEY"],
)


def include_current_canvas(
    callback_context: CallbackContext,
    llm_request: LlmRequest,
) -> LlmResponse | None:
    """Attach the latest canvas image to the Critic's model request."""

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
                    text="Inspect this actual canvas image when evaluating "
                         "the drawing. Do not rely solely on its description."
                ),
                image_part,
            ],
        )
    )

    print("[Critic] Attached current canvas image to model request.")

    return None


critic_agent = LlmAgent(
    name="critic",
    model=model,
    description="Evaluates drawings and provides actionable feedback.",
    instruction="""
You are an art critic evaluating a drawing created by another AI agent.

You will receive the original drawing task and an image of the current canvas.

Evaluate the drawing based on:

1. Task completion: Are all requested elements present?
2. Composition: Are objects positioned and sized appropriately?
3. Visual clarity: Can the objects and scene be easily understood?
4. Detail: Are there opportunities to improve the drawing?
5. Coherence: Do the colors, shapes, and elements work together?

Be constructive and specific. Suggest changes that can realistically
be implemented using basic geometric drawing tools.

Return your evaluation in this exact structure:

DECISION: CONTINUE or STOP

STRENGTHS:
- List the successful aspects of the drawing.

ISSUES:
- List the most important weaknesses, if any.

NEXT ACTIONS:
- Give specific instructions for improving the drawing.

Use CONTINUE if meaningful improvements are still needed.
Use STOP if the drawing satisfies the original task and is good enough.

Do not suggest changes merely for the sake of making changes.

IMPORTANT:
    - If DECISION is CONTINUE, provide actionable feedback.
    - If DECISION is STOP, you MUST call the exit_loop tool.
    - Only call exit_loop when the drawing satisfies the original task.
    
""",
    before_model_callback=include_current_canvas,
    tools=[exit_loop],
)
