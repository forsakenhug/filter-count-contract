# Filter Count Contract

Check that a filtering parser reports the number of rows it actually drops. This fixture checker catches negative counts, discrepancies such as a character count subtracted from a line count, and positive off-by-one counts.

```json
{
  "cases": [{
    "id": "label-instruction-and-build-message",
    "input_rows": 3,
    "result": {
      "asm": [{"text": ".main"}, {"text": "LDA #1"}],
      "filteredCount": 1
    }
  }]
}
```

`python filter_count_contract.py snapshot.json` reports disagreements without printing the parsed lines. Exit 0 means all fixtures agree, 1 means disagreement, and 2 means invalid input. Run tests with `python -m unittest -v` (Python 3.10+, no dependencies).

Record the input row count independently using the parser's documented counting boundary. The tool does not try to infer the boundary from line endings, run a compiler, or validate the contents of the emitted rows. Use only for paths that emit at most one output row per input row. This is not a patch to any parser.
