"""Self-check for words_rescale.rebuild: re-paced chunks stretch, boundary words keep their place, re-voiced chunks come fresh."""
import words_rescale as wr


def test_rebuild():
    old = [{"word": "a", "start": 0.0, "end": 0.5, "chunk": "c1"}, {"word": "b", "start": 2.05, "end": 2.2, "chunk": "c1"},   # labelled c1, sits in c2
           {"word": "x", "start": 2.5, "end": 3.0, "chunk": "c2"}, {"word": "old", "start": 4.1, "end": 4.5, "chunk": "c3"}]
    old_spans = {"c1": (0.0, 2.0), "c2": (2.0, 2.0), "c3": (4.0, 1.0)}
    new_spans = {"c1": (0.0, 1.0), "c2": (1.0, 2.0), "c3": (3.0, 1.5)}
    wr.fresh = lambda paced, chunk, start: [{"word": "new", "start": start + 0.1, "end": start + 0.4, "chunk": chunk}]
    out = wr.rebuild(old, old_spans, new_spans, {"c3"}, None)
    assert [w["word"] for w in out] == ["a", "b", "x", "new"]
    assert out[0]["end"] == 0.25          # c1 halved
    assert out[1]["start"] == 1.05        # b is placed by time (in c2), not by its c1 label
    assert out[3]["start"] == 3.1


if __name__ == "__main__":
    test_rebuild()
    print("ok")
