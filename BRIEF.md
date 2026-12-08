# OCS Copilot — project brief (P1, Dec 8–17, 2026)

## One line

An AI assistant that answers "why is my bill this high?" by pulling a subscriber's usage and tariff through tools, re-rating the usage the way an online charging system (OCS) would, explaining the bill line by line, and flagging possible rating errors for a human to approve.

## Problem

Billing complaints end up with level-2 support, where someone manually checks usage records (CDRs), the tariff and the balance. It is slow and repetitive. Imashi ran a live OCS at Dialog, so she knows the domain. All data in this project is **synthetic**; nothing comes from Dialog.

## Design rule

**Claude never does the money math or holds the data.** Deterministic Python does the rating and data lookup. Claude decides which tool to call, interprets the results and explains them in plain language. That is what makes it a tool-using agent, and it is why the rating engine is written by hand.

## Rating rules (synthetic, editable)

Monthly fee €15 with allowances of 5,000 MB data, 100 voice minutes, 50 SMS. Above the allowance: data €0.002/MB, voice €0.05/min, SMS €0.08 each.

## Worked example

Usage: 5,800 MB, 120 min, 40 SMS → overage 800 MB × 0.002 = €1.60, 20 min × 0.05 = €1.00, SMS within allowance. Correct bill = 15 + 1.60 + 1.00 = **€17.60**.
Injected error: data overage billed at 0.02 instead of 0.002 → billed €32.00. The agent re-rates, sees a €14.40 difference, and returns: "possible rating error: wrong data overage rate; suggested refund €14.40; needs human approval."

## Parts

| Part | Written by | Notes |
| --- | --- | --- |
| `data.py` / `generate_data.py` | hand | subscribers, tariffs, usage records, billed amounts; 20 subscribers, fixed seed |
| Rating engine: `rate_record`, `rate_month` | hand | deterministic, tested with `assert` |
| Tools: `get_usage`, `get_tariff`, `get_balance` | hand | plain Python functions exposed to Claude |
| Agent loop | hand | send question to Claude, run the tools it asks for, send results back, repeat until it answers |
| Verdict | hand | JSON: error found yes/no, error type, explanation, suggested refund |
| Human approval | hand | the agent never issues a refund itself (low autonomy level) |
| Error injection (5 types) | hand | wrong tariff, double charge, roaming misclassified, missing record, allowance not applied; each case has a known answer |
| Eval | hand | 30 cases; score = errors found and 0 false refunds; one number in the README, plus cost per conversation |
| Streamlit UI, README polish, diagram | Claude Code allowed | say so in the README |

## Agent flow

Question → Claude → calls `get_usage`, `get_tariff`, `get_balance` → rating engine re-rates → compare with billed amount → verdict + explanation → human approves or rejects any refund.

## Done means

Runs from one command; README with architecture diagram; eval number such as "found 26 of 30 injected errors, 0 false refunds"; 1-minute demo; public repo `ocs-copilot`; LinkedIn Projects entry.

## Why it matters

Shows tool use, evaluation and a real telecom process in one demo (AI engineer and forward deployed engineer story). It also matches the 6G white paper's pattern for trustworthy AI-native operations: bounded autonomy, deterministic tools and measured accuracy.

## Later (v2, January)

RAG over 3GPP charging specs (TS 32.240 / 32.290 / 32.291), MCP server for the billing data, Docker Compose.
