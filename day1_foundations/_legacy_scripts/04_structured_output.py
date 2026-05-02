"""
Module 04 — Structured output with Pydantic.

What we're teaching:
  - Real apps need TYPED data, not blobs of text.
  - Pydantic lets you define a schema; OpenAI's `parse()` forces the model to obey it.
  - If the model can't produce the shape, the API returns a refusal — no silent garbage.

Run:
    python day1_foundations/04_structured_output.py
"""

from openai import OpenAI
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()


class Person(BaseModel):
    name: str
    age: int
    city: str
    hobbies: list[str]


class Extraction(BaseModel):
    people: list[Person]
    summary: str


text = """
Alice is 30 years old, lives in Paris, and loves painting and rock climbing.
Her brother Bob, 27, moved to Tokyo last year. He's into photography and
playing guitar. Their cousin Chen, 42, still lives in Beijing and runs marathons.
"""

response = client.beta.chat.completions.parse(
    model="gpt-4o",
    messages=[
        {"role": "system", "content": "Extract the people mentioned in the text."},
        {"role": "user", "content": text},
    ],
    response_format=Extraction,
)

result: Extraction = response.choices[0].message.parsed

print(f"Summary: {result.summary}\n")
for p in result.people:
    print(f"  {p.name} ({p.age}) — {p.city}")
    print(f"    hobbies: {', '.join(p.hobbies)}")
