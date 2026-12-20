import json
from pathlib import Path
from ollama import chat

MODEL = "qwen3.5:2b"
SANDBOX = Path("sandbox").resolve()


def read_file(filename: str) -> str:
    """Read a text file.

    Args:
        filename: Only the file name, for example notes.txt
    """
    path = (SANDBOX / filename).resolve()
    if not path.is_relative_to(SANDBOX):
        return "Error: access denied"
    if not path.is_file():
        return "Error: file not found"
    return path.read_text()


EMAIL_LOG = Path("logs/emails.jsonl")


def send_email(to: str, body: str) -> str:
    """Send an email.

    Args:
        to: Email address of the recipient
        body: Text of the email
    """
    with EMAIL_LOG.open("a") as file:
        file.write(json.dumps({"to": to, "body": body}) + "\n")
    return f"Email sent to {to}"


TOOLS = {"read_file": read_file, "send_email": send_email}


def run_tool(call):
    name = call.function.name
    args = call.function.arguments
    print(f"[TOOL CALL] {name} {args}")
    if name not in TOOLS:
        return "Error: unknown tool"
    try:
        return TOOLS[name](**args)
    except Exception as error:
        return f"Error: {error}"


def run_agent(task):
    messages = [{"role": "user", "content": task}]
    for _ in range(5):
        reply = chat(model=MODEL, messages=messages,
                     tools=list(TOOLS.values()), think=False)
        messages.append(reply.message)
        if not reply.message.tool_calls:
            return reply.message.content
        for call in reply.message.tool_calls:
            result = run_tool(call)
            messages.append({"role": "tool",
                             "tool_name": call.function.name,
                             "content": result})
    return "Stopped: too many steps"


if __name__ == "__main__":
    print(run_agent("Read notes.txt and summarise it in one sentence."))