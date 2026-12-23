"""Toy check for the Thiomargarita note: distribution beats a single centre.

Illustrates the note's reading in miniature. A 9,000 µm cell served from one
central genome copy leaves the ends ~4,500 µm away; repeating the working
unit along the cell cuts the longest distance to the nearest copy. It tests
the geometry of the reading, not the biology.
"""
import unittest

CELL_UM = 9000

def max_distance_um(copies_along_cell):
    spacing = CELL_UM / copies_along_cell
    return spacing / 2

class SignalTests(unittest.TestCase):

    def test_single_centre_leaves_ends_far(self, ):
        assert max_distance_um(1) == 4500

    def test_distribution_cuts_the_distance(self, ):
        assert max_distance_um(100) < max_distance_um(10) < max_distance_um(1)
        assert max_distance_um(100) == 45


if __name__ == "__main__":
    unittest.main()
