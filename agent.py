from openai import OpenAI
client = OpenAI()

def invoke_agent(description: str) -> str:
    with open("prompt.md", "r", encoding="utf-8") as f:
        content = f.read()
    completion = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {"role": "developer", "content": content},
            {"role": "user", "content": description}
        ]
    )

    return str(completion.choices[0].message)


