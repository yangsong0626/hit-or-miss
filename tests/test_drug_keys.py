"""药名键的回归测试：python -m unittest discover tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from molecules import strip_dose  # noqa: E402
import build_static as bs  # noqa: E402


class StripDose(unittest.TestCase):
    def test_strips_leading_dose(self):
        cases = {
            "10mg QY201 tablet": "QY201",
            "1.0mg/kg/day PRAX-562": "PRAX-562",
            "20 mg/day vormatrogine for 12 weeks": "vormatrogine",
            "24mg bid TQH3906 capsule": "TQH3906",
            "100 mg cabazitaxel": "cabazitaxel",
            "0.025% atropine eye drops": "atropine",
        }
        for raw, want in cases.items():
            self.assertEqual(strip_dose(raw), want, raw)

    def test_pure_dose_is_dropped(self):
        for raw in ("1 mg/ml", "1.2 mg + 3 mg", "200 mg/mL is provided as a sterile", "74-80 Grays",
                    "000 mg concentrate for solution for infusion.", "25 mg oral lyophilisate"):
            self.assertEqual(strip_dose(raw), "", raw)

    def test_names_starting_with_digits_are_kept(self):
        for raw in ("177Lu-PSMA-617", "5-fluorouracil", "13-valent Pneumococcal Conjugate Vaccine", "9MW2821",
                    "4D-150 IVT", "20-hydroxyecdysone", "Osimertinib"):
            self.assertEqual(strip_dose(raw), raw, raw)


class DrugKeys(unittest.TestCase):
    def test_dose_variants_share_a_key(self):
        a = bs.dkeys("10mg QY201 tablet")[0]
        b = bs.dkeys("20mg QY201 tablet")[0]
        self.assertEqual(a, b)
        self.assertEqual(a, "qy201")

    def test_saline_is_control(self):
        self.assertTrue(bs.is_ctl({"n": "0.9% Sodium Chloride Injection"}))
        self.assertTrue(bs.is_ctl({"n": "9 % B. Braun"}))
        self.assertFalse(bs.is_ctl({"n": "Pembrolizumab"}))


if __name__ == "__main__":
    unittest.main()
