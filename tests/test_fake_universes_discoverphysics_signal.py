import subprocess, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
NOTE=ROOT/"docs"/"fake-universes-discoverphysics-signal.md"
EXP=ROOT/"experiments"/"fake_universe_refutation.py"
sys.path.insert(0,str(EXP.parent))
import fake_universe_refutation as fx
class FakeUniversesTests(unittest.TestCase):
    def setUp(self): self.text=NOTE.read_text(encoding="utf-8")
    def test_sections(self):
        for s in ("## The finding","## Worked experiment","## The Cloud-9 reading (interpretive)","## Sources","## Attribution"):
            self.assertIn(s,self.text,s)
    def test_figures(self):
        for f in ("16 large language models","22 simulated worlds","26 percent","eight worlds","nearly three-fourths","confirmation bias","refute their hypotheses"):
            self.assertIn(f,self.text,f)
    def test_limits(self):
        for f in ("not peer reviewed beyond","no assembly index was measured","preprint itself was not read in full","toy, not a model of any LLM"):
            self.assertIn(f,self.text,f)
    def test_experiment(self):
        self.assertEqual(fx.confirmation_agent(),2)
        self.assertEqual(fx.refutation_agent(),3)
        out=subprocess.run([sys.executable,str(EXP)],capture_output=True,text=True).stdout
        self.assertIn("never refuted",out); self.assertIn("identified",out)
if __name__=="__main__": unittest.main()
