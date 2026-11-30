# AuditPilot | Deployment Evidence

Evidence captured during the AWS DevOps lab on December 1, 2026 (IST). The application uses synthetic financial records only. All diagnostic findings are provisional, not confirmed losses or a statutory audit opinion.

## Verified milestones

| Check | Observed result |
|---|---|
| Jenkins build history | Builds #5 through #9 marked stable |
| CI/CD pipeline | Green stage indicators; build #9 completed in 24 seconds |
| Automatic trigger | Build #9 started by an SCM change |
| Image publishing | ECR tags `9` and `latest`; image index size 180.18 MB |
| EC2 | `c7i-flex.large`, Mumbai, 3/3 status checks passed |
| Strict validation | Ledger validation passed, audit blocked on INR 25,000 reconciliation gap |
| Diagnostic run | 25 events, 12 findings, 305 unique flagged transactions; final approval prohibited |
| Final runtime | Image `auditpilot:9`, diagnostic flag `0`, web health check passed |

## Evidence gallery

### 01 - Jenkins build history

![Successful Jenkins builds](screenshots/01-jenkins-success.png)

### 02 - CI/CD stage history

![Successful pipeline executions](screenshots/02-pipeline-stages.png)

### 03 - SCM-triggered pipeline

![Automatic pipeline triggered by a GitHub change](screenshots/03-automatic-scm-trigger.png)

### 04 - Private Amazon ECR registry

![Versioned container images in ECR](screenshots/04-aws-ecr-images.png)

### 05 - Amazon EC2 instance health

![EC2 running and status checks passed](screenshots/05-ec2-instance.png)

### 06 - Strict financial validation

![Audit blocked when trial balance fails reconciliation](screenshots/06-strict-validation.png)

### 07 - Full diagnostic audit

[View the five-page cloud diagnostic execution (PDF)](screenshots/07-diagnostic-audit.pdf).

Includes specialist agent analysis, risk scoring, two skeptic review rounds and report generation. Diagnostic mode prohibits final approval.

### 08 - Final deployment verification

![Running container, strict mode, report hash and HTTP health check](screenshots/08-deployment-verification.png)

## Generated audit report

[Read the exact cloud-generated draft memorandum](aws-audit-report.md).

- 6,000 synthetic ledger transactions.
- 305 unique flagged transactions with a value of INR 7,309,277.92 (not confirmed loss).
- 12 findings: 2 critical, 8 high and 2 medium.
- 2 confirmed observations; 10 require evidence; none dropped.
- Approval eligible: False.

The extracted Markdown file was verified byte-for-byte against the cloud-reported SHA-256 digest after restoring LF line endings:

```text
ae66aea717701657c67321985673bf17640798bf16e7e68bd8a7c8be1dfd3346
```

Verify on Windows with `Get-FileHash portfolio/aws-audit-report.md -Algorithm SHA256` from the repository root.

## Publication notes

Screenshots are original captured evidence, cropped to remove browser chrome and account details; visible AWS instance and account identifiers in the EC2 and deployment screenshots are masked. The diagnostic PDF preserves the original five screenshot pages with generic metadata. No API keys or full terminal histories are included. Public repository names are retained for context. The lab uses HTTP and an unauthenticated ADK UI restricted by security-group rules; this is not a production deployment. The health check verifies web availability, not live model execution.
