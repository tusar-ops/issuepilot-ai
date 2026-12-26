import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from app import main


class CliTests(unittest.TestCase):
    def test_blank_does_not_train(self):
        with patch("app.get_model") as get_model, redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                main(["  "])
            self.assertEqual(error.exception.code, 2)
            get_model.assert_not_called()

    def test_json_output(self):
        with redirect_stdout(io.StringIO()) as output:
            main(["Add", "support for custom headers"])
        self.assertEqual(json.loads(output.getvalue())["label"], "feature")
