from crewai import Agent, Task, Crew, LLM
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import os
import redis
import json
from threading import Lock

app = FastAPI()
lock = Lock()

db = redis.Redis(
    host="story-redis",
    port=6379,
    decode_responses=True
)

role = os.getenv("AGENT_ROLE", "Plot Agent")

goals = {
    "Plot Agent": "Develop the plot and introduce new events",
    "Character Agent": "Develop characters and their personalities",
    "Dialogue Agent": "Create natural dialogue between characters"
}

llm = LLM(
    model="gemini/gemini-3.5-flash-lite",
    api_key=os.environ["GEMINI_API_KEY"]
)

class StoryRequest(BaseModel):
    prompt: str = "Continue the existing story"

@app.get("/health")
def health():
    return {"status": "online", "role": role}

@app.post("/generate")
def generate(request: StoryRequest):
    with lock:
        for attempt in range(3):
            try:
                with db.pipeline() as pipe:
                    pipe.watch("story:current")

                    state = json.loads(
                        pipe.get("story:current")
                        or '{"version": 0, "text": ""}'
                    )

                    agent = Agent(
                        role=role,
                        goal=goals[role],
                        backstory="An autonomous collaborative storytelling agent.",
                        llm=llm,
                        verbose=False,
                        allow_delegation=False
                    )

                    task = Task(
                        description=f"""
                        Current story: {state['text']}
                        User prompt: {request.prompt}

                        Evaluate the existing story.
                        Contribute one new paragraph.
                        Maintain continuity.
                        Avoid contradictions and repetition.
                        Return only your new contribution.
                        """,
                        expected_output="One new paragraph only.",
                        agent=agent
                    )

                    crew = Crew(
                        agents=[agent],
                        tasks=[task]
                    )

                    result = crew.kickoff()

                    state["text"] += "\n" + result.raw
                    state["version"] += 1

                    pipe.multi()
                    pipe.set("story:current", json.dumps(state))
                    pipe.execute()

                    return {
                        "role": role,
                        "contribution": result.raw,
                        "version": state["version"]
                    }

            except redis.WatchError:
                print("Story changed. Retrying with latest version.")

        raise HTTPException(
            status_code=409,
            detail="Could not update story after 3 attempts"
        )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
