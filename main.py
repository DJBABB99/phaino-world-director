from fastapi import FastAPI, WebSocket
import json

app = FastAPI()

# This is a mock rule checker for your world
CURRENT_REALM_METADATA = {"tag": "#Medieval", "tonal_rigidity": "Strict"}

@app.websocket("/world-director")
async def world_director_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        request_data = json.loads(data)
        user_prompt = request_data.get("prompt", "")
        
        # Lore Enforcement Check: If someone asks for a laser in a medieval world, swap it
        resolved_asset = user_prompt
        if "#Medieval" in CURRENT_REALM_METADATA["tag"] and "laser" in user_prompt.lower():
            resolved_asset = "experimental steam-driven medieval crossbow"
            guardrail_notice = "Lore Conflict Resolved: Substituted with tonal equivalent."
        else:
            guardrail_notice = "Passed validation."

        # Send instructions back to Unreal Engine
        response_payload = {
            "action": "spawn_asset",
            "asset_name": resolved_asset,
            "transform": {"x": 300.0, "y": 0.0, "z": 0.0},
            "status": guardrail_notice
        }
        
        await websocket.send_text(json.dumps(response_payload))