import os
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from openai import APIError, OpenAI
from pydantic import BaseModel, Field

load_dotenv()
client = OpenAI(api_key=os.getenv("API_KEY"), base_url=os.getenv("BASE_URL"), timeout=30)
app = FastAPI()


class Message(BaseModel):
    role: Literal["user", "assistant"]        # the browser can't send "system"
    content: str = Field(max_length=8000)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=7)


@app.get("/")
def home():
    return FileResponse("index.html")


@app.post("/chat")
def chat(request: ChatRequest):
    messages = [{"role": "system", "content": os.getenv("SYSTEM_PROMPT")}]
    messages += [m.model_dump() for m in request.messages]

    try:
        stream = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=messages,
            max_completion_tokens=800,
            stream=True,
        )
    except APIError as e:
        print(e)                               # details stay on the server
        raise HTTPException(502, "The AI service failed. Try again.")

    def generate():
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    return StreamingResponse(generate(), media_type="text/plain")