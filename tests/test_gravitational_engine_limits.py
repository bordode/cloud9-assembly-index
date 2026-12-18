import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments"))
from gravitational_engine_limits import photon_thrust, engine_thrust, power_for_thrust, asymmetry, C
class T(unittest.TestCase):
    def test_photon(self): self.assertAlmostEqual(photon_thrust(C),1.0)
    def test_923(self): self.assertAlmostEqual(engine_thrust(1e9),0.923*1e9/C)
    def test_below_photon(self): self.assertLess(engine_thrust(1e12),photon_thrust(1e12))
    def test_power_inverse(self): self.assertAlmostEqual(engine_thrust(power_for_thrust(100)),100)
    def test_asymmetry_sym(self): self.assertEqual(asymmetry(5,5),0)
    def test_asymmetry_oneway(self): self.assertEqual(asymmetry(10,0),1)
    def test_1g_power_huge(self): self.assertGreater(power_for_thrust(9810),1e12)
if __name__=="__main__": unittest.main()
