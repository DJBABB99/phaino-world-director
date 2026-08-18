from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import requests

app = FastAPI()

# Select your free provider configuration
# Example using Groq (OpenAI-compatible endpoint)
API_URL = "https://api.groq.com/openai/v1/chat/completions"
API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL_NAME = "llama-3.3-70b-versatile"

class PromptRequest(BaseModel):
    prompt: str

def query_llm_agent(system_prompt: str, user_prompt: str) -> str:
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
    response = requests.post(API_URL, json=payload, headers=headers)
    if response.status_code != 200:
        raise Exception(f"API Error: {response.text}")
    return response.json()["choices"][0]["message"]["content"]

@app.post("/director")
async def world_director_pipeline(request: PromptRequest):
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

        return {
            "status": "success",
            "user_prompt": request.prompt,
            "agent_sequence": {
                "intent": intent_res,
                "lore": lore_res,
                "pcg_instructions": layout_res
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
