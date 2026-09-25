# AI-Infra-Orchestrator: Autonomous Self-Healing IaC Engine
> **Closed-Loop IaC Resilience & Incident Remediation with Strict Separation of Duties (SoD)**

[![Agent CI & Syntax Validation](https://github.com/ceur50eubt-beep/ai-infra-orchestrator/actions/workflows/agent_ci.yml/badge.svg)](https://github.com/ceur50eubt-beep/ai-infra-orchestrator/actions/workflows/agent_ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An enterprise-grade autonomous operations framework that dynamically detects, diagnoses, and remediates Infrastructure as Code (**Terraform**) execution errors. By combining LLM reflection engines with deterministic AST-level defensive parsing, this orchestrator achieves **closed-loop self-healing** while strictly preserving infrastructure security boundaries.

---

## 1. Architectural Highlights

* **Separation of Duties (SoD)**: Architecturally isolates the **Blueprint Tier** (static infrastructure law/governance) from the **Orchestrator Tier** (dynamic execution engine). The AI agent is physically sandboxed and cannot overwrite its own boundary policies.
* **Autonomous Error Interception**: Automatically intercepts stdout/stderr exit signals during `terraform plan` and `terraform apply` runs to extract precise failure stack traces.
* **Defensive Parsing & Anti-Hallucination**: Filters markdown artifacts, backticks, and hallucinated comments from LLM outputs using deterministic sanitization before writing to `.tf` configurations.
* **Context-Aware Reflection Loop**: Feeds historical execution failures and current workspace states back into the prompt context, achieving iterative convergence without human intervention.

---

## 2. Self-Healing Closed-Loop Flow

```text
      ┌────────────────────────────────────────────────────────┐
      │             Target Workspace (Terraform)               │
      └──────────────────────────┬─────────────────────────────┘
                                 │
                   [ 1. terraform plan / apply ]
                                 ▼
                     ┌───────────────────────┐
                     │ Exit Code != 0 (Fail) │
                     └───────────┬───────────┘
                                 │
                   [ 2. Capture stderr & state ]
                                 ▼
      =================== Orchestrator Layer ===================
      │                                                        │
      │  [ 3. Error Interceptor & Prompt Synthesizer ]         │
      │  - Extracts missing providers, backend locks, syntax   │
      │                          │                             │
      │                          ▼                             │
      │  [ 4. Reflection Engine (LLM / Gemini API) ]           │
      │  - Analyzes root cause & synthesizes diff patch        │
      │                          │                             │
      │                          ▼                             │
      │  [ 5. Defensive Parsing & Sanitization Gateway ]       │
      │  - Strips markdown formatting & validates HCL syntax   │
      │                          │                             │
      │                          ▼                             │
      │  [ 6. Atomic File Patching & Re-evaluation ]           │
      │  - Writes fix (e.g., backend.tf) & retries execution   │
      │                                                        │
      ==========================================================
                                 │
                    [ 7. Re-test: Exit Code == 0 ]
                                 ▼
                    ┌─────────────────────────┐
                    │ Infrastructure Restored │
                    └─────────────────────────┘
```

---

## 3. Directory Structure

```text
ai-infra-orchestrator/
├── README.md
├── requirements.txt                   # Orchestrator Python dependencies
├── .gitignore
├── .github/
│   └── workflows/
│       └── agent_ci.yml               # Automated syntax and dependency CI check
└── python_agent/
    ├── agent.py                       # Self-healing orchestration loop & subprocess controller
    └── prompts.py                     # Context reflection templates & defensive parsing logic
```

---

## 4. Quickstart & Local Demonstration

### Prerequisites
* Python 3.10+
* Terraform >= 1.5.0
* Google Gemini API Key (`GEMINI_API_KEY`)

```bash
# 1. Setup virtual environment and dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Configure environment variables
export GEMINI_API_KEY="your-api-key-here"
export TF_BLUEPRINT_DIR="../aws-3tier-architecture-terraform"

# 3. Launch the autonomous self-healing agent
python python_agent/agent.py
```

### Simulated Remediation Output
```text
[ORCHESTRATOR] Monitoring target directory: ../aws-3tier-architecture-terraform
[ORCHESTRATOR] Running: terraform plan
[ALERT] Execution failed with exit code 1.
[REASONING] LLM detected: Missing required S3 state backend configuration block.
[DEFENSIVE-PARSER] Sanitizing LLM patch output... Stripped 2 markdown tags.
[PATCH] Successfully applied fix to backend.tf.
[VERIFICATION] Re-running: terraform plan
[SUCCESS] Plan completed successfully. Desired state converged in 1 iteration.
```

---

## 5. SRE & Platform Engineering Takeaways

* **Radical MTTR Reduction**: Cuts incident remediation cycles from hours of manual engineer triage to sub-minute automated convergence.
* **Deterministic Blast-Radius Containment**: Sandboxed execution rules prevent automated agents from executing unapproved privileged operations (`rm`, `DROP`, or IAM escalation).
* **Toil Elimination**: Automates repetitive drift correction and configuration patching, freeing platform teams for higher-leverage architecture design.
