

\# AuditPilot



\## AI-Powered Multi-Agent Financial Audit Copilot



AuditPilot is a financial audit automation prototype

that combines multi-agent AI architecture, deterministic

financial analysis, policy retrieval, risk scoring,

evidence verification and human approval.



Built using Google Agent Development Kit (ADK),

Gemini, Python and Scikit-learn.



\## Project Status



Part 1: Offline implementation and testing completed.



Live Gemini integration testing remains pending

because of API availability errors.



Part 2: Docker and AWS deployment planned.



\## Core Features



\- Synthetic financial dataset generation

\- Financial data validation

\- Trial balance reconciliation

\- Duplicate payment detection

\- Split payment detection

\- Benford's Law analysis

\- Suspicious weekend payment detection

\- Vendor verification

\- Employee-vendor bank account conflict detection

\- Financial ratio analysis

\- Policy RAG using TF-IDF

\- Deterministic risk scoring

\- Pydantic finding validation

\- Bounded evidence verification

\- Automated audit memorandum generation

\- Human sign-off restrictions

\- Allowlisted application logging

\- Precision, recall and F1 evaluation



\## Architecture



```mermaid

graph TD

&#x20;   A\[Audit Lead] --> B\[Intake Agent]

&#x20;   B --> C{Validation Gate}

&#x20;   C -->|Blocked| X\[Stop Audit]

&#x20;   C -->|Allowed or Diagnostic| D\[Parallel Specialists]

&#x20;   D --> E\[Anomaly Agent]

&#x20;   D --> F\[Vendor Agent]

&#x20;   D --> G\[Ratio Agent]

&#x20;   D --> H\[Policy RAG Agent]

&#x20;   E --> I\[Risk Scoring Agent]

&#x20;   F --> I

&#x20;   G --> I

&#x20;   H --> I

&#x20;   I --> J\[Skeptic Agent]

&#x20;   J --> K\[Report Agent]

&#x20;   K --> L\[Draft Memorandum]

&#x20;   L --> M{Human Sign-off}

&#x20;   M -->|Eligible and Approved| N\[Final Memorandum]

&#x20;   M -->|Not Eligible| O\[Remain Draft]

```



\## Technology Stack



| Component | Technology |

|---|---|

| Programming Language | Python 3.12 |

| Agent Framework | Google ADK |

| Language Model | Google Gemini |

| Data Processing | Pandas and NumPy |

| Policy Retrieval | Scikit-learn TF-IDF |

| Schema Validation | Pydantic |

| Testing | Pytest |

| Version Control | Git and GitHub |

| Logging | JSONL |

| Deployment | Docker and AWS - planned |



\## Getting Started



Clone the repository:



```bash

git clone https://github.com/Dhananjaypawar665/auditpilot.git

cd auditpilot

```



Create a virtual environment:



```bash

python -m venv .venv

```



Activate on Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



Install dependencies:



```bash

pip install -r requirements.txt

```



Generate synthetic data:



```bash

python scripts/make\_data.py

```



\## Run Offline



Strict validation mode:



```bash

python -m auditpilot.cli run

```



Diagnostic mode:



```bash

python -m auditpilot.cli run --diagnostic

```



Generated report:



`docs/audit\_memo.md`



Diagnostic mode permits provisional analysis but

never permits final approval.



\## Run Google ADK



Create `auditpilot/.env` locally and configure:



```env

GOOGLE\_GENAI\_USE\_VERTEXAI=FALSE

GOOGLE\_API\_KEY=YOUR\_API\_KEY

```



Never commit API keys.



Set the model and diagnostic mode:



```powershell

$env:AUDITPILOT\_MODEL="gemini-3.8-flash"

$env:AUDITPILOT\_DIAGNOSTIC="1"

```



Start ADK:



```bash

adk web --port 8000

```



Open:



http://127.0.0.1:8000



Enter:



Start financial audit.



Live execution depends on Gemini API availability.



\## Automated Testing



```bash

python -m pytest tests/ -q

```



Latest verified result:



127 passed, 2 deprecation warnings.



\## Evaluation



```bash

python -m evals.evaluate

```



\### Synthetic Dataset



| Metric | Value |

|---|---:|

| Ledger transactions | 6000 |

| Vendors | 120 |

| Employees | 40 |

| Ground truth labels | 61 |

| Financial anomaly labels | 57 |

| Prompt injection labels | 4 |



\### Detection Results



| Category | Precision | Recall | F1 |

|---|---:|---:|---:|

| Duplicate payment | 100% | 100% | 100% |

| Split payment | 100% | 100% | 100% |

| Self approval | 100% | 100% | 100% |

| Ghost vendor | 1.96% | 100% | 3.85% |

| Shared bank account | 50% | 100% | 66.67% |

| Trial balance gap | 100% | 100% | 100% |

| Sunday round payment | 100% | 100% | 100% |



All 57 labelled financial anomalies were detected

on the synthetic dataset.



Results were consistent across three repeated runs

on the same dataset.



Vendor-related ground truth annotations are incomplete.

Unlabelled detections are counted as false positives

by the current evaluation.



These results do not establish generalization

to real or unseen financial datasets.



\## Sample Audit Results



| Metric | Value |

|---|---:|

| Risk findings | 12 |

| Critical findings | 2 |

| High-risk findings | 8 |

| Medium-risk findings | 2 |

| Low-risk findings | 0 |

| Unique flagged transactions | 305 |

| Flagged transaction value | INR 7,309,277.92 |

| Reconciliation difference | INR 25,000 |

| Confirmed observations | 2 |

| Findings requiring more evidence | 10 |



Flagged transaction value is not confirmed loss.



\## Security



\- API keys excluded from version control.

\- Ground truth excluded from version control.

\- Generated reports and logs excluded from Git.

\- Application logging uses allowlisted fields.

\- Financial values calculated by Python tools.

\- Unsupported findings rejected by evidence checks.

\- Offline prompt-injection resistance tested.

\- Diagnostic audits cannot receive final approval.

\- Draft integrity checked using SHA-256.



\## Limitations



\- Synthetic data only.

\- Live Gemini integration remains unverified.

\- Live LLM prompt-injection resistance is unverified.

\- Repeated runs use the same dataset.

\- Human sign-off is a local CLI demonstration,

&#x20; not authenticated enterprise approval.

\- SHA-256 integrity checking is not a digital signature.

\- Risk scoring uses demonstration thresholds.

\- Some policy authorization and aggregate ratio findings

&#x20; require fuller integration into the final memorandum.

\- SequentialAgent and ParallelAgent produce

&#x20; deprecation warnings in the installed ADK version.

\- Not intended as a statutory audit opinion.



\## Roadmap



\### Part 1



\- Financial audit engine

\- Multi-agent architecture

\- Policy retrieval

\- Risk scoring

\- Evidence verification

\- Audit memorandum

\- Security and evaluation



\### Part 2



\- Docker containerization

\- AWS Elastic Container Registry

\- Cloud application deployment

\- AWS Secrets Manager

\- Amazon S3 report storage

\- CloudWatch monitoring

\- CI/CD pipeline

\- Authenticated human approval interface



\## Project Purpose



A portfolio and educational project demonstrating

AI agent orchestration, financial data engineering,

responsible AI, audit automation and cloud DevOps.



