# Where does IssuePilot make mistakes?

Run `python model.py` to print the numbers in [metrics.json](metrics.json).
The v0.2 interface explains more of the v0.1 model's decisions. The classifier,
training titles, 50% threshold and held-out titles are unchanged. All original
metrics reproduced exactly. No model selection used this test set.

## First, force a guess on every title

Read each row from the actual label on the left to the model guesses across
the top. The diagonal counts correct guesses. “Other” here means the source's
combined **Question / Not a bug** label.

| Actual ↓ / Guessed → | Bug | Feature | Other | Total |
| --- | ---: | ---: | ---: | ---: |
| Bug | **26** | 5 | 2 | 33 |
| Feature | 5 | **9** | 6 | 20 |
| Other | 7 | 1 | **3** | 11 |

For example, 7 of 11 titles in the last row were mistaken for bugs.
Of the 38 bug guesses, 26 were right (68.4% precision). Of the 33 actual
bugs, 26 were caught (78.8% recall). These numbers include guesses the
interface would hide.

Overall accuracy was 38/64 (59.4%). Always predicting bug gets 33/64
(51.6%). Macro F1 gives each label equal weight and was 0.506. This small
sample from one project cannot predict performance on a different tracker.

## Then apply the review rule

- 23 of 64 titles received a suggestion (35.9% coverage).
- 18 of those 23 matched the recorded label (78.3%). Five were wrong.
- 40 scores were too low and one title contained no recognized words.

The 78.3% figure covers a selected subset. It does not describe the entire
test set. The model can help a maintainer spot a possible label while reading
a queue. Confirm it against the full issue before applying it.

For future comparisons, tune on validation data taken from training rows.
Keep a fresh test set from another time or repository for the final check.
