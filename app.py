import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from dataset import SnapshotError
from model import predict, train

app = FastAPI(title="IssuePilot AI", version="0.1.0", docs_url=None, redoc_url=None)


@lru_cache(maxsize=1)
def get_model():
    """Train once, only after receiving a valid request."""
    return train()[0]


class Issue(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    title: str = Field(min_length=1, max_length=500)


@app.exception_handler(SnapshotError)
async def setup_required(request, error):
    return JSONResponse(status_code=503, content={"detail": str(error)})


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.post("/predict")
def classify(issue: Issue):
    return predict(get_model(), issue.title)


def main(arguments):
    parser = argparse.ArgumentParser(description="Suggest a GitHub label locally.")
    parser.add_argument("title", nargs="+", help="Issue title (1–500 characters)")
    args = parser.parse_args(arguments)
    try:
        issue = Issue(title=" ".join(args.title))
    except ValidationError:
        parser.error("Supply a nonblank title of 1–500 characters.")
    try:
        print(json.dumps(classify(issue), indent=2))
    except SnapshotError as error:
        raise SystemExit(str(error))


if __name__ == "__main__":
    main(sys.argv[1:])
