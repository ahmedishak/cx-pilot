# CX-Pilot: Conversational AI Voice Agent & Contact Centre QA Monitor

> **90-Second Live Voice & Escalation Demo:** [Watch Loom Walkthrough](https://www.loom.com/share/7b88fc5bdf614d3fb1b3ce32c0b999f3)

**CX-Pilot** is an end-to-end conversational customer experience (CX) proof of concept built to demonstrate production-grade voice agent orchestration, policy-grounded Retrieval-Augmented Generation (RAG), real-time webhook tool calling, and structured human escalation handovers.

---

## Core Capabilities

* **Low-Latency Voice Orchestration (ElevenLabs Conversational AI + Claude):** Handles natural customer support conversations with strict policy adherence, concise voice-first phrasing, and deterministic guardrail enforcement.
* **Policy-Grounded Knowledge Base (RAG):** Answers returns, delivery SLA, and escalation queries directly from structured Markdown policy documents (`kb/returns_policy.md`, `kb/delivery_slas.md`, `kb/escalation_rules.md`) without hallucinating exceptions.
* **Live Order Lookup Webhooks (FastAPI + ngrok):** Executes real-time `POST /check-order` tool calls to retrieve order status, item details, order value, and carrier tracking numbers (`ORD-101`, `ORD-102`, `ORD-103`).
* **Automated Guardrail & Human Handover (`POST /escalate`):** Enforces a hard **£100 refund threshold** and safety/allergen escalation rules, generating a structured JSON handover payload (customer name, order ID, reason, sentiment, and 2-sentence agent summary) formatted for contact centre platforms such as **Genesys Cloud**.
* **Real-Time QA & Observability Dashboard (Streamlit):** Tracks live API tool calls, human escalation triggers, raw webhook JSON payloads, and prompt iteration benchmarks.

---

## System Architecture

```text
[Customer Voice] 
       │
       ▼
[ElevenLabs Voice Agent + Policy KB (RAG)]
       │
       ├──► POST /check-order (FastAPI via ngrok) ──► Live Order Lookup
       │
       └──► POST /escalate    (FastAPI via ngrok) ──► Genesys Handover JSON
                                                              │
                                                              ▼
                                                [Streamlit QA Dashboard]
