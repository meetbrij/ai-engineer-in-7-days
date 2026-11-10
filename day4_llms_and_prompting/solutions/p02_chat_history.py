"""P02 - Chat History with a Token Budget  [Medium]  - SOLUTION

Original problem (not from LeetCode).

Chat apps resend the whole conversation every turn, so long chats would
eventually overflow the context window (and cost more each turn). Write a
ChatHistory class that keeps the conversation within a token budget.

    history = ChatHistory("You are a support agent.", max_tokens=200)
    history.add_user("Hi")
    history.add_assistant("Hello! How can I help?")
    history.messages()   # what you send to the model

messages() returns:
  - the system message first, always
  - then as many of the most RECENT user/assistant messages as fit, so that
    estimate_messages_tokens(result) <= max_tokens (helper given below)
  - drop the OLDEST messages first
  - the newest message is always kept, even if it alone exceeds the budget
  - the kept turns must not start with an "assistant" message (an answer
    without its question confuses models): drop it too
The full history is kept internally; trimming only affects what messages()
returns. `len(history)` is the number of user + assistant messages stored.

Concepts: classes, list slicing, context-window management.

Run the tests:
    uv run pytest day4_llms_and_prompting/solutions/p02_chat_history.py
"""

import math


def estimate_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)


def estimate_messages_tokens(messages: list[dict]) -> int:
    return sum(estimate_tokens(m["content"]) + 4 for m in messages) + 3


class ChatHistory:
    def __init__(self, system_prompt: str, max_tokens: int):
        self.system = {"role": "system", "content": system_prompt}
        self.max_tokens = max_tokens
        self.turns: list[dict] = []

    def add_user(self, text: str) -> None:
        self.turns.append({"role": "user", "content": text})

    def add_assistant(self, text: str) -> None:
        self.turns.append({"role": "assistant", "content": text})

    def __len__(self) -> int:
        return len(self.turns)

    def messages(self) -> list[dict]:
        kept = list(self.turns)
        # drop the oldest until it fits, but always keep the newest message
        while (
            len(kept) > 1
            and estimate_messages_tokens([self.system, *kept]) > self.max_tokens
        ):
            kept.pop(0)
        if len(kept) > 1 and kept[0]["role"] == "assistant":
            kept.pop(0)  # don't start with an answer whose question was dropped
        return [self.system, *kept]


# --- Tests: don't edit below this line ---------------------------------------

SYSTEM = "You are a support agent."  # 24 chars -> 6 tokens


def make(max_tokens: int, n_pairs: int) -> ChatHistory:
    history = ChatHistory(SYSTEM, max_tokens=max_tokens)
    for i in range(n_pairs):
        history.add_user(f"question {i} " + "q" * 28)  # 40 chars -> 10 tokens
        history.add_assistant(f"answer {i} " + "a" * 30)  # 40 chars -> 10 tokens
    return history


def test_everything_fits():
    history = make(max_tokens=1000, n_pairs=2)
    msgs = history.messages()
    assert msgs[0] == {"role": "system", "content": SYSTEM}
    assert [m["role"] for m in msgs[1:]] == ["user", "assistant", "user", "assistant"]
    assert len(history) == 4


def test_trims_oldest_first():
    history = make(max_tokens=70, n_pairs=5)  # system 10 + 3, each turn 14
    msgs = history.messages()
    assert estimate_messages_tokens(msgs) <= 70
    assert msgs[-1]["content"].startswith("answer 4")
    assert msgs[1]["role"] == "user"
    # 13 + 4 turns x 14 = 69 fits; a 5th turn would be 83
    assert [m["content"].split()[1] for m in msgs[1:]] == ["3", "3", "4", "4"]
    assert len(history) == 10  # full history kept internally


def test_never_starts_with_assistant():
    history = make(max_tokens=60, n_pairs=3)  # fits 3 turns: a1, q2, a2
    msgs = history.messages()
    assert msgs[1]["role"] == "user"
    assert [m["content"].split()[1] for m in msgs[1:]] == ["2", "2"]


def test_newest_message_always_kept():
    history = ChatHistory(SYSTEM, max_tokens=10)
    history.add_user("x" * 400)
    msgs = history.messages()
    assert len(msgs) == 2
    assert msgs[1]["content"] == "x" * 400


def test_empty():
    assert ChatHistory(SYSTEM, 100).messages() == [
        {"role": "system", "content": SYSTEM}
    ]


def test_messages_returns_a_copy():
    history = make(max_tokens=1000, n_pairs=1)
    history.messages().append({"role": "user", "content": "sneaky"})
    assert len(history.messages()) == 3
