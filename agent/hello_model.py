from ollama import chat

reply = chat(
    model="qwen3.5:2b",
    messages=[{"role": "user", "content": "In one sentence, what is a firewall?"}],
    think=False,
)
print(reply.message.content)