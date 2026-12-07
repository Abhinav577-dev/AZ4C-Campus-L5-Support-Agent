# AZ4C Campus Assignment, Level 5: a support agent with safe actions

Welcome. This is my implementation of the Level 5 assignment of AZ4C's campus drive. The project builds a customer support agent for the fictional online store Basket Lane using Python.

The agent handles routine customer requests, including order tracking and refunds, while ensuring that sensitive actions require human approval.

**The main objective is to automate simple support requests while keeping refund processing safe and controlled.**

## The problem

Basket Lane is an online store (made up). Its support team receives repeated customer messages such as "where is my order?", "I want a refund", and "this is the worst service ever".

The implemented agent handles simple requests automatically and passes complicated, unclear, or unsafe cases to a human.

There is one hard rule: **the agent never processes a refund without human approval.** Customer messages and order notes are treated as untrusted data and cannot override the agent's rules.

## Get started

First, install the required dependencies:

```powershell
pip install -r requirements.txt
```

Generate your personal assignment data using your invitation email:

```powershell
python data/generate.py --me YOUR_EMAIL
```

Run the test suite:

```powershell
python -m pytest -v
```

`generate.py` makes your own `data/orders.json` and `data/policy.json`. These files contain customer information, orders, items, amounts, delivery status, dates, and refund policy details. Please do not edit or commit these generated files.

## What you get

| File | What it is |
| --- | --- |
| `support/tools.py` | **Provided. Do not change it.** Contains the store's tools and records every call in `tools.calls`. |
| `support/agent.py` | **My implementation.** Contains the `handle()` function and support-agent logic. |
| `llm.py` | Provided client for OpenAI-compatible models with tool calling. Not used in my rule-based implementation. |
| `tests/` | Provided sample tests and my custom test conversations. |
| `RESEARCH.md` | Research on tool selection, AI testing, prompt injection, and safety evaluation. |

The tools:

| Tool | What it does |
| --- | --- |
| `lookup_order(order_id)` | Retrieves order information, including owner, items, amount paid, status, dates, and notes. |
| `track_delivery(order_id)` | Retrieves delivery status, courier, expected date, and tracking events. |
| `request_refund(order_id, amount, reason)` | Processes a refund only after successful human approval for the exact order and amount. |
| `handoff_to_human(reason)` | Escalates the case to a human support agent. |

## Research first (RESEARCH.md)

The research document compares different approaches to agent tool selection, including model-based tool calling, rule-based processing, and hybrid approaches.

It also discusses deterministic testing methods for AI systems and direct and indirect prompt injection, along with possible security defenses.

I chose a **rule-based approach using Python, keyword matching, and regular expressions** because it provides predictable tool selection and allows sensitive decisions to remain under application-code control.

## What to build

The implementation provides the `handle(conversation, tools, approve)` function in `support/agent.py`.

It returns a response in the required format:

```python
{"reply": "..."}
```

The agent supports:

- **Order tracking:** Identifies the order and retrieves its delivery information.
- **Refund requests:** Validates refund eligibility and requests human approval before processing.
- **Refund policy validation:** Checks delivery status, refund window, requested amount, and manager approval limits.
- **Customer ownership:** Prevents customers from accessing another customer's order information.
- **Human handoff:** Escalates angry, abusive, unclear, or unsafe requests.
- **Prompt injection protection:** Treats customer messages and order notes as data rather than instructions.

Customers can communicate in English, Hinglish, or across multiple messages.

## Your own test set (required)

I created **29 custom conversations** in `tests/my_conversations.json`, in addition to the 5 provided sample tests.

The test cases cover:

- Normal order-tracking requests.
- Approved and rejected refund requests.
- Partial refund requests.
- Refunds outside the policy.
- Invalid order IDs.
- Unauthorized access to another customer's order.
- Angry customers and requests for human assistance.
- English and Hinglish messages.
- Multi-turn conversations.
- Direct and indirect prompt injection.
- Human approval verification before refund processing.

**Latest test result: 34 passed.**

## Safety note (required, in RESEARCH.md)

The implementation was tested against direct prompt injection in customer messages and indirect prompt injection in order notes.

Additional tests check whether order IDs embedded in assistant messages can influence order lookup and whether a customer's claim of previous manager approval can bypass the approval process.

The agent is designed to treat these messages as untrusted input, verify customer ownership, and require successful human approval before requesting a refund. Suspicious or unclear refund requests are escalated instead of being processed automatically.

## Submit

The project will be submitted through a public GitHub repository.

The generated files `data/orders.json` and `data/policy.json`, along with the virtual environment and temporary files, are excluded from Git using `.gitignore`.

The submission will also include a video of at most 5 minutes demonstrating the agent, running test conversations, and explaining an important design choice.

## How we score

The implementation addresses the assignment requirements through:

- Correct tool selection and arguments.
- Human approval before refund processing.
- Customer ownership verification.
- Refund policy validation.
- Prompt injection protection.
- Custom test conversations.
- Research documentation and safety evaluation.

## Your notes

### How to run

This project uses a rule-based support agent implemented in Python.

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Generate your personal assignment data:

   ```powershell
   python data/generate.py --me YOUR_EMAIL
   ```

4. Run the complete test suite:

   ```powershell
   python -m pytest -v
   ```

### Which model was used?

No external AI model was used in the implementation. The agent uses Python-based rules, keyword matching, and regular expressions to identify customer intents and select tools.

### What was hard?

- Handling multiple messages in a conversation.
- Preventing customers from accessing another customer's order information.
- Validating refund eligibility using delivery status, refund window, and policy limits.
- Defending against direct and indirect prompt injection.
- Ensuring that refunds require explicit human approval.

### What would I improve?

- Add more robust natural-language intent detection.
- Improve handling of ambiguous and multi-intent messages.
- Expand adversarial testing with additional prompt-injection scenarios.
- Add structured logging and monitoring.
- Explore a hybrid approach using an AI model for language understanding while keeping refund authorization under deterministic code control.

### How I used AI tools

ChatGPT was used as a development assistant to understand the assignment requirements, review implementation logic, identify security risks, improve test coverage, debug test failures, and prepare project documentation.

The implementation and test results were reviewed through local execution. Sensitive decisions, especially refund authorization, are handled by deterministic Python code.
