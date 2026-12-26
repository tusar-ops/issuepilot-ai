import unittest

from fastapi.testclient import TestClient

from app import app
from dataset import clean, target
from model import train

client = TestClient(app)


class Tests(unittest.TestCase):
    def test_tags(self):
        self.assertEqual(clean("[Bug] FEATURE: Timeout!"), "timeout")

    def test_labels(self):
        self.assertIsNone(target([{"name": "Bug"}, {"name": "Feature Request"}]))
        self.assertIsNone(target([{"name": "Documentation"}]))
        self.assertEqual(target([{"name": "Question/Not a bug"}]), "question_or_nonbug")

    def test_holdout(self):
        model, rows, test = train()
        self.assertEqual((len(rows), len(test)), (189, 64))
        self.assertTrue(set(rows.text).isdisjoint(test.text))
        self.assertEqual(set(model[0].vocabulary_), set(" ".join(rows.text).split()))

    def test_page(self):
        self.assertIn("Suggest a label", client.get("/").text)

    def test_validation(self):
        for title in ["   ", "a"*501, None]:
            self.assertEqual(client.post("/predict", json={"title": title}).status_code, 422)

    def test_unknown(self):
        result = client.post("/predict", json={"title": "zzzzzqqqq"}).json()
        self.assertIsNone(result["label"])
        self.assertEqual(result["supporting_words"], [])

    def test_suggestion(self):
        title = "Add support for custom headers"
        result = client.post("/predict", json={"title": title}).json()
        self.assertEqual(result["label"], "feature")
        self.assertIn("support", result["supporting_words"])
        self.assertTrue(0.5 <= result["confidence"] <= 1)

    def test_low_score(self):
        result = client.post("/predict", json={"title": "custom"}).json()
        self.assertLess(result["confidence"], 0.5)
        self.assertIsNone(result["label"])

    def test_review_explanations(self):
        for title, reason in [("[Bug]", "no_known_words"), ("custom", "low_score"),
                              ("Add support for custom headers", None)]:
            with self.subTest(title=title):
                result = client.post("/predict", json={"title": title}).json()
                self.assertEqual(result["review_reason"], reason)
                self.assertEqual(result["threshold"], 0.5)
                self.assertEqual(result["label"] is None, reason is not None)

    def test_title_boundaries(self):
        self.assertEqual(client.post("/predict", json={"title": "a"*500}).status_code, 200)
        for body in [{}, {"title": 5}, {"title": "test", "label": "bug"}]:
            self.assertEqual(client.post("/predict", json=body).status_code, 422)

    def test_missing_snapshot_returns_setup_advice(self):
        from unittest.mock import patch
        from dataset import SnapshotError

        with patch("app.get_model", side_effect=SnapshotError("Run python dataset.py first")):
            response = client.post("/predict", json={"title": "custom"})
            self.assertEqual(response.status_code, 503)
            self.assertIn("python dataset.py", response.json()["detail"])

    def test_evaluation_accounting(self):
        from model import evaluate

        report = evaluate()
        matrix = report["confusion_matrix"]
        for label, row in zip(report["labels"], matrix):
            self.assertEqual(sum(row), report["before_review"][label]["support"])
        self.assertEqual(sum(map(sum, matrix)), report["test"])
        self.assertEqual(sum(report["reviews"].values()) + report["accepted"], report["test"])
        self.assertLessEqual(report["correct"], report["accepted"])
