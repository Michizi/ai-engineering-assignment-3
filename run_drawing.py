
import asyncio
import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.agent import root_agent


APP_NAME = "lighthouse_drawing"
USER_ID = "drawing_user"


def event_to_dict(event):
    """Convert an ADK event into JSON-compatible data."""
    return event.model_dump(mode="json", exclude_none=True)


def describe_event(event):
    """Print a readable summary of an ADK event."""

    if not event.content or not event.content.parts:
        return

    for part in event.content.parts:
        if part.text:
            print(f"\n[{event.author}]: {part.text}")

        if part.function_call:
            call = part.function_call
            print(f"\n[{event.author}] Tool call: {call.name}")
            print(json.dumps(call.args, indent=2, default=str))

        if part.function_response:
            response = part.function_response
            print(f"\n[{event.author}] Tool result: {response.name}")
            print(json.dumps(response.response, indent=2, default=str))


async def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_id = str(uuid4())

    logs_dir = Path("logs")
    logs_dir.mkdir(parents=True, exist_ok=True)

    log_path = logs_dir / f"conversation_{timestamp}.json"

    session_service = InMemorySessionService()

    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id,
    )

    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    print("Lighthouse drawing system")
    print("-------------------------")

    prompt = input("Enter your drawing prompt: ").strip()

    if not prompt:
        print("No prompt provided. Exiting.")
        return

    log_data = {
        "app_name": APP_NAME,
        "session_id": session_id,
        "started_at": datetime.now().astimezone().isoformat(),
        "prompt": prompt,
        "events": [],
    }

    message = types.Content(
        role="user",
        parts=[types.Part.from_text(text=prompt)],
    )

    print("\nStarting drawing workflow...")

    try:
        async for event in runner.run_async(
            user_id=USER_ID,
            session_id=session_id,
            new_message=message,
        ):
            log_data["events"].append(event_to_dict(event))
            describe_event(event)

    except Exception as error:
        log_data["error"] = repr(error)
        raise

    finally:
        log_data["finished_at"] = datetime.now().astimezone().isoformat()

        with log_path.open("w", encoding="utf-8") as file:
            json.dump(log_data, file, indent=2, ensure_ascii=False)

        print(f"\n[Logger] Conversation saved to: {log_path}")


if __name__ == "__main__":
    asyncio.run(main())
