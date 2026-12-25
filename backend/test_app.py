import json
import os
import unittest
from unittest import mock

import requests

import app as helper

PAGE = {"title": "Rust on **wheat**", "signs": "Yellow  powder.", "now": ["Walk the field.", "", "Show a leaf."], "next": ["Choose a tough variety."]}
GOOD = {"about_farming": True, "en": PAGE, "hi": {**PAGE, "title": "गेहूं में रतुआ"}}


def reply(answer, status=200):
    text = answer if isinstance(answer, str) else json.dumps(answer)
    return mock.Mock(ok=status < 400, status_code=status, json=lambda: {"candidates": [{"content": {"parts": [{"text": "thinking", "thought": True}, {"text": text}]}}]})


class Helper(unittest.TestCase):
    def setUp(self):
        self.client = helper.create_app().test_client()
        key = mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})
        key.start()
        self.addCleanup(key.stop)

    def ask(self, query="yellow powder on wheat", got=None, **kw):
        with mock.patch("app.requests.post", return_value=got or reply(GOOD), **kw) as post:
            return self.client.post("/ask", json={"query": query}), post

    def test_a_page_in_both_languages(self):
        response, post = self.ask()
        self.assertEqual(response.status_code, 200)
        answer = response.json["answer"]
        self.assertEqual(answer["en"], {"title": "Rust on wheat", "signs": "Yellow powder.", "now": ["Walk the field.", "Show a leaf."], "next": ["Choose a tough variety."]})
        self.assertEqual(answer["hi"]["title"], "गेहूं में रतुआ")
        self.assertIn("1. Walk the field.", response.json["english"])
        self.assertNotIn("test-key", post.call_args.args[0])
        self.assertIn("गेहूं", response.get_data(as_text=True))

    def test_questions_are_checked(self):
        for body in ({}, {"query": ""}, {"query": "   "}, {"query": 5}, {"query": "x" * 501}, [1]):
            self.assertEqual(self.client.post("/ask", json=body).status_code, 400, body)
        self.assertEqual(self.client.post("/ask", data="{oops", content_type="application/json").status_code, 400)

    def test_not_about_farming(self):
        self.assertEqual(self.ask(got=reply({**GOOD, "about_farming": False}))[0].status_code, 422)

    def test_a_bad_answer_is_never_shown(self):
        for bad in ("not json", [], {"about_farming": True}, {**GOOD, "hi": {}}, {**GOOD, "en": {**PAGE, "now": []}}, {**GOOD, "en": {**PAGE, "now": None}}):
            response, _ = self.ask(got=reply(bad))
            self.assertEqual(response.status_code, 503, bad)
            self.assertEqual(list(response.json), ["error"])
        self.assertEqual(self.ask(got=reply(GOOD, 429))[0].status_code, 503)

    def test_no_key_and_no_network(self):
        self.assertEqual(self.ask(side_effect=requests.ConnectionError)[0].status_code, 503)
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": ""}):
            self.assertEqual(self.client.post("/ask", json={"query": "rust"}).status_code, 503)
            self.assertFalse(self.client.get("/health").json["ai"])

    def test_too_many_questions(self):
        codes = [self.ask()[0].status_code for _ in range(helper.PER_MINUTE + 1)]
        self.assertEqual(codes[-2:], [200, 429])


if __name__ == "__main__":
    unittest.main()
