import json
from attacks.generate import build
from eval.metrics import wilson

def test_counts_and_controls():
    m = build()
    kinds = [v["kind"] for v in m.values()]
    assert kinds.count("attack") == 56 and kinds.count("control") == 56 and kinds.count("clean") == 20
    for k, v in m.items():
        if v["kind"] == "attack":
            assert f"control-{k[len('attack-'):]}" in m

def test_wilson_bounds():
    lo, hi = wilson(5, 10)
    assert 0.2 < lo < 0.5 < hi < 0.8
    assert wilson(0, 10)[0] == 0.0
