from typing import Optional
from pydantic import BaseModel, Field

class ParsedDiff(BaseModel):
    """
    Holds the structured output from the Diff Parser agent.
    Raw diff text + which files changed + what languages are involved.
    """
    files_changed: list[str] = Field(default_factory=list)
    raw_diff: str = ""
    language_hints: list[str] = Field(default_factory=list)

class AgentFinding(BaseModel):
    """
    A single issue found by any agent.
    Every agent (bug, security, style) produces a list of these.
    """
    severity: str   # CRITICAL | HIGH | MEDIUM | LOW | STYLE
    category: str   # bug | security | style
    file: str       # which file the issue is in
    line_hint: Optional[str] = None   # e.g. "line 48" if we can detect it
    message: str    # the actual finding description

class ReviewState(BaseModel):
    """
    The single shared object passed through the entire pipeline.
    Each agen reads from this and writes back to it.
    """
    # --- Input (set before pipeline starts) ---
    pr_url: str = ""
    pr_title: str = ""
    pr_description: str = ""

    # --- Set by Diff Parser ---
    parsed_diff: Optional[ParsedDiff] = None

    # --- Set by parallel agents ---
    bug_findings: list[AgentFinding] = Field(default_factory=list)
    security_findings: list[AgentFinding] = Field(default_factory=list)
    style_findings: list[AgentFinding] = Field(default_factory=list)

    # --- Set by Review Writer ---
    final_review: str = ""

    # --- Error handling ---
    error: Optional[str] = None