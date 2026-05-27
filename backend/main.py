from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from agent import run_pipeline

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["POST"],
    allow_headers=["*"],
)


class ValidateRequest(BaseModel):
    idea: str


@app.post("/api/validate")
async def validate(req: ValidateRequest):
    return EventSourceResponse(run_pipeline(req.idea))
