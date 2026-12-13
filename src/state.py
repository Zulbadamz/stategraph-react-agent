from typing import TypedDict
class AgentState(TypedDict):
    messages: list[dict]
    iteration_count: int
    executed_tool_hashes: list[str]
    pending_approval: dict | None
    approval_status: str | None
    node: str
    trace: list[str]
    queue: list[dict]
    operations: dict
    force_repeat: bool
