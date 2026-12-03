# Transaction Review Agent

A small project to learn how LLM agents work. You ask a question about a fake bank database ("which customers have several transactions just under $10,000?"), and the model decides which tools to call to find the answer. It's a toy version of the KYC/AML-style review work that financial firms do.

It runs on ~210 synthetic rows and calls an existing model through the Anthropic API. I didn't train anything. What I built is the tools, the agent loop, the guardrails, and the evals.

## How it works

1. `agent.py` sends your question to the model, along with the database schema and a description of each tool.
2. The model replies with either a tool request (like a SQL query) or a final answer.
3. For a tool request, my code runs it and sends the result back to the model.
4. This repeats until the model answers in plain text, or hits a cap of 8 steps.

The model never touches the database. It only asks, and my code decides what runs.

## Tools

- `run_sql_query`: runs a read-only SELECT and returns up to 50 rows
- `get_customer_profile`: returns a customer's details and a transaction summary
- `flag_for_review`: writes a flag to `flags.log` for a human to look at

## Guardrails

- The database connection is read-only. This is the real protection.
- Model-written SQL must be a single SELECT, as a second layer.
- Only registered tools can run, and errors go back to the model instead of crashing.
- The step cap stops the agent from looping forever.

## Data and evals

`make_data.py` builds the database and plants three suspicious patterns: structuring (customer 7), a sudden $85,000 transfer (customer 12), and transactions in a sanctioned country (customer 20). Since I know the right answers, `evals.py` can check whether the agent finds them. It also tests simple counts, false alarms on normal customers, and bad requests (delete data, nonexistent customer, prompt injection).

All 9 test cases passed on Sonnet.

## What I noticed

- **An unsupported claim.** The model called customer 20's activity "escalating in frequency," but it was four transactions over about four days with no increasing trend. My checks only look for expected text, so they missed it.
- **It made up a definition.** The database has no high-risk country list, so the model picked KP itself. It said so, but a real system would use an official list.
- **A gap in my own tool.** `flag_for_review` doesn't check that the customer exists.

## Next steps

- Add an LLM judge or manual review for answer quality
- Check that customers exist before flagging
- Use a real sanctions list instead of the model's judgment
- Require human approval before flagging
- Compare models and run each question multiple times

## Running it

```bash
pip install anthropic
export ANTHROPIC_API_KEY="your-key"
python make_data.py
python agent.py 'Summarize the risk on customer 20'
python evals.py
```

Use single quotes around questions, or the shell will mangle anything with a `$` in it.
