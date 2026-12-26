# Follow a title through IssuePilot

Start the app with the [README](README.md). Choose **New feature** and click
**Suggest a label**. Now trace the example through the files below.

## 1. What data did the model see?

In `dataset.py`, `ensure_snapshot()` checks the download against a known file
fingerprint (SHA-256). A matching local copy means you can work offline.
`load()` reads three columns into a pandas DataFrame. Each row is a record.

In `prepare()`, follow the rows through the filters. `target()` picks the
historical answer and `clean()` extracts the words we can show the model.
Repeated normalized titles are removed before splitting so a copy cannot
appear on both sides of the split. Try this in a Python shell.

```python
from dataset import clean, load
print(clean("[Bug] Timeout!"))  # timeout
print(load().label.value_counts())
```

## 2. How does a sentence become a score?

In `model.py`, `train()` reserves 64 titles for evaluation. TF-IDF gives each
training word a column and downweights words common across titles. Logistic
regression learns a weight for each word and class. Class balancing gives
less frequent labels more influence during training.

In `predict()`, look at the nonzero columns for your example.

```python
from model import train, predict
model, rows, test = train()
title = "Add support for custom headers"
vectorizer = model[0]
row = vectorizer.transform([clean(title)])
print(vectorizer.get_feature_names_out()[row.indices])
print(predict(model, title))
```

Multiply each word's TF-IDF value by its weight for the winning class.
The largest positive contributions explain the displayed words. They do
not describe every influence on the score. Other classes have their own
weights and the classifier also learns a starting value for each class.

## 3. Why might the app ask for help?

Try `custom` and then `[Bug]`. The first score falls below 50%. The second
loses its only word during cleaning. Even an empty vector can produce a
numeric score from the classifier's starting values. The UI hides that score
because it carries no evidence from the title.

## 4. How do the CLI and browser connect?

In `app.py`, the CLI builds an Issue from command-line arguments. FastAPI
builds the same object from JSON. Both validate the title before calling
`classify()`. The first valid call trains the model. The cache lets later
requests in that process reuse it.

In `index.html`, follow `form.onsubmit` to `fetch`, then `showResult`.
Editing or resetting bumps a revision number. A slow reply for an older
title cannot replace your current result.

## 5. How can I tell if a change helped?

Run `python -m unittest -v`. Read `test_dataset.py` for tiny, invented
records, `test_cli.py` for terminal behavior and `test_issuepilot.py` for
the pipeline and API. The optional `check_browser.py` presses buttons
against the running app. Read [the confusion matrix](EVALUATION.md) with
`evaluate()` open and count the diagonal entries yourself.

## Three small exercises

1. Add a third example button with a new data-title. Predict the result,
   then check it in the UI. No new JavaScript is needed.
2. Write a test that a typo in a JSON field name produces HTTP 422.
3. Compute the fraction of titles sent to review from the counts in
   `evaluate()`. Test that this fraction plus coverage equals one.
