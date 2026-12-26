# IssuePilot AI · v0.2

Paste an English GitHub issue title to get a label suggestion, score and up to three supporting words. Uncertain titles go to human review. Trained locally on historical Python Requests issues. No API keys, GitHub writes or hosted inference.

Use it while reading an issue queue. Try a likely category, inspect the words behind it and check the full issue before labeling. This AI-assisted learning project suggests labels only. It never reads your GitHub account.

## Update an existing Linux checkout

From the project directory with your existing virtual environment, run

```sh
git pull --ff-only
source .venv/bin/activate
python -m pip install -r requirements.txt
python dataset.py
python -m unittest -v
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. If Git reports conflicting edits, preserve your changes before trying again. See [the learning guide](LEARN.md) to explore the code.

## First run

Use Python 3.12. On Windows PowerShell use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` for the two virtual environment lines. On macOS/Linux run the block as written.

```sh
git clone https://github.com/tusar-ops/issuepilot-ai.git
cd issuepilot-ai
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python dataset.py
python model.py
python -m unittest -v
python app.py "Add support for custom headers"
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and try the CLI example (feature, 73.73%) or “custom” (review). Stop with Ctrl+C. Installation and the one-time data download require internet. Running `python dataset.py` again reuses a verified copy offline. Each server process trains in memory on the first valid prediction. If you see a setup error, run `python dataset.py` and retry. Keep the server on localhost.

## Try the three outcomes

Click an example, then **Suggest a label**. Reset clears the result and focuses the title field.

| Title | Browser result | API review_reason |
| --- | --- | --- |
| Add support for custom headers | Feature request (73.73%) | `null` |
| custom | Human review (40.84%) | `low_score` |
| [Bug] | No recognized words | `no_known_words` |

From another terminal on macOS/Linux use
```sh
curl http://127.0.0.1:8000/predict -H 'Content-Type: application/json' -d '{"title":"custom"}'
```
A null label means review. The top class probability is an uncalibrated score. We abstain below 0.50 or when no words are recognized. Supporting words have the largest positive TF-IDF × coefficient contributions to the suggested class logit. They omit the intercept, competing classes and negative evidence.

## Verification

On Linux with Python 3.12, all 18 automated tests passed. The CLI and live Chromium UI were checked at release time, including 1280px and 375px browser widths. No physical phone, Windows, macOS or other browser engine was tested.

Optional UI check with the server running, from a second terminal in the project folder

```sh
source .venv/bin/activate
python -m pip install playwright
python -m playwright install chromium
python check_browser.py
```

You can set `CHROMIUM_PATH` to an installed Chromium executable instead of downloading a browser. Browser testing is optional and adds no runtime dependency to the app.

## Results on real titles

The v0.2 update keeps the v0.1 baseline. Read [the confusion matrix and performance report](EVALUATION.md) for errors by label and the effect of abstention.

[Data and filters](DATA.md) yielded 253 titles. A stratified random split (seed 42, 25% test) gave 189 training and 64 test rows. Only training titles fit the TF-IDF vocabulary, IDF weights and class-balanced logistic regression. The app uses this same training split.

| Before abstention | Precision | Recall | F1 | Test count |
|---|---:|---:|---:|---:|
| Bug | .684 | .788 | .732 | 33 |
| Feature request | .600 | .450 | .514 | 20 |
| Question / not a bug | .273 | .273 | .273 | 11 |

**Macro F1 .506** averages the three F1 scores equally. Accuracy was 38/64 (59.4%) versus 33/64 for always guessing bug. With the fixed review rule, 23/64 received suggestions (35.9% coverage), 18 correct and 5 wrong. The other 41 need review. See [metrics.json](metrics.json) for the full run.

Only 11 test cases represent the mixed question/non-bug class. Short titles lose context, related issues may cross the split, and one repository cannot establish performance on future issues or other projects. Keep a human in charge.

[Learning guide](LEARN.md) · [MIT license for original code](LICENSE) · [Separate dataset attribution](DATA.md)
