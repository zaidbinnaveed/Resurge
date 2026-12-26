"""Leakage and budget controls for the synthetic development harness."""

from dataclasses import replace

from scripts.bedi_development import decide, evaluate, generate


def test_masked_channels():
    class Spy(dict):
        def __getitem__(self, node):
            assert not self
            self[node] = True
            return "memory", "config"

    for view, _ in generate(601, 32):
        assert len(view.candidates) >= 2
        for policy in ("graph", "fixed"):
            channels = Spy()
            assert decide(replace(view, channels=channels), policy) is None
            assert len(channels) == 1


def test_shift_and_calibration():
    rows = {}
    for policy in ("fixed", "graph"):
        for shift in (False, True):
            row = evaluate(policy, shift)
            assert row["counts"]["reads"] == 3200
            assert 0 < row["conditional_brier"] < 1
            assert sum(g["cases"] for g in row["families"].values()) == 1600
            rows[policy, shift] = row
        assert rows[policy, True]["confidence"] == rows[policy, False]["confidence"]
    assert rows["graph", False]["counts"]["correct"] == 341
    assert rows["graph", True]["counts"]["correct"] == 233
    assert rows["fixed", True]["counts"]["correct"] == 286
