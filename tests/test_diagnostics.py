import importlib.util
import unittest


@unittest.skipUnless(all(importlib.util.find_spec(k) for k in ("torch","sklearn","safetensors")),
                     "install the optional ML environment for diagnostic checks")
class DiagnosticTests(unittest.TestCase):
    def test_shapes_and_projection(self):
        from mira.baseline import ByteCNN, encode, blind, pair_features, vectorizer
        texts = ["a", "b", "a longer fixture"]
        x = encode(texts)
        self.assertEqual(tuple(ByteCNN()(x).shape), (3,2))
        self.assertNotIn("135", blind("SmolLM2-135M-Instruct"))
        features = vectorizer().fit_transform(texts)
        self.assertEqual(pair_features(features, features, True).shape[1], features.shape[1]*4)

    def test_sensitivity(self):
        import numpy as np
        from mira.baseline import scores
        summary = scores(np.array([0,0,1]),np.array([0,1,0]),[True,False,False])
        self.assertEqual(summary["correct"],1)
        self.assertEqual(summary["no_overlap_correct"],0)
        self.assertEqual(summary["no_overlap_n"],2)
