from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import requests
import traceback

app = FastAPI(title="Phaino World Director")

# Allow Unreal (and browser testing) to talk to it
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_URL = "https://api.groq.com/openai/v1/chat/completions"
API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL_NAME = "llama-3.3-70b-versatile"

class PromptRequest(BaseModel):
    prompt: str

def query_llm_agent(system_prompt: str, user_prompt: str) -> str:
    if not API_KEY:
        return "[GROQ_API_KEY missing – skipping real LLM call]"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.3
    }
    response = requests.post(API_URL, json=payload, headers=headers, timeout=30)
    if response.status_code != 200:
        raise Exception(f"Groq API Error {response.status_code}: {response.text}")
    return response.json()["choices"][0]["message"]["content"]

@app.get("/")
async def root():
    return {"status": "Phaino World Director is alive"}

@app.post("/director")
async def world_director_pipeline(request: PromptRequest):
    print("\n" + "="*60)
    print("PROMPT RECEIVED FROM UNREAL:")
    print(request.prompt)
    print("="*60 + "\n")

    try:
        # Micro-Agent 1: Intent Interpreter
        intent_sys = "You are the PhainoVR Intent Interpreter. Extract the biome, lighting, and core objects from the user prompt into structured tags."
        intent_res = query_llm_agent(intent_sys, request.prompt)

        # Micro-Agent 2: Lore Validator
        lore_sys = "You are the PhainoVR Lore Validator. Ensure the request matches atmospheric rules. Output validation status."
        lore_res = query_llm_agent(lore_sys, f"Validate this intent: {intent_res}")

        # Micro-Agent 3: Layout Orchestrator
        layout_sys = "You are the PhainoVR Layout Orchestrator. Map the validated world description into PCG layer instructions (Layer 1 meshes, Layer 2 parameters)."
        layout_res = query_llm_agent(layout_sys, f"Generate PCG stack for: {lore_res}")

        result = {
            "status": "success",
            "user_prompt": request.prompt,
            "agent_sequence": {
                "intent": intent_res,
                "lore": lore_res,
                "pcg_instructions": layout_res
            }
        }
        print("PIPELINE SUCCESS")
        return result

    except Exception as e:
        error_msg = f"{str(e)}\n{traceback.format_exc()}"
        print("PIPELINE ERROR:", error_msg)
        raise HTTPException(status_code=500, detail=str(e))
