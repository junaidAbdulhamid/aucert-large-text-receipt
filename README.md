# Large Text Receipt

Independent, synthetic prototype inspired by Aucert's mobile accessibility QA. It does not integrate with Aucert, inspect apps, or claim a gap in any product.

```sh
python main.py demo.json
python -m unittest -v
```

The demo returns HOLD (exit 1): one ready control, two large-text regressions, one missing observation, and one baseline issue. For each screen and control, the JSON receipt keeps both visible observations, their comparison states, and a verdict. READY exits 0; malformed input exits 2.

Supply a JSON list with unique screen/control pairs. Each row contains screen, control, intended, baseline, and large. A null observation means not captured; a blank string means captured but no label visible. Continuation dots count as truncation only if the preceding text is a proper prefix of the intended text; other mismatches remain different. Whitespace is folded so wrapping alone doesn't produce a failure. Checkers should hold locale, intended content, control identity, and screen state constant across captures.

This is not an accessibility audit. It cannot detect clipping if the captured string already includes hidden characters, infer labels from pixels, distinguish intentionally different wording, or determine that a control can be reached or operated.
