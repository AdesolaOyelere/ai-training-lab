# Function Schema Validator — Results

- Calls: **14**
- Accuracy: **1.0**

| ID | Tool | Expected | Actual | Errors |
|---|---|---|---|---|
| `valid-minimal-event` | create_event | True | True | — |
| `valid-nested-event` | create_event | True | True | — |
| `missing-required-date` | create_event | False | False | $.date: required property missing |
| `unexpected-extra-property` | create_event | False | False | $.duration_minutes: additional property not allowed |
| `too-many-attendees` | create_event | False | False | $.attendees: expected at most 10 items, got 11 |
| `nested-location-missing-city` | create_event | False | False | $.location.city: required property missing |
| `valid-flight-search` | search_flights | True | True | — |
| `passengers-out-of-range` | search_flights | False | False | $.passengers: 15 exceeds maximum 9 |
| `invalid-cabin-class-enum` | search_flights | False | False | $.cabin_class: 'middle' is not one of ['economy', 'premium', 'business', 'first'] |
| `origin-code-too-short` | search_flights | False | False | $.origin: length 2 is below minLength 3 |
| `valid-thermostat` | set_thermostat | True | True | — |
| `temp-as-bool-not-number` | set_thermostat | False | False | $.target_temp: expected type 'number', got boolean |
| `mode-wrong-type` | set_thermostat | False | False | $.mode: expected type 'string', got list |
| `unknown-tool` | delete_calendar | False | False | unknown tool: 'delete_calendar' |
