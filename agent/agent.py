from openai import OpenAI
client = OpenAI()

with open("agent/prompt.md", "r", encoding="utf-8") as f:
    content = f.read()

def invoke_agent(description: str) -> str:
    completion = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "developer", "content": content}, 
        {"role": "user", "content": description}
    ]
    )
    return str(completion.choices[0].message.content)
