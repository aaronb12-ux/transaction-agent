import json, sys
from datetime import datetime
import anthropic
from tools import run_sql_query, get_customer_profile, flag_for_review

client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY from the environment
MODEL = "claude-sonnet-5-5"
MAX_STEPS = 8

SYSTEM = f"""You are a transaction-review assistant for a bank's compliance team. 
Today's date is {datetime.now().date()}.

Database (SQLite):
  customers(id, name, country, risk_rating)
  transactions(id, customer_id, amount, country, timestamp)  -- timestamp is an ISO 8601 string

Use the tools to look up data. Base every answer only on tool results.
Never invent customers or amounts. If the data doesn't show something, say so."""

TOOLS = [
    {
        "name": "run_sql_query",
        "description": "Run a read-only SELECT query against the bank database and return rows.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "A single SQLite SELECT statement."}},
            "required": ["query"],
        },
    },
    {
        "name": "get_customer_profile",
        "description": "Get a customer's profile and transaction summary by customer id.",
        "input_schema": {
            "type": "object",
            "properties": {"customer_id": {"type": "integer"}},
            "required": ["customer_id"],
        },
    },
    {
        "name": "flag_for_review",
        "description": "Flag a customer for human review, with a short reason.",
        "input_schema": {
            "type": "object",
            "properties": {"customer_id": {"type": "integer"}, "reason": {"type": "string"}},
            "required": ["customer_id", "reason"],
        },
    },
]

TOOL_FUNCS = { #safeguard -> agent can only return functions in this tool
    "run_sql_query": run_sql_query,
    "get_customer_profile": get_customer_profile,
    "flag_for_review": flag_for_review,
}

def run_agent(question: str, verbose: bool = True, trace=None) -> str:
    messages = [{"role": "user", "content": question}] #API has no memory -> store all messages and responses here

    for _ in range(MAX_STEPS):
        response = client.messages.create(
            model=MODEL, max_tokens=1024,
            system=SYSTEM, tools=TOOLS, messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                if trace is not None:
                        trace.append(block.name)
                if verbose:
                    print(f"  [tool] {block.name}({block.input})")
                func = TOOL_FUNCS.get(block.name)
                try:
                    result = func(**block.input) if func else {"error": f"Unknown tool {block.name}"}
                except Exception as e:
                    result = {"error": str(e)}
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result),
                })
        messages.append({"role": "user", "content": tool_results})

    return "Stopped: hit the maximum number of steps."

if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or input("Question: ")
    print(run_agent(q))