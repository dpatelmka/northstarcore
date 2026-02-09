import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from groq import Groq

# Initialize the App
app = FastAPI()

# 1. Allow your website to talk to this backend (CORS)
# REPLACE "*" with your actual website URL for better security later
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Initialize Groq Client
# We get the key from the environment variables (set in Vercel dashboard later)
client = Groq(
    api_key=os.environ.get({{ secrets.GROQ_KEY }}),
)

class Query(BaseModel):
    text: str

@app.get("/")
def read_root():
    return {"status": "NorthStar is Online"}

def stream_generator(prompt_text):
    try:
        stream = client.chat.completions.create(
            model="llama3-8b-8192", # or "llama3-70b-8192" for smarter/slower
            messages=[
                {
                    "role": "system",
                    "content": "You are NorthStar, an advanced AI used to write Advanced Math and Code. Be concise, professional, and helpful."
                },
                {
                    "role": "user",
                    "content": prompt_text
                }
            ],
            stream=True,
            max_tokens=1024,
        )

        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    except Exception as e:
        yield f"Error: {str(e)}"

@app.post("/chat")
def chat(q: Query):
    return StreamingResponse(stream_generator(q.text), media_type="text/plain")
