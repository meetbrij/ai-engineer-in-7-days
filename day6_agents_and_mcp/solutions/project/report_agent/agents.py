"""The three LLM roles: analyst (an agent with tools), writer and reviewer.

The prompts are given. Read them: they're part of the design.
"""

from dataclasses import dataclass

from openai import AsyncOpenAI
from pydantic import BaseModel, ValidationError

from report_agent.toolbox import McpToolbox

ANALYST_PROMPT = """You are a data analyst for an online store.
Answer the question using ONLY numbers returned by your tools; never estimate
or invent figures. Call the tools as many times as you need, one question at a
time. When you have enough, reply with your findings as short bullet points,
each with the exact figures. Don't write the report itself."""

WRITER_PROMPT = """You write short business reports for store managers.
Use ONLY the facts in <findings>: no other numbers, no speculation about causes
the findings don't support. Format: a title line starting with "# ", a
one-sentence summary, then 3 to 6 bullet points, then a "Next steps" line.
At most 200 words."""

REVIEWER_PROMPT = """You review business reports before a manager sees them.
Check the report against <findings>: every number must appear in the findings,
the question must be answered, and the report must follow the format (title,
summary, 3 to 6 bullets, next steps, at most 200 words). Approve only if all
checks pass; otherwise list each problem as a short, specific issue."""

INCOMPLETE = (
    "Analysis incomplete: the step limit was reached before the analyst finished."
)
INVALID_REVIEW = "The reviewer's reply was not valid JSON; review the report manually."


@dataclass
class Findings:
    text: str
    tool_calls: int
    complete: bool


class Review(BaseModel):
    approved: bool
    issues: list[str] = []


async def run_analyst(
    llm: AsyncOpenAI, model: str, toolbox: McpToolbox, question: str, max_steps: int = 8
) -> Findings:
    """The analyst agent: an agent loop (p03) over the toolbox's MCP tools.

    messages start as [system ANALYST_PROMPT, user question]. Each step calls
        await llm.chat.completions.create(model=model, messages=messages,
                                          tools=toolbox.tools, temperature=0)
    Tool calls: append the assistant message (message.model_dump(
    exclude_none=True)), run every call with toolbox.call(name, arguments)
    and append a "tool" message for each. No tool calls: return
    Findings(content.strip(), <tool calls made>, complete=True).
    After max_steps LLM calls: Findings(INCOMPLETE, <tool calls made>, False).
    """
    messages: list[dict] = [
        {"role": "system", "content": ANALYST_PROMPT},
        {"role": "user", "content": question},
    ]
    calls = 0
    for _ in range(max_steps):
        response = await llm.chat.completions.create(
            model=model, messages=messages, tools=toolbox.tools, temperature=0
        )
        message = response.choices[0].message
        if not message.tool_calls:
            return Findings((message.content or "").strip(), calls, True)
        messages.append(message.model_dump(exclude_none=True))
        for call in message.tool_calls:
            result = await toolbox.call(call.function.name, call.function.arguments)
            calls += 1
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": result}
            )
    return Findings(INCOMPLETE, calls, False)


def writer_messages(question: str, findings: str, feedback: list[str]) -> list[dict]:
    """[system WRITER_PROMPT, user] where the user content is

        Question: <question>

        <findings>
        <findings>
        </findings>

    and, if there is feedback, then

        (blank line)
        Revise the report to fix these issues:
        - <issue 1>
        - <issue 2>
    """
    content = f"Question: {question}\n\n<findings>\n{findings}\n</findings>"
    if feedback:
        content += "\n\nRevise the report to fix these issues:\n"
        content += "\n".join(f"- {issue}" for issue in feedback)
    return [
        {"role": "system", "content": WRITER_PROMPT},
        {"role": "user", "content": content},
    ]


async def write_report(
    llm: AsyncOpenAI,
    model: str,
    question: str,
    findings: str,
    feedback: list[str] | None = None,
) -> str:
    """One call with writer_messages(...) and temperature=0.3; return the
    stripped content."""
    response = await llm.chat.completions.create(
        model=model,
        messages=writer_messages(question, findings, feedback or []),
        temperature=0.3,
    )
    return (response.choices[0].message.content or "").strip()


async def review_report(
    llm: AsyncOpenAI, model: str, question: str, findings: str, report: str
) -> Review:
    """One call, temperature=0, with schema-constrained output:
        response_format={"type": "json_schema", "json_schema":
                         {"name": "review", "schema": Review.model_json_schema()}}
    messages: [system REVIEWER_PROMPT, user] where the user content is

        Question: <question>

        <findings>
        <findings>
        </findings>

        <report>
        <report>
        </report>

    Parse with Review.model_validate_json. If that fails, return
    Review(approved=False, issues=[INVALID_REVIEW]).
    """
    content = (
        f"Question: {question}\n\n<findings>\n{findings}\n</findings>\n\n"
        f"<report>\n{report}\n</report>"
    )
    response = await llm.chat.completions.create(
        model=model,
        temperature=0,
        messages=[
            {"role": "system", "content": REVIEWER_PROMPT},
            {"role": "user", "content": content},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "review", "schema": Review.model_json_schema()},
        },
    )
    try:
        return Review.model_validate_json(response.choices[0].message.content or "")
    except ValidationError:
        return Review(approved=False, issues=[INVALID_REVIEW])
