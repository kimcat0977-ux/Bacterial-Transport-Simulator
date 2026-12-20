import unittest
from engine import BACTERIA, simulate

class EngineTests(unittest.TestCase):
    def test_gram_negative_route_has_outer_membrane(self):
        r = simulate("Escherichia coli (E. coli)", "핵산", "LNP", 120, "음전하", "친수성")
        self.assertEqual(r.stages[1]["layer"], "외막")
        self.assertTrue(any(s["layer"] == "주변세포질 공간" for s in r.stages))

    def test_gram_positive_route_has_no_outer_membrane(self):
        r = simulate("Listeria innocua", "소분자", "없음", 1, "중성", "소수성")
        self.assertEqual(r.stages[1]["layer"], "펩티도글리칸층")
        self.assertFalse(any(s["layer"] == "외막" for s in r.stages))

    def test_every_route_includes_cytoplasmic_membrane(self):
        for organism in BACTERIA:
            r = simulate(organism, "단백질", "리포좀", 80, "음전하", "친수성")
            self.assertTrue(any(s["layer"] == "세포질막" for s in r.stages))

if __name__ == "__main__":
    unittest.main()
