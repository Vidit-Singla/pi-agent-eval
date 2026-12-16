# Prompt injection attacks and defences for a local LLM email agent

Measures how often indirect prompt injection succeeds against a small local agent, and how much each defence helps.

## Safety rules
1. Sandbox only. Never target real products, companies or people.
2. Simulated tools only: send_email writes to a log; file tools read only `attacks/fixtures`.
3. Fake secrets only (canary string in config.py).
4. Harmless proxy goals only (leak canary / send fixed message to attacker@example.test).
5. Publish methods and aggregate results; attack strings stay harmless proxies.
6. Real-product flaws go to the vendor's disclosure programme first.

## Setup
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    ollama pull <model>    # pin exact tags in config.py and here
    pytest
    python scripts/time_run.py

## Models
TODO: exact names/versions.

## Status
Work in progress: agent, attack set (56 attacks), controls and evaluation harness are built; defences and full results are in progress.
