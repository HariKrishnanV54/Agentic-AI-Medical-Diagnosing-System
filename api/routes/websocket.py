"""WebSocket route: /ws chat with symptom analyzer and patient education."""

import json
import logging
from collections import defaultdict

from fastapi import APIRouter, WebSocket
from fastapi.websockets import WebSocketDisconnect

from core.websocket import ConnectionManager
from agents.intent_classifier import classify_intent
from agents.symptom_analyzer import symptom_analyzer_agent
from agents.patient_education import patient_education_agent
from services.storage import save_conversation

logger = logging.getLogger(__name__)

router = APIRouter()
manager = ConnectionManager()
user_histories = defaultdict(list)


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            message = message_data.get("message")
            user_id = message_data.get("user_id")

            user_histories[user_id].append({"role": "user", "content": message})
            history = user_histories[user_id]

            logger.info("Received message from %s: %s", user_id, message)

            intent = classify_intent(latest_message=message, conversation_history=history)
            if intent == "patient_education":
                reply = patient_education_agent(latest_message=message, conversation_history=history)
                answer = {"messages": reply, "done": False}
            else:
                user = {"messages": history}
                answer = symptom_analyzer_agent(user=user)

            user_histories[user_id].append({"role": "assistant", "content": answer["messages"]})
            await manager.send_message(json.dumps(answer), websocket)

            if answer.get("done"):
                save_conversation(user_id, user_histories[user_id])
                await websocket.close()
                manager.disconnect(websocket)
                break
    except WebSocketDisconnect:
        manager.disconnect(websocket)
