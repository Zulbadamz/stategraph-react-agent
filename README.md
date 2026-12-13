# State-Graph ReAct Agent
Custom directed graph, SQLite checkpoints, simulated operations only.
```mermaid
stateDiagram-v2
  [*] --> agent_node
  agent_node --> circuit_breaker_node: tool calls
  agent_node --> [*]: answer
  circuit_breaker_node --> error_node: duplicate or limit
  circuit_breaker_node --> human_approval_gate: sensitive
  circuit_breaker_node --> tool_executor_node: safe
  human_approval_gate --> tool_executor_node: approved
  human_approval_gate --> abort_recovery: rejected
  tool_executor_node --> agent_node
  error_node --> [*]
  abort_recovery --> [*]
```
Python 3.11, uv sync, copy .env.example to .env and set OpenAI key. Run `uv run python -m streamlit run src/app.py` and `uv run python -m pytest -v`. Docker: `docker compose up --build`.
State includes messages, iteration count, hashes, pending approval ticket, decision, queue, trace and simulated operations. Each session gets a random thread ID. SQLite transactions serialize updates. Approval resumes the stored call with its ticket; rejection cancels queued calls. Six reasoning cycles and six tool calls maximum. Sorted JSON SHA-256 detects repeats. Metrics and billing are safe; scaling and transfers require approval. All data is fictional. No production authentication or real external mutation integration is provided. Tests use scripted planners, not live OpenAI. See ai_prompt_log.md for audit status.
