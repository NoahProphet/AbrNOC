# Validation matrix

| Test | Expected | Actual | Status | Evidence |
|---|---|---|---|---|
| SSH authentication | Both hosts reachable with verified key | Dedicated key accepted on both hosts | PASS | [Preflight](../evidence/preflight.md) |
| OS and resources | Debian 13 compute and Ubuntu 24 monitoring | Compute reports Debian 13.8. Monitoring reports Ubuntu 24.04.5 | PASS | [Preflight](../evidence/preflight.md) |
| DNS and outbound HTTPS | Resolve and reach a public mirror | Both hosts resolved the mirror and returned HTTP 200 | PASS | [Preflight](../evidence/preflight.md) |
| Privileged access | Authorized sudo on both hosts | Fresh SSH sessions returned UID 0 via noninteractive sudo on both hosts | PASS | [Preflight](../evidence/preflight.md) |
| Trixie package availability | Required packages are available and libvirt dependencies resolve | APT listed candidates for the required packages and simulated the libvirt installation successfully | PASS | [Preflight](../evidence/preflight.md) |
| Private networking | Both hosts have private IPs and can connect privately | Candidate private NICs are down and unaddressed | BLOCKED | [Preflight](../evidence/preflight.md) |
| Strict KVM | Flags, KVM device and accelerated guest | No virtualization flags or KVM device on compute | BLOCKED | [Preflight](../evidence/preflight.md) |
| Ansible lab first run | Role configures an eligible clean host | Debian 13 and sudo prerequisites are met. Private networking remains unconfigured | BLOCKED | [Preflight](../evidence/preflight.md) |
| Ansible lab second run | Identical rerun has changed=0, failed=0 and unreachable=0 | First run blocked. No recap generated | BLOCKED | [Preflight](../evidence/preflight.md) |
| Host firewall, logging and service checks | Fresh SSH, restricted exporters and healthy services | Requires role deployment. No host configuration modified | BLOCKED | [Preflight](../evidence/preflight.md) |
| QEMU guest lifecycle and real exporter series | Image verified, guest starts/stops and libvirt metrics reflect state | Requires role deployment | BLOCKED | [Preflight](../evidence/preflight.md) |
| Physical and loopback storage | Isolated loop RAID1 can degrade and clean up safely | No spare physical disks and no root loop probe | BLOCKED | [Preflight](../evidence/preflight.md) |
| Monitoring deployment and service readiness | Monitoring connects to the real private exporters | Private path unavailable. Passwordless sudo is available for Docker | BLOCKED | [Preflight](../evidence/preflight.md) |
| YAML syntax | Every YAML file parses | 30 files parsed | PASS | [Static validation](../evidence/static-validation.txt) |
| Ansible syntax and lint | All five playbooks parse and role passes lint | Five playbooks accepted. Production lint profile passed with zero failures and warnings | PASS | [Static validation](../evidence/static-validation.txt) |
| Shell syntax | Disposable RAID script parses | Bash syntax check returned zero | PASS | [Static validation](../evidence/static-validation.txt) |
| Compose model | Configuration resolves | Local Docker Compose v2.30.3 accepted it | PASS | [Monitoring validation](../evidence/monitoring-validation.txt) |
| Compose runtime and container ICMP | Images pull and services start. Blackbox can open ICMP sockets in the container | Docker registry request timed out | BLOCKED | [Monitoring validation](../evidence/monitoring-validation.txt) |
| Prometheus, Alertmanager and Blackbox syntax | Native validators accept configs and rules | Configs and 18 Prometheus rules accepted | PASS | [Monitoring validation](../evidence/monitoring-validation.txt) |
| PromQL unit tests | Rules produce expected states | Four synthetic scenarios passed | PASS | [Monitoring validation](../evidence/monitoring-validation.txt) |
| Synthetic end-to-end RAID and VM alerts | Both alerts fire in Prometheus and appear active in Alertmanager, then clear | Both fired and cleared with restored fixture metrics | PASS | [API evidence](../evidence/synthetic-alerts.txt) |
| PDF layout | No clipped or overlapping content | All six pages rendered and visually checked | PASS | [Deliverables](../deliverables) |

## Employer requirement mapping

| Requirement | Deliverable or limitation |
|---|---|
| Fresh Debian virtualization host, security, NTP, tuning and logs | [Compute role](../ansible/roles/kvm_host). Eligible host deployment and idempotency are blocked. |
| Exporters, six alert categories, severity and paging policy | [Monitoring stack](../monitoring) and [compute rules](../monitoring/rules/compute.yml). Live compute scrape remains blocked. |
| Two artificially triggered alerts in Alertmanager | [Synthetic exercise](../monitoring/synthetic). See execution results in the matrix. |
| HA design and incident response | [Architecture](architecture.md) and [incident response](incident-response.md). |
| Appendix A primary cause, timeline and noise | [Log analysis](log-analysis.md). |
| Reproducible handoff and trade-offs | [README](../README.md) and [trade-offs](assumptions-and-tradeoffs.md). |

The original employer brief calls for a fresh Debian host, without specifying its major release. The compute target is Debian 13 at the user's direction. The supplied host matches the target. Live provisioning and idempotency are still unverified.
