import unittest
from unittest.mock import patch
from mira.unified import receipt957 as q

class Receipt(unittest.TestCase):
    def test_sol(self):
        from mira.unified import sol958 as sol
        a=dict(model=dict(id=sol.MODEL,providerID="openai"),finish="stop",
               content=[dict(type="text",text="ok")],native=dict(responseId="sample"))
        events=[dict(type="assistant",data=a),dict(type="idle",data=dict(outcome="succeeded"))]
        with patch.object(q.src.matched,"clean",side_effect=lambda s:s):
            self.assertEqual(sol.final(events),("sample","ok"))
            self.assertIsNone(sol.final(events[:1]+events))
            a["model"]["providerID"]="unknown"
            self.assertIsNone(sol.final(events))
            a["model"]["providerID"]="openai"
            a["content"].append(dict(type="tool"))
            self.assertIsNone(sol.final(events))

    def test_context_insufficient(self):
        rows=[dict(type="turn_context",payload={"model":"gpt-6-astra"})]
        self.assertFalse(q.parse(rows)[1])
        rows.append(dict(type="token_usage_record",payload={"model":"gpt-6-astra"}))
        self.assertFalse(q.parse(rows)[1])
        with patch.object(q.src.matched,"codex",return_value=("gpt-6-astra","test")):
            self.assertEqual(q.parse(rows)[1],[("receipt","gpt-6-astra","test")])
            rows.append(dict(type="token_usage_record",payload={"model":"gpt-6-luna"}))
            self.assertFalse(q.parse(rows)[1])

    def test_request_copy(self):
        self.assertFalse(q.parse([dict(type="request",message=dict(role="assistant",
            model="claude-opus-5",content="Copied answer",stop_reason="end_turn"))])[1])

    def test_nonaffirmative(self):
        for text in (b"not sanitized",b"unredacted",b"PII policy",b"not been scrubbed"):
            with patch.object(q.work,"get",return_value=text):
                self.assertFalse(q.prior.disclosure(("test","sha")))
