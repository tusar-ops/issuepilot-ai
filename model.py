"""Train in memory. The same held-out rows stay out of the app model."""
import json

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from dataset import clean, load

THRESHOLD = 0.50


def train():
    data = load()
    train_rows, test = train_test_split(data, test_size=0.25, random_state=42,
                                        stratify=data.label)
    model = make_pipeline(TfidfVectorizer(), LogisticRegression(class_weight="balanced"))
    model.fit(train_rows.text, train_rows.label)
    return model, train_rows, test


def predict(model, title):
    vectorizer, classifier = model.steps[0][1], model.steps[1][1]
    row = vectorizer.transform([clean(title)])
    probabilities = classifier.predict_proba(row)[0]
    best = probabilities.argmax()
    score = float(probabilities[best])
    # Each present word adds its TF-IDF value times its class coefficient.
    names = vectorizer.get_feature_names_out()
    weights = classifier.coef_[best]
    contributions = [(value * weights[i], str(names[i]))
                     for i, value in zip(row.indices, row.data) if weights[i] > 0]
    words = [word for _, word in sorted(contributions, reverse=True)[:3]]
    reason = None
    if row.nnz == 0:
        reason = "no_known_words"
    elif score < THRESHOLD:
        reason = "low_score"
    accept = reason is None
    return {"label": str(classifier.classes_[best]) if accept else None,
            "review_reason": reason, "threshold": THRESHOLD,
            "confidence": score, "supporting_words": words if accept else []}


def evaluate():
    model, rows, test = train()
    predictions = model.predict(test.text)
    labels = model.classes_.tolist()
    report = classification_report(test.label, predictions, labels=labels,
                                   output_dict=True, zero_division=0)
    matrix = confusion_matrix(test.label, predictions, labels=labels)
    accepted = 0
    correct = 0
    reviews = {"no_known_words": 0, "low_score": 0}
    for title, actual in zip(test.text, test.label):
        result = predict(model, title)
        if result["label"] is None:
            reviews[result["review_reason"]] += 1
        else:
            accepted += 1
            if result["label"] == actual:
                correct += 1

    return dict(train=len(rows), test=len(test), before_review=report,
                threshold=THRESHOLD, accepted=accepted, correct=correct,
                labels=labels, confusion_matrix=matrix.tolist(), reviews=reviews,
                coverage=accepted / len(test),
                accepted_accuracy=correct / accepted if accepted else None)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
