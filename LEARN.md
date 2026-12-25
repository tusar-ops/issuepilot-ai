# Trace one prediction

1. In dataset.py follow load(). A pandas row represents one issue. target() selects the answer for training. clean() produces the words the model gets to see. Try calling clean("[Bug] Timeout!") in a Python shell.
2. In model.py start at train(). TF-IDF makes a column for each training word and gives less weight to common words. Logistic regression learns one weight per word per class. Class balancing gives the smaller classes more influence.
3. Follow predict() with “Add support for custom headers”. row.indices selects known words. Multiplying each word value by its learned weight shows why “support” helps the feature score. evaluate() compares guesses with withheld answers. Precision asks how often a suggested class was right. Recall asks how many actual examples of that class were found.
4. In app.py trace the CLI and POST routes into classify(). Both validate the title and use the same model. In index.html find fetch() and follow the returned JSON to the displayed result.
5. Read test_issuepilot.py. Change an expected value, run the tests, read the failure and undo the change.

## Small changes to try

- Add a reset button in index.html that clears both title and result.
- Add a test that a title containing only “[Bug]” goes to review.
- Add a confusion matrix in evaluate() with explicit class names. Find which two labels get mixed up most.
- For a later experiment, split training rows again for validation. Compare thresholds on validation coverage and errors. Use fresh unseen data for a final estimate after experimenting.
