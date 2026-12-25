import json
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

from model import predict, train

app = FastAPI(title="IssuePilot AI", version="0.1.0", docs_url=None, redoc_url=None)
model, _, _ = train()


class Issue(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    title: str = Field(min_length=1, max_length=500)


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.post("/predict")
def classify(issue: Issue):
    return predict(model, issue.title)


if __name__ == "__main__":
    from pydantic import ValidationError
    try:
        print(json.dumps(classify(Issue(title=" ".join(sys.argv[1:]))), indent=2))
    except ValidationError:
        sys.exit("Supply a title of 1–500 characters.")
