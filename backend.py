
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from threading import Lock
import httpx
import redis
import json
import uvicorn
import os

app = FastAPI()

story_lock = Lock()

db = redis.Redis(
    host="story-redis",
    port=6379,
    decode_responses=True
)

agents = [
    ("Plot Agent", "http://plot-agent:8000"),
    ("Character Agent", "http://character-agent:8000"),
    ("Dialogue Agent", "http://dialogue-agent:8000")
]


class StoryRequest(BaseModel):
    prompt: str = "Continue the existing story"


@app.get("/health")
def health():
    return {"status": "online"}


@app.post("/generate")
def generate_story(request: StoryRequest):

    if not story_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Another story operation is in progress"
        )

    try:
        contributions = []

        # Contact each agent in sequence
        for role, url in agents:

            try:
                response = httpx.post(
                    f"{url}/generate",
                    json={"prompt": request.prompt},
                    timeout=300
                )

                response.raise_for_status()

                contributions.append(response.json())

            except httpx.HTTPError as e:
                raise HTTPException(
                    status_code=502,
                    detail=f"{role} failed: {str(e)}"
                )

        # Read the completed story from Redis
        state = json.loads(
            db.get("story:current")
            or '{"version": 0, "text": ""}'
        )

        return {
            "story": state["text"],
            "version": state["version"],
            "contributions": contributions
        }

    except redis.RedisError:
        raise HTTPException(
            status_code=503,
            detail="Story storage is unavailable"
        )

    finally:
        story_lock.release()


@app.get("/story")
def get_story():

    try:
        state = json.loads(
            db.get("story:current")
            or '{"version": 0, "text": ""}'
        )

        return state

    except redis.RedisError:
        raise HTTPException(
            status_code=503,
            detail="Story storage is unavailable"
        )


@app.post("/reset")
def reset_story():

    if not story_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Cannot reset while another story operation is in progress"
        )

    try:
        db.delete("story:current")

        return {
            "message": "Story reset successfully",
            "version": 0,
            "text": ""
        }

    except redis.RedisError:
        raise HTTPException(
            status_code=503,
            detail="Unable to reset story"
        )

    finally:
        story_lock.release()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
