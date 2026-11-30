# AuditPilot

### AI-powered multi-agent financial audit copilot | Automated AWS CI/CD deployment

![Python](https://img.shields.io/badge/Python-3.12-3776AB) ![Google ADK](https://img.shields.io/badge/Google%20ADK-2.15.1-4285F4) ![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED) ![Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-D24939) ![AWS](https://img.shields.io/badge/AWS-EC2%20%7C%20ECR-FF9900) ![Tests](https://img.shields.io/badge/Verified%20tests-127%20passed-238636)

AuditPilot is an educational financial audit automation prototype built for the DeboisTech DevOps course. It combines Google ADK and Gemini agent orchestration with deterministic Python analysis, policy retrieval, risk scoring, evidence verification and human sign-off restrictions. An automated Jenkins pipeline builds, tests, publishes and deploys the application on AWS whenever changes are detected on GitHub.

> **Educational use only:** All financial records are synthetic. Findings are provisional and do not constitute a statutory audit opinion, proven fraud or confirmed financial loss.

## Project highlights

| Verified milestone | Result |
|---|---|
| Automated tests | 127 passed locally and in AWS CI (2 ADK deprecation warnings) |
| Synthetic financial records | 6,000 ledger transactions, 120 vendors, 40 employees |
| Labelled financial anomaly detection | 57/57 on the same synthetic dataset; see precision limitations below |
| Cloud diagnostic run | 25 execution events; all specialist, risk, review and report agents completed |
| CI/CD | Successful Jenkins builds #3 and #4; #4 triggered by an SCM change |
| Deployment | AWS EC2, Mumbai (`ap-south-1`), with ECR image tags by build number and `latest` |
| Final deployment verified | Running image `auditpilot:6`; strict validation restored (`AUDITPILOT_DIAGNOSTIC=0`) |
| Report integrity | Cloud and local draft SHA-256 hashes matched |

## System Architecture

AuditPilot combines two connected architectures: a multi-agent financial audit engine and an automated cloud delivery pipeline. The application uses deterministic financial tools for calculations and Gemini-powered agents for orchestration and analysis, while Jenkins automates testing, image publishing and deployment.


### 1. Cloud Infrastructure & Automated CI/CD

**Delivery path:** GitHub → Jenkins → Docker build → automated tests → Amazon ECR → EC2 deployment → HTTP readiness check.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#F8FAFC","primaryColor":"#E0F2FE","primaryTextColor":"#0F172A","primaryBorderColor":"#38BDF8","lineColor":"#64748B","secondaryColor":"#ECFDF5","tertiaryColor":"#F1F5F9","clusterBkg":"#F8FAFC","clusterBorder":"#CBD5E1","edgeLabelBackground":"#F8FAFC","fontFamily":"Arial, sans-serif","fontSize":"15px"}}}%%
flowchart TD
    DEV[Developer / Windows] -->|Git push| GH[GitHub main branch]
    subgraph AWS[AWS Mumbai - ap-south-1]
        subgraph EC2[Single Ubuntu EC2 instance]
            J[Jenkins controller and executor] --> B[Build Docker image]
            B --> T[Isolated test container / Pytest]
            T -->|Tests pass| P[Publish image]
            P --> D[Deploy versioned local image]
            D --> W[AuditPilot ADK web / container port 8000]
            W --> H[HTTP readiness check]
            V[(Docker report volume)] --- W
        end
        P --> ECR[(Private Amazon ECR / build number and latest)]
        IAM[IAM instance role] -.-> J
        CRED[Jenkins secret text credential] -.-> D
        SSM[AWS Systems Manager] -.-> EC2
    end
    GH -->|SCM polling every 2 minutes| J
    USER[Authorized lab IP / Browser] -->|HTTP port 80| W
    W --> GEM[Gemini API]
    classDef source fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:1.5px;
    classDef ci fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95,stroke-width:1.5px;
    classDef build fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:1.5px;
    classDef test fill:#D1FAE5,stroke:#059669,color:#064E3B,stroke-width:1.5px;
    classDef cloud fill:#FFF1D6,stroke:#D97706,color:#78350F,stroke-width:1.5px;
    classDef security fill:#F1F5F9,stroke:#64748B,color:#1E293B,stroke-width:1.5px;
    classDef runtime fill:#CCFBF1,stroke:#0D9488,color:#134E4A,stroke-width:1.5px;
    class DEV,GH,USER source;
    class J ci;
    class B,P,D build;
    class T,H test;
    class ECR,SSM cloud;
    class IAM,CRED security;
    class W,V,GEM runtime;
    style AWS fill:#FFF9ED,stroke:#D97706,stroke-width:2px,color:#78350F
    style EC2 fill:#F0F9FF,stroke:#0284C7,stroke-width:1.5px,color:#0C4A6E
    linkStyle default stroke:#64748B,stroke-width:1.6px;
```

| Architecture component | Engineering responsibility |
|---|---|
| GitHub & Jenkins | SCM polling detects changes on `main` and initiates the declarative pipeline. |
| Docker & Pytest | BuildKit creates the runtime image; a separate test container executes the automated suite. Evaluation labels are regenerated for testing and excluded from the runtime image. |
| Amazon ECR | Stores versioned private images tagged by Jenkins build number and `latest`. |
| Amazon EC2 | Hosts Jenkins and the application on one Ubuntu instance; deploys the corresponding locally built image. |
| IAM & Jenkins Credentials | The instance role authorizes registry access; Jenkins injects the Gemini credential at runtime. |
| Systems Manager & Docker volume | Support browser-based server administration and report persistence across container redeployments. |

**Verified outcome:** 127 automated tests passed, Build #4 was triggered by an SCM change, and the final verified deployment ran image `auditpilot:6` with strict validation restored. The HTTP readiness check verifies web availability; live model execution was tested separately.

### 2. Multi-Agent Financial Audit Engine

**Processing path:** Intake → validation gate → parallel specialist analysis → risk scoring → skeptic review → draft memorandum → conditional human sign-off.

```mermaid
%%{init: {"theme":"base","themeVariables":{"background":"#F8FAFC","primaryColor":"#E0F2FE","primaryTextColor":"#0F172A","primaryBorderColor":"#38BDF8","lineColor":"#64748B","secondaryColor":"#ECFDF5","tertiaryColor":"#F1F5F9","clusterBkg":"#F8FAFC","clusterBorder":"#CBD5E1","edgeLabelBackground":"#F8FAFC","fontFamily":"Arial, sans-serif","fontSize":"15px"}}}%%
flowchart TD
    A[Audit Lead] --> B[Intake Agent]
    B --> C{Financial validation gate}
    C -->|Strict mode: validation fails| X[Stop audit]
    C -->|Pass or permitted diagnostic run| D[Parallel Specialists]
    D --> E[Anomaly Agent]
    D --> F[Vendor Agent]
    D --> G[Financial Ratio Agent]
    D --> H[Policy RAG Agent]
    E --> I[Risk Scoring Agent]
    F --> I
    G --> I
    H --> I
    I --> J[Skeptic Review Agent]
    J --> K[Report Agent]
    K --> L[Draft Memorandum / SHA-256]
    L --> M{Eligible for human sign-off?}
    M -->|Eligible and approved by human| N[Final Memorandum]
    M -->|Not eligible or not approved| O[Remain draft]
    classDef orchestration fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A,stroke-width:1.5px;
    classDef decision fill:#FEF3C7,stroke:#D97706,color:#78350F,stroke-width:1.5px;
    classDef specialist fill:#CCFBF1,stroke:#0D9488,color:#134E4A,stroke-width:1.5px;
    classDef review fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95,stroke-width:1.5px;
    classDef report fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E,stroke-width:1.5px;
    classDef blocked fill:#FEE2E2,stroke:#DC2626,color:#991B1B,stroke-width:1.5px;
    classDef approved fill:#D1FAE5,stroke:#059669,color:#064E3B,stroke-width:1.5px;
    class A,B,D orchestration;
    class C,M decision;
    class E,F,G,H specialist;
    class I,J review;
    class K,L report;
    class X,O blocked;
    class N approved;
    linkStyle default stroke:#64748B,stroke-width:1.6px;
```

| Processing layer | Responsibility |
|---|---|
| Intake & validation | Check ledger structure and reconcile the trial balance before allowing analysis. |
| Parallel specialist agents | Detect transaction anomalies, vendor risks, financial ratio patterns and policy violations. |
| Risk scoring | Consolidate evidence-linked findings and calculate risk scores using deterministic tools. |
| Skeptic review | Verify evidence and preserve unresolved findings for human investigation. |
| Reporting & human sign-off | Generate a provisional Markdown memorandum with SHA-256 integrity checking; approval requires eligibility and explicit human confirmation. |

**Verified outcome:** The cloud diagnostic run completed 25 events, producing 12 findings across 305 unique flagged transactions. The INR 25,000 planted reconciliation discrepancy correctly blocked strict-mode processing and prohibited final approval in diagnostic mode. Flagged transaction value is not confirmed loss.

### 3. Architecture decisions & trade-offs

- **Reproducibility:** deterministic analysis, pinned dependencies, synthetic fixtures and isolated CI tests.
- **Least exposure for the lab:** non-root runtime, IAM-based ECR access, Jenkins credentials and IP-restricted inbound rules. The lab still uses HTTP and unauthenticated ADK web; it is not production-ready.
- **Cost-conscious deployment:** a single EC2 instance hosts CI and runtime, with no load balancer, Kubernetes or managed container orchestration. This trades off isolation, availability and zero-downtime deployment.
- **Responsible audit automation:** diagnostic results remain provisional; evidence verification and human review are required. Local CLI sign-off is a demonstration, not an enterprise approval system.

## Core capabilities

- Reproducible synthetic financial data generation and ledger validation.
- Trial balance reconciliation, duplicate and split payment detection, Benford's Law analysis, suspicious Sunday round-amount payments and self-approval detection.
- Vendor verification, employee-vendor bank account overlap and financial ratio analysis.
- Policy retrieval using Scikit-learn TF-IDF; Pydantic finding schemas; deterministic risk scoring.
- Bounded skeptic review, evidence-linked findings, draft memorandum generation and SHA-256 integrity checking.
- Human sign-off restrictions, allowlisted JSONL logging, and precision/recall/F1 evaluation.
- Non-root runtime container, isolated automated tests, Jenkins credentials and IAM-based registry access.

## Technology stack

| Area | Technology |
|---|---|
| Application | Python 3.12, Google ADK 2.15.1, Gemini (`gemini-3.1-flash-lite` used in live tests) |
| Data and validation | Pandas, NumPy, SciPy, Pydantic |
| Policy retrieval | Scikit-learn TF-IDF |
| Testing | Pytest; deterministic offline CLI smoke test |
| Source control | Git, GitHub |
| Containerization | Docker, Docker Compose, BuildKit/Buildx |
| CI/CD | Jenkins declarative pipeline, SCM polling |
| Cloud | AWS EC2, ECR, IAM, Systems Manager Session Manager, VPC security groups |
| Server | Ubuntu 24.04 LTS, Java 21, AWS CLI v2 |
| Reports and logs | Markdown, SHA-256, JSONL, Docker named volume for cloud reports |

## Repository structure

```text
auditpilot/
├── auditpilot/          # Agents, audit tools, validation and CLI
├── data/                # Synthetic input datasets
├── scripts/             # Reproducible data generation
├── tests/               # Automated test suite
├── evals/               # Label-based evaluation
├── docs/                # Generated reports (ignored)
├── logs/                # Generated logs (ignored)
├── Dockerfile           # Non-root runtime image
├── Dockerfile.test      # Test image derived from runtime
├── compose.yaml         # Local Docker workflows
├── Jenkinsfile          # AWS CI/CD pipeline
└── requirements.txt     # Pinned Python dependencies
```

## Getting started locally

Prerequisites: Python 3.12 and Git; Docker with Buildx and Compose for container workflows. A Gemini API key is needed only for live ADK execution.

```powershell
git clone https://github.com/Dhananjaypawar665/auditpilot.git
cd auditpilot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/make_data.py
```

### Offline execution (no Gemini key required)

```powershell
# Strict validation (expected to block on the planted discrepancy)
python -m auditpilot.cli run

# Provisional analysis and draft report
python -m auditpilot.cli run --diagnostic
```

The diagnostic report is written to `docs/audit_memo.md`. The generated ground truth, logs and reports are ignored by Git.

### Live Google ADK web interface

Create the ignored local file `auditpilot/.env` with:

```dotenv
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GOOGLE_API_KEY=YOUR_API_KEY
```

Never commit actual keys. Set the tested model and start in strict mode:

```powershell
$env:AUDITPILOT_MODEL="gemini-3.1-flash-lite"
$env:AUDITPILOT_DIAGNOSTIC="0"
adk web --port 8000
```

Open `http://127.0.0.1:8000/dev-ui/`, select `auditpilot`, and request a financial audit. For a local diagnostic test, restart ADK with `AUDITPILOT_DIAGNOSTIC="1"`; restore `0` afterwards. Live execution depends on model availability, account access and API quotas.

### Docker Compose

```powershell
docker compose build
docker compose run --rm audit
docker compose up -d web
```

Open `http://127.0.0.1:8000/dev-ui/`. The web service uses the ignored `auditpilot/.env` file. Review `compose.yaml` to confirm its mode before testing. Stop services when finished:

```powershell
docker compose down
```

## Automated testing and evaluation

```powershell
python -m pytest tests/ -q
python -m evals.evaluate
```

Verified test result: **127 passed, 2 deprecation warnings**. The CI pipeline also runs the diagnostic CLI without network access as an application smoke test.

### Synthetic dataset

| Metric | Value |
|---|---:|
| Ledger transactions | 6,000 |
| Vendors | 120 |
| Employees | 40 |
| Ground truth labels | 61 |
| Financial anomaly labels | 57 |
| Prompt injection labels | 4 |

### Detection results

| Category | Precision | Recall | F1 |
|---|---:|---:|---:|
| Duplicate payment | 100% | 100% | 100% |
| Split payment | 100% | 100% | 100% |
| Self approval | 100% | 100% | 100% |
| Ghost vendor | 1.96% | 100% | 3.85% |
| Shared bank account | 50% | 100% | 66.67% |
| Trial balance gap | 100% | 100% | 100% |
| Sunday round payment | 100% | 100% | 100% |

All 57 labelled financial anomalies were detected. Results were consistent across three repeated runs on the same synthetic dataset. Vendor-related ground truth is incomplete: the evaluator counts unlabelled detections as false positives. These results do not establish real-world accuracy or generalization, and the four prompt-injection labels are not included in financial detection metrics.

## Sample cloud audit results

| Metric | Observed result |
|---|---:|
| Total ledger value | INR 133,460,400.24 |
| Unique flagged transactions | 305 |
| Unique flagged transaction value | INR 7,309,277.92 |
| Trial balance reconciliation difference | INR 25,000.00 |
| Consolidated findings | 12 |
| Critical / High / Medium / Low | 2 / 8 / 2 / 0 |
| Confirmed observations / Needs evidence | 2 / 10 |
| Skeptic review rounds / Dropped findings | 2 / 0 |
| Cloud report | DRAFT / DIAGNOSTIC |
| Final approval eligible | False |

Flagged values represent transactions requiring investigation, not confirmed losses. The trial-balance gap is separate; finding categories may overlap.

The cloud-generated report `/app/docs/audit_memo.md` had the following verified SHA-256 digest, matching local execution:

```text
ae66aea717701657c67321985673bf17640798bf16e7e68bd8a7c8be1dfd3346
```

## AWS deployment and Jenkins CI/CD

### Infrastructure configuration

- Region: Mumbai (`ap-south-1`).
- EC2: Ubuntu 24.04 LTS, `c7i-flex.large`, 20 GiB gp3 storage and 2 GiB swap.
- IAM instance role: scoped ECR permissions and Session Manager access; no static AWS access keys stored in Jenkins.
- ECR: private repository `auditpilot`.
- Security group: TCP 8080 (Jenkins) and TCP 80 (ADK web) restricted to the lab operator's IPv4 `/32`; no inbound SSH required.
- Jenkins: secret text credential ID `gemini_api_key`; pipeline script from SCM, branch `*/main`, script path `Jenkinsfile`.

### Pipeline stages

| Stage | Responsibility |
|---|---|
| Checkout | Fetch GitHub source and resolve the ECR registry from the AWS identity |
| Build image | Build a versioned runtime image using Docker BuildKit |
| Run tests | Run Pytest in an isolated test container and execute the offline diagnostic smoke test |
| Push to ECR | Authenticate using the instance role and publish build-number and latest tags |
| Deploy | Inject Gemini credentials, recreate the runtime container, preserve reports in a named volume and check the web endpoint |

`pollSCM('H/2 * * * *')` checks for source changes approximately every two minutes. A first manual build registers the pipeline configuration; subsequent detected commits trigger builds. Build #4 was verified as `Started by an SCM change`.

### Troubleshooting and engineering decisions

| Issue | Resolution |
|---|---|
| EC2 cloud-init user script failed | Installed Java, Docker, AWS CLI and Jenkins manually via Session Manager; verified running services |
| Jenkins browser connection timed out | Replaced incompatible IPv6 inbound rules with IPv4 My IP rules |
| Build #1: `RUN --mount` requires BuildKit | Installed Docker Buildx on Ubuntu; the next build completed the image |
| Build #2: connection reset during readiness check | Confirmed the container was running and HTTP returned 200; added retries for all curl errors |
| Builds #3 and #4 | Successful end-to-end pipelines, with #4 automatically triggered by SCM |
| Diagnostic verification | Deployed image #5 with diagnostic mode enabled; completed a 25-event live audit and generated the draft report |
| Strict-mode restoration | Deployed image #6 with `AUDITPILOT_DIAGNOSTIC=0` |

### Verify deployment through Session Manager

```bash
sudo docker ps
sudo docker inspect --format '{{.Config.Image}}' auditpilot
sudo docker exec auditpilot printenv AUDITPILOT_DIAGNOSTIC
curl -fsSL http://127.0.0.1/dev-ui/ -o /dev/null
sudo docker exec auditpilot sha256sum /app/docs/audit_memo.md
```

The deployed ADK UI is accessible at the EC2 public IP on port 80 only from the permitted lab IP. The public address is not a permanent demo URL. The readiness check verifies HTTP availability, not model execution; separate live strict and diagnostic tests verified Gemini behavior.

## Security and limitations

- API keys and ground truth are excluded from version control; generated reports and logs are ignored. Do not publish full terminal histories, credentials or secret-bearing container inspection output.
- Runtime container runs as non-root with dropped capabilities and `no-new-privileges` in deployment. Jenkins Docker access is highly privileged, and the controller shares the application host.
- The lab uses HTTP and ADK web has no application authentication. IP restrictions reduce exposure but do not encrypt traffic. Use synthetic data only. Rotate credentials entered over HTTP; implement HTTPS and authentication before production use.
- Financial values are calculated by deterministic tools; unsupported findings are subject to evidence checks. Offline prompt-injection resistance was tested, but live LLM prompt-injection resistance has not been verified.
- Diagnostic mode prohibits final approval. Human sign-off is a local CLI demonstration, not authenticated enterprise approval. SHA-256 integrity checking is not a digital signature.
- Risk scoring uses demonstration thresholds; some policy authorization and aggregate ratio findings require fuller integration into the memorandum. LLM-generated narrative may contain inaccuracies; the deterministic report is the reference for metrics.
- Repeated tests use the same synthetic dataset; no real-world validation has been established. ADK's SequentialAgent and ParallelAgent produce deprecation warnings in the installed version.
- Single-instance architecture has no high availability or automated rollback. Redeployment briefly interrupts service. The Docker report volume is not an off-host backup.

## Roadmap

**Completed:** Part 1 financial audit engine, multi-agent orchestration, testing and evaluation; Part 2 Docker, AWS EC2/ECR/IAM and automated Jenkins CI/CD with live deployment verification.

**Future improvements:** trusted HTTPS and application authentication, separate Jenkins build agents, authenticated human approval, S3 report backups, CloudWatch monitoring, automated rollback, broader synthetic and unseen-data evaluation, and live adversarial testing. These are not claimed as implemented.

## Cost management and cleanup

AWS resources can consume credits or incur charges. When the demo is finished, save the sanitized evidence and reports before stopping or terminating EC2. Stopping an instance does not eliminate EBS or ECR storage charges, and its public IP can change on restart. Delete only project-owned resources when they are no longer needed; review EBS volumes, ECR images and security groups in the AWS Console. Preserve unrelated resources.

## Project purpose

A DevOps course portfolio project demonstrating Linux administration, Git/GitHub, containerization, automated testing, IAM-based cloud access, private image publishing, deployment troubleshooting, CI/CD automation and responsible AI application deployment.

## Project Evidence

[View AWS deployment screenshots, CI/CD verification and audit reports](portfolio/README.md)
