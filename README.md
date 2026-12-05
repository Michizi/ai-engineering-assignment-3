# Multi-Agent AI Drawing System

## Overview

This project implements a multi-agent drawing system using Google's Agent Development Kit (ADK). Two AI agents collaborate to create and iteratively improve a digital drawing:

- **Painter:** Creates and modifies drawings using Python-based drawing tools.
- **Critic:** Evaluates the current drawing, identifies weaknesses, and provides actionable feedback to the Painter.

The agents use Gemma 4 31B through the Lehmus AI API provided by the University of Oulu.

The drawing process is iterative. The Painter creates an image, the Critic evaluates it, and the Painter uses the feedback to improve the result. The process terminates when the Critic considers the drawing satisfactory or when the maximum iteration limit is reached.

## Requirements

- Python 3.11 or newer
- Google ADK 2.14.1
- LiteLLM 1.109.1
- Pillow 13.0.0
- python-dotenv
- Access to the Lehmus AI API (university network or VPN)
- A valid Lehmus API key

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API access

Create a `.env` file in the project root:

```env
LEHMUS_API_KEY=your_api_key_here
```

The application loads this key using `python-dotenv`.

Make sure `.env` is excluded from version control. Never commit API keys to the repository.

## Running the application

The project supports two ways of running the drawing system.

### Interactive ADK interface

```bash
adk run agents
```

This starts an interactive session where drawing prompts can be submitted directly.

### Drawing runner with conversation logging

```bash
python run_drawing.py
```

The runner asks for a drawing prompt, executes the multi-agent workflow, and saves the complete ADK event history as a JSON file in the `logs/` directory.

## Project structure

```text
Assignment 3/
│
├── agents/
│   ├── __init__.py
│   ├── agent.py
│   ├── painter.py
│   ├── critic.py
│   └── orchestrator.py
│
├── canvas/
│   ├── __init__.py
│   ├── canvas.py
│   └── shared_canvas.py
│
├── tools/
│   ├── __init__.py
│   └── drawing_tools.py
│
├── output/
│   ├── round_001.png
│   └── ...
│
├── logs/
│   └── conversation_*.json
│
├── run_drawing.py
├── requirements.txt
├── .env
└── .gitignore
```

## Architecture and design pattern

The system uses a collaborative multi-agent architecture orchestrated through ADK's `LoopAgent`.

The workflow consists of two agents executed sequentially:

1. Painter creates or modifies the drawing.
2. Critic evaluates the resulting image and decides whether further improvements are necessary.

If the Critic decides that the drawing is satisfactory, it invokes ADK's `exit_loop` tool to terminate the workflow. Otherwise, the next iteration begins with the Painter.

The loop has a maximum of 30 iterations to prevent indefinite execution.

### Painter agent

The Painter is responsible for creating the drawing.

It receives the user's original prompt and has access to the current canvas image through a `before_model_callback`. This allows it to inspect its own work before deciding what to draw next.

The Painter uses four drawing tools:

| Tool | Purpose |
|---|---|
| `draw_rectangle` | Draws rectangular shapes |
| `draw_line` | Draws straight lines |
| `draw_circle` | Draws circular or elliptical shapes |
| `draw_brush` | Draws continuous strokes through multiple points |

The drawing tools operate on a shared Pillow canvas.

After the Painter completes its turn, an `after_agent_callback` automatically saves the current canvas as a numbered PNG file.

### Critic agent

The Critic evaluates the drawing against the original user prompt.

It receives the actual rendered canvas image through its own `before_model_callback`, rather than relying exclusively on the Painter's textual description.

The Critic evaluates:

- Task completion
- Composition
- Visual clarity
- Level of detail
- Overall visual coherence

It provides structured feedback consisting of:

- Decision (`CONTINUE` or `STOP`)
- Strengths
- Issues
- Recommended next actions

When the drawing is satisfactory, the Critic invokes `exit_loop` to terminate the workflow.

### Shared canvas

Both agents access the same Canvas instance through `canvas/shared_canvas.py`.

The Canvas class uses Pillow to create and manipulate a 200 × 200 RGB image.

Sharing the canvas ensures that the Critic evaluates the same drawing that the Painter modifies.

### Visual feedback

Both agents use ADK's `before_model_callback` to attach the current canvas image to their model requests.

The image is serialized into PNG bytes using `BytesIO` and converted into a `google.genai.types.Part` with the MIME type `image/png`.

This allows the multimodal model to visually inspect the drawing.

### Iteration management

The shared canvas module maintains an iteration counter.

After each completed Painter turn, the saving callback increments the counter and saves the image using the following naming convention:

```text
output/round_001.png
output/round_002.png
output/round_003.png
```

This preserves the drawing from every iteration, making it possible to compare the changes made throughout the workflow.

## Conversation logging

The `run_drawing.py` script uses ADK's `Runner` and asynchronous event stream to record the execution.

Each event is serialized into JSON and stored in the `logs/` directory.

The log contains information such as:

- Original user prompt
- Agent responses
- Function calls and arguments
- Function responses
- Agent identities
- Invocation IDs and timestamps
- Model usage metadata
- Loop termination events

This provides a record of the collaboration between the agents and allows the drawing process to be analyzed afterwards.

## Observations

During development and testing, several observations were made:

1. **Multimodal input is important.** Providing the actual canvas image allows the agents to evaluate visual properties that would be difficult to communicate through text alone.

2. **Specific feedback produces actionable improvements.** The Critic can identify individual weaknesses, such as insufficient rock detail or a lack of water reflections, and suggest modifications using the available drawing tools.

3. **The agents have complementary responsibilities.** Separating drawing and evaluation prevents the Critic from modifying the image it is supposed to assess.

4. **Iterations do not always need to reach the maximum limit.** The Critic can terminate the process as soon as the drawing satisfies the original task.

5. **The drawing tools influence the resulting style.** Since the Painter primarily uses basic geometric shapes and lines, the resulting images tend to have a simplified, geometric appearance.

6. **Tool instructions need to match available capabilities.** During development, the Painter occasionally attempted to call a removed saving tool. Removing outdated instructions prevented unnecessary failed tool calls.

## Limitations

- The canvas resolution is fixed at 200 × 200 pixels.
- Drawing capabilities are limited to the available geometric drawing tools.
- The quality of the final result depends on the model's ability to interpret images and generate appropriate tool calls.
- The Critic's assessment is subjective and may terminate the workflow even when further improvements are possible.
- Each execution uses an in-memory ADK session; conversation logs are persisted separately as JSON files.

## Technologies used

- Python
- Google Agent Development Kit (ADK)
- LiteLLM
- Gemma 4 31B
- Pillow
- Google Gen AI types
- JSON
