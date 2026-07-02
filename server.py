from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import json

# ১. একটি FastAPI অ্যাপ অবজেক্ট তৈরি করা
app = FastAPI()

# ২. অনলাইনে থাকা ডিভাইসগুলোর কানেকশন ট্র্যাক করার ডিকশনারি
active_connections = {}

# ৩. ওয়েবsocket এন্ডপয়েন্ট তৈরি (এখানেই অ্যান্ড্রয়েড ফোনগুলো কানেক্ট হবে)
@app.websocket("/ws/{device_id}")
async def websocket_endpoint(websocket: WebSocket, device_id: str):
    await websocket.accept() # ফোনের কানেকশন রিকোয়েস্ট গ্রহণ করা
    active_connections[device_id] = websocket # ডিকশনারিতে ডিভাইসের আইডি ও কানেকশন সেভ করা
    print(f"ডিভাইস যুক্ত হয়েছে: {device_id}")

    try:
        while True:
            # ফোন থেকে কোনো মেসেজ (SDP বা ICE) আসলে তা রিসিভ করা
            raw_data = await websocket.receive_text()
            message = json.loads(raw_data)

            target_id = message.get("target_id") # কার কাছে মেসেজ যাবে
            payload = message.get("payload")     # কি মেসেজ যাবে

            # টার্গেট ডিভাইসটি অনলাইন থাকলে তাকে ডেটা ফরোয়ার্ড বা পাস করে দেওয়া
            if target_id in active_connections:
                await active_connections[target_id].send_text(json.dumps({
                    "sender_id": device_id,
                    "payload": payload
                }))
    except WebSocketDisconnect:
        # কোনো ফোন ডিসকানেক্ট বা বন্ধ হয়ে গেলে লিস্ট থেকে মুছে ফেলা
        if device_id in active_connections:
            del active_connections[device_id]
        print(f"ডিভাইস বিচ্ছিন্ন হয়েছে: {device_id}")