from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="AccounIDE Orchestrator API", version="1.0.0")

class TaskRequest(BaseModel):
    task_id: str
    payload: dict

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "orchestrator"}

@app.post("/tasks/dispatch")
def dispatch_task(request: TaskRequest):
    # TODO: Implement LangGraph task routing
    return {"status": "queued", "task_id": request.task_id}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
