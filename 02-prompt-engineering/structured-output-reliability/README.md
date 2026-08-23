# Structured Output Reliability

> Extract and repair JSON from raw model output — code fences, stray prose,
> trailing commas, single quotes — and measure how much repair actually buys
> you, honestly, including what it can't fix.

**Category:** `02-prompt-engineering` · **Skills:** JSON repair, structured output, prompt engineering, Python

## Problem

"JSON mode" output is not 100% reliable: models wrap the object in a
` ```json ` fence, add "Sure, here's the JSON:" before it, leave a trailing
comma, or use single quotes. Comparing raw `json.loads` success to
post-repair success quantifies how much of that is recoverable — and a
truncated, unclosed object is *not* recoverable without guessing, which this
deliberately refuses to do.

## Approach

`repair.py`'s `extract_and_repair_json(raw_text)` applies repairs in order,
re-attempting a parse after each, and returns `(value, repairs_applied)`:

1. strip a ` ``` ` / ` ```json ` code fence,
2. slice out the outermost `{...}` / `[...]` span, dropping surrounding prose,
3. normalize single quotes to double quotes — **only** when the text has no
   double quotes at all, since a mixed-quote string is ambiguous to rewrite
   safely (an apostrophe inside a double-quoted string would get mangled),
4. remove a trailing comma before `}` / `]`.

Truncated/unclosed JSON is left to fail: there's no well-defined repair for
"the model stopped mid-object," and guessing how to close it would fabricate
content, not recover it.

## How to run

```bash
python -m pytest
python run.py --report
```

## Sample output

15 labeled cases (`results/results.json`):

```
raw parse rate:          0.1333
post-repair parse rate:  0.7333
label accuracy:          1.0
```

| ID | Should parse | Raw parses | Post-repair | Repairs |
|---|---|---|---|---|
| `clean_object` | True | True | True | — |
| `fenced_json` | True | False | True | stripped_code_fence |
| `trailing_comma` | True | False | True | removed_trailing_commas |
| `single_quoted_object` | True | False | True | normalized_single_quotes |
| `truncated_unclosed` | False | False | False | — |
| `mixed_quotes_unsafe` | False | False | False | — |

Repair takes the raw parse rate from 13% to 73% on this set. The remaining
27% (truncated JSON, structurally invalid JSON, and the ambiguous mixed-quote
case) are correctly left unparsed rather than guessed at — label accuracy is
1.0 because "should this parse" is answered correctly for every case,
including the ones it correctly refuses to fix.

## What this demonstrates

- A repair pipeline that tracks *which* repairs fired, not just pass/fail —
  useful for diagnosing which failure mode is actually hurting a pipeline.
- A safety rule (skip single-quote normalization when double quotes are
  already present) chosen deliberately over a more aggressive repair that
  could silently corrupt a valid string.
- An honest limitation: truncation is unrecoverable and is reported as a
  failure, not patched over with a guess.
