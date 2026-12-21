import unittest
import numpy as np
from mira.unified.visible import project, scores


class VisibleCheck(unittest.TestCase):
    def setUp(self):
        self.message = dict(role="assistant", provider="anthropic", model="claude-fable-5",
                            stopReason="stop", content=[dict(type="thinking"),
                                                       dict(type="text", text="Done.")])

    def test_only_separate_visible_answer(self):
        self.assertEqual(project(self.message), ("claude-fable-5", "Done.", True))
        for kind in ["text", "toolCall", "unknown"]:
            self.assertIsNone(project(self.message | dict(content=self.message["content"] +
                                                          [dict(type=kind, text="More")])))

    def test_exclusions(self):
        for changes in [dict(role="user"), dict(provider="proxy"), dict(stopReason="toolUse"),
                        dict(model="claude-latest"), dict(model="claude-opus-4-preview"),
                        dict(content=[dict(type="text", text="<analysis>sample")])]:
            self.assertIsNone(project(self.message | changes))

    def test_version_outsider(self):
        row = self.message | dict(model="claude-opus-4-8")
        self.assertEqual(project(row)[0], "claude-opus-4-8")

    def test_ties_and_session_mean(self):
        z = np.array([[.8,.2],[.8,.2],[.5,.5],[.8,.2]])
        r = scores(z, np.array([0,0,1,-1]), np.array(["a","a","b","c"]))
        self.assertEqual((r["retained"],r["hits"],r["false_accepts"]),(2,2,1))
        self.assertEqual(r["session_mean"],.5)
