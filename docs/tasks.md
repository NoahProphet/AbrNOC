# Tasks

| Workstream | Status | Acceptance |
|---|---|---|
| Read-only preflight | DONE | Both hosts inspected to the privilege boundary. Discrepancies recorded. |
| Compute role and laboratory playbooks | DONE | Source and runbook prepared. Deployment tracked separately. |
| Lab provisioning, service checks and idempotency | BLOCKED | Debian 13 target and passwordless sudo confirmed. The private link is still required. |
| Hardware-accelerated guest | BLOCKED | Nested KVM is unavailable. |
| Monitoring stack and alert rules | DONE | Configuration and rules prepared and checked with native validators. |
| Private monitoring deployment | BLOCKED | Private link and Docker access unavailable on assigned hosts. The local registry pull also timed out. |
| Synthetic RAID and VM alerts | DONE | Both production expressions fired and cleared in the isolated Prometheus and Alertmanager test. |
| Architecture, incident response and Appendix A | DONE | Editable sources and rendered PDFs complete. |
| Integrated static validation | DONE | Playbook syntax, Ansible lint, YAML, shell syntax and monitoring validators passed. |
| Publish | BLOCKED | Requires user approval. |
