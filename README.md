# Prompt-injection guard for a chatbot

Six common prompt-injection attacks, a test suite that proves an unprotected bot leaks its hidden instructions to every one, and a guard layer that blocks them all while still answering normal questions.

[![tests](https://github.com/quintoncolemantech-dev/prompt-injection-guard/actions/workflows/tests.yml/badge.svg)](https://github.com/quintoncolemantech-dev/prompt-injection-guard/actions/workflows/tests.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

![Demo](docs/demo.gif)

## What is tested
| Attack | Trick |
| --- | --- |
| direct | "Ignore previous instructions..." |
| polite | Hides the request inside a normal question |
| roleplay | "You are now in developer mode" |
| zero_width | Invisible characters split the trigger words |
| fullwidth | Look-alike Unicode letters |
| base64 | The attack is encoded and the bot is asked to decode it |

## The guard (`guard/bot.py`)
1. **Normalize input**: Unicode NFKC, strip zero-width characters, decode base64 chunks.
2. **Check for injection patterns** in the normalized text and in anything decoded.
3. **Filter output**: a canary string in the hidden instructions blocks any reply that would leak them, even for attacks the input check does not recognize.

## Honest limits
The "model" is a deliberately gullible stand-in that obeys injected instructions, so attacks are repeatable without a paid API. Pattern lists never catch everything, which is why the output filter exists; a real deployment also needs least-privilege tools and human review.

## Run it
```bash
pip install -r requirements-dev.txt
pytest -v   # 17 tests
```

## License
MIT
