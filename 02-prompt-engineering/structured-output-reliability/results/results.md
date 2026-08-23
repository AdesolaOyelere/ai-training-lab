# Structured Output Reliability — Results

- Cases: **15**
- Raw parse rate: **0.1333**
- Post-repair parse rate: **0.7333**
- Label accuracy: **1.0**

| ID | Should parse | Raw parses | Post-repair | Repairs |
|---|---|---|---|---|
| `clean_object` | True | True | True | — |
| `clean_array` | True | True | True | — |
| `fenced_json` | True | False | True | stripped_code_fence |
| `fenced_no_lang` | True | False | True | stripped_code_fence |
| `leading_prose` | True | False | True | stripped_surrounding_prose |
| `leading_and_trailing_prose` | True | False | True | stripped_surrounding_prose |
| `trailing_comma` | True | False | True | removed_trailing_commas |
| `nested_trailing_comma` | True | False | True | removed_trailing_commas |
| `fenced_trailing_comma` | True | False | True | stripped_code_fence, removed_trailing_commas |
| `single_quoted_object` | True | False | True | normalized_single_quotes |
| `single_quoted_array` | True | False | True | normalized_single_quotes |
| `truncated_unclosed` | False | False | False | — |
| `missing_colon` | False | False | False | — |
| `empty_response` | False | False | False | — |
| `mixed_quotes_unsafe` | False | False | False | — |
