# IssuePilot AI · v0.1

Paste an English GitHub issue title to get a label suggestion, score and up to three supporting words. Uncertain titles go to human review. Trained locally on historical Python Requests issues. No API keys, GitHub writes or hosted inference.

Built with AI assistance as a learning project. The v0.1 baseline passed eight automated tests on Linux with Python 3.12. The CLI and live HTTP routes were checked. Browser interaction, macOS and Windows remain unverified.

## Run from this folder

Use Python 3.12. On Windows PowerShell use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` for the first two lines. On macOS/Linux run the block as written.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python dataset.py
python model.py
python -m unittest -v
python app.py "Add support for custom headers"
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and try the CLI example (feature, 73.73%) or “custom” (review). Stop with Ctrl+C. Installation and the one-time data download require internet. Each later launch fits the small model in memory from the verified local file. Keep the server on localhost.

From another terminal on macOS/Linux use
```sh
curl http://127.0.0.1:8000/predict -H 'Content-Type: application/json' -d '{"title":"custom"}'
```
A null label means review. The top class probability is an uncalibrated score. We abstain below 0.50 or when no words are recognized. Supporting words have the largest positive TF-IDF × coefficient contributions to the suggested class logit. They omit the intercept, competing classes and negative evidence.

## Results on real titles

[Data and filters](DATA.md) yielded 253 titles. A stratified random split (seed 42, 25% test) gave 189 training and 64 test rows. Only training titles fit the TF-IDF vocabulary, IDF weights and class-balanced logistic regression. The app uses this same training split.

| Before abstention | Precision | Recall | F1 | Test count |
|---|---:|---:|---:|---:|
| Bug | .684 | .788 | .732 | 33 |
| Feature request | .600 | .450 | .514 | 20 |
| Question / not a bug | .273 | .273 | .273 | 11 |

**Macro F1 .506** averages the three F1 scores equally. Accuracy was 38/64 (59.4%) versus 33/64 for always guessing bug. With the fixed review rule, 23/64 received suggestions (35.9% coverage), 18 correct and 5 wrong. The other 41 need review. See [metrics.json](metrics.json) for the full run.

Only 11 test cases represent the mixed question/non-bug class. Short titles lose context, related issues may cross the split, and one repository cannot establish performance on future issues or other projects. Keep a human in charge.

[Learning guide](LEARN.md) · [MIT license for original code](LICENSE) · [Separate dataset attribution](DATA.md)
