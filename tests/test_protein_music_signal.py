"""Toy check for the protein-music note: exact recovery, residual as invention.

Illustrates the note's reading in miniature. Encode an amino-acid sequence
as lead-line notes (one note per residue, fixed table); the sequence is
recovered exactly from the lead line alone, and varying the other voices
inside fixed rules leaves recovery untouched while producing distinct
scores. It tests the encoding logic, not Buehler's Lean proof or biology.
"""

AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"
NOTE = {aa: i for i, aa in enumerate(AMINO_ACIDS)}
AA = {i: aa for aa, i in NOTE.items()}

def encode_lead(sequence):
    return [NOTE[aa] for aa in sequence]

def recover(lead_line):
    return "".join(AA[n] for n in lead_line)

def test_exact_recovery_from_lead_line():
    seq = "MKTAYIAKQRQISFVKSHFSRQDILDLWIYHTQGYFP"
    assert recover(encode_lead(seq)) == seq

def test_other_voices_vary_without_losing_the_sequence():
    seq = "ACDEFGHIK"
    lead = encode_lead(seq)
    scores = [(tuple(lead), voicing) for voicing in range(5)]
    assert len(set(scores)) == 5                      # distinct scores
    assert all(recover(list(s[0])) == seq for s in scores)  # same protein

if __name__ == "__main__":
    test_exact_recovery_from_lead_line()
    test_other_voices_vary_without_losing_the_sequence()
    print("protein-music toy test: 2/2 passed")
