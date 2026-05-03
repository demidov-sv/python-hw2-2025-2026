import json
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import uvicorn
import time
import asyncio
import json
import redis
app = FastAPI()
 
@app.get("/")
def read_root():
    html_content = "<h2>Hello </h2>"
    return HTMLResponse(content=html_content)

@app.post("/process")
async def process():
    time.sleep(2)
    return {'status': 'done'}

r = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)
@app.post("/process_broker")
async def process_broker(task: dict = None):
    task_id = task.get("request_id")  # уникальный ID задачи
    task_data = {"task_id": task_id}
    r.lpush("task_queue", json.dumps(task_data))
    return {"status": "accepted", "task_id": task_id}

if __name__ == "__main__":
    uvicorn.run(app,  port=1000)