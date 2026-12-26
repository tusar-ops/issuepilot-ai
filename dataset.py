"""Fetch only when explicitly invoked. Never publish the local cache."""
import hashlib
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import pandas as pd

URL = ("https://huggingface.co/datasets/Raibek/requests-github-issues/resolve/"
       "c2a2325c4c1bb181a4a57ec039b2148bfa953040/data/train-00000-of-00001.parquet")
DIGEST = "bf5e293099a9eafab44d240ce0e2d6291359823f732a987eebea663ea483690f"
CACHE = Path(__file__).with_name("issues.parquet")
LABELS = {"Bug": "bug", "Feature Request": "feature", "Question/Not a bug": "question_or_nonbug"}


def clean(title):
    # Remove explicit tag words before deduplication and prediction.
    import re
    words = re.findall(r"\b\w\w+\b", title.lower())
    tags = {"bug", "bugs", "feature", "question", "enhancement", "nonbug"}
    return " ".join(w for w in words if w not in tags)


def target(labels):
    matches = {LABELS[item["name"]] for item in labels if item["name"] in LABELS}
    return matches.pop() if len(matches) == 1 else None


class SnapshotError(Exception):
    """The required local snapshot is missing or damaged."""


def load():
    if not CACHE.exists():
        raise SnapshotError("Run python dataset.py first")
    if hashlib.sha256(CACHE.read_bytes()).hexdigest() != DIGEST:
        raise SnapshotError("Wrong snapshot. Run python dataset.py again.")
    frame = pd.read_parquet(CACHE, columns=["title", "labels", "pull_request"])
    return prepare(frame)


def prepare(frame):
    """Keep unique, labeled issue titles and exclude pull requests."""
    issues = frame[frame.pull_request.isna()].copy()
    issues["label"] = issues.labels.map(target)
    issues["text"] = issues.title.fillna("").map(clean)
    valid = issues.dropna(subset=["label"])
    return valid[valid.text != ""].drop_duplicates("text", keep=False)[["text", "label"]]


def ensure_snapshot():
    """Reuse the verified snapshot offline. Replace it only after verification."""
    if CACHE.exists() and hashlib.sha256(CACHE.read_bytes()).hexdigest() == DIGEST:
        return "Using verified local data."
    with urlopen(URL, timeout=90) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected download. Cache unchanged.")
    temporary = CACHE.with_suffix(".parquet.part")
    temporary.write_bytes(data)
    temporary.replace(CACHE)
    return "Downloaded and verified data."


if __name__ == "__main__":
    try:
        print(ensure_snapshot())
    except (URLError, OSError, ValueError) as error:
        raise SystemExit(f"Setup failed ({error}). Check network and disk, then retry python dataset.py.")
    print(load().label.value_counts())
