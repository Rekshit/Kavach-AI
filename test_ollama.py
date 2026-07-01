from ollama import Client

client = Client(host="http://127.0.0.1:11434")

response = client.chat(
    model="qwen3:8b",
    messages=[
        {
            "role": "user",
            "content": "Reply with exactly: Hello Rekshit"
        }
    ]
)

print(response["message"]["content"])