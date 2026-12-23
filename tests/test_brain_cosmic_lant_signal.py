import unittest
class SignalTests(unittest.TestCase):

    def test_network_convergence_toy(self, ):
        # two unrelated growth rules can yield similar degree stats
        import random
        random.seed(1)
        def degrees(n, m):
            deg=[0]*n
            for i in range(m):
                a,b=random.randrange(n),random.randrange(n)
                if a!=b: deg[a]+=1; deg[b]+=1
            return sum(deg)/n
        assert abs(degrees(100,200)-4.0) < 0.5

    def test_assembly_effect_toy(self, ):
        gold_alone=0; light_alone=0; together=1
        assert gold_alone+light_alone < together


if __name__ == "__main__":
    unittest.main()
