from django.test import TestCase
from routing.services.risk_engine import assess_checkpoint

class RiskEngineTests(TestCase):
    def test_wind_below_25_is_low(self):
        result = assess_checkpoint(20, 0, 0, 10000)
        self.assertEqual(result["risk_level"], "Low")

    def test_wind_55_is_no_travel(self):
        result = assess_checkpoint(55, 0, 0, 10000)
        self.assertEqual(result["risk_level"], "No Travel")

    def test_heavy_load_and_wind_46_is_no_travel(self):
        result = assess_checkpoint(46, 0, 0, 31000)
        self.assertEqual(result["risk_level"], "No Travel")

    def test_heavy_load_and_wind_40_is_severe(self):
        result = assess_checkpoint(40, 0, 0, 41000)
        self.assertEqual(result["risk_level"], "Severe")

    def test_heavy_rain_is_no_travel(self):
        result = assess_checkpoint(20, 1.1, 0, 10000)
        self.assertEqual(result["risk_level"], "No Travel")

    def test_severe_snow_is_severe(self):
        result = assess_checkpoint(10, 0, 2.5, 10000)
        self.assertEqual(result["risk_level"], "Severe")

    def test_load_rule_does_not_downgrade_no_travel_from_rain(self):
        # مطر غزير (No Travel) + رياح 40 + حمولة 45000 (قاعدة Severe)
        # يجب أن يبقى No Travel، ولا يتحول إلى Severe
        result = assess_checkpoint(40, 1.5, 0, 45000)
        self.assertEqual(result["risk_level"], "No Travel")