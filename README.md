AutoCoder turns natural language requests into modular Python packages with docs and Pytest suites.  
It runs a small multi-agent loop: **Planner → Coder → Tester → Fixer**, iterating until tests pass.

##  Features
- Natural language → **package spec** (modules, summary)
- Generates **Python package + README + tests (Pytest)**
- Runs tests and **auto-fixes** failures in a loop
- Pluggable LLMs via OpenAI-compatible API (OpenRouter, OpenAI, DeepSeek, etc.)