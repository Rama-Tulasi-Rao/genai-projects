import os

from dotenv import load_dotenv
from openai import OpenAI

import time
import httpx2
from openai import APIConnectionError, APIError, InternalServerError, RateLimitError


# 1. Read the values in .env
load_dotenv()

client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url=os.getenv("BASE_URL"),
    max_retries=0,
    timeout=30,
)

system_prompt = os.getenv("SYSTEM_PROMPT")

messages = [{"role":"system", "content":system_prompt}]
message_length = 6

price_in = float(os.getenv("PRICE_IN_PER_M","0"))
price_out = float(os.getenv("PRICE_OUT_PER_M","0"))

total_in = 0
total_out = 0

def stream_reply(history):
    for attempt in range(1,4):
        try:
            stream = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=history,
            temperature= 0.7,
            max_completion_tokens= 800,
            stream=True,
            stream_options={"include_usage":True}   
            )

            
            reply = ''
            usage = None
            
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    piece = chunk.choices[0].delta.content
                    print(piece, end ='', flush=True)
                    reply += piece
                if chunk.usage:
                    usage = chunk.usage
            print()
            return reply, usage
        except(RateLimitError, InternalServerError, APIConnectionError,httpx2.TransportError) as e:
            print(f"\n[{type(e).__name__}, attempt {attempt} of 3]")
            if attempt <3:
                time.sleep(2** attempt)
        except APIError as e:
            print(f"\n[API error: {e}]")
            break
    return None, None



while True:
    user_input = input("you>").strip()
    if user_input == "exit" :
        break
    
    if not user_input:
        continue
    
    messages.append({"role":"user", "content":user_input})

    print("ai> ", end="", flush=True)
    recent=([messages[0]] + messages[1:][-message_length:])
    reply, usage = stream_reply(recent)

    if reply is None:
        messages.pop()
        continue

    messages.append({"role":"assistant", "content":reply})

    if usage:
        total_in += usage.prompt_tokens
        total_out += usage.completion_tokens

        cost = total_in/1000000 * price_in + total_out /1000000 * price_out
        print(f"[this turn: in={usage.prompt_tokens} out={usage.completion_tokens}]")
        print(f"[session : in={total_in} out={total_out} cost=${cost:.6f}]")

