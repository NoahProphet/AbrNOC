# Validation matrix

| Test | Expected | Actual | Status | Evidence |
|---|---|---|---|---|
| SSH authentication | Both hosts reachable with verified key | Dedicated key accepted on both hosts | PASS | [Preflight](../evidence/preflight.md) |
| OS and resources | Debian 13 compute and Ubuntu 24 monitoring | Compute reports Debian 13.8. Monitoring reports Ubuntu 24.04.5 | PASS | [Preflight](../evidence/preflight.md) |
| DNS and outbound HTTPS | Resolve and reach a public mirror | Both hosts resolved the mirror and returned HTTP 200 | PASS | [Preflight](../evidence/preflight.md) |
| Privileged access | Authorized sudo on both hosts | Fresh SSH sessions returned UID 0 via noninteractive sudo on both hosts | PASS | [Preflight](../evidence/preflight.md) |
| Trixie package availability | Required packages are available and libvirt dependencies resolve | APT listed candidates for the required packages and simulated the libvirt installation successfully | PASS | [Preflight](../evidence/preflight.md) |
| Private networking | Both hosts have private IPs and can connect privately | Both configured links passed bidirectional ping | PASS | [Private link](../evidence/private-link.txt) |
| Strict KVM | Flags, KVM device and accelerated guest | All eight vCPUs exposed flags, KVM_CREATE_VM passed, strict role reported zero changes and the running guest reported hardware acceleration enabled | PASS | [Strict KVM](../evidence/kvm-strict.txt) |
| Ansible lab first run | Role configures an eligible clean host | Initial run installed the stack but validation found libvirt rejected the dynamic exporter UID | FAIL | [Initial run](../evidence/ansible-first-run.txt) |
| Ansible remediation | The exporter returns real libvirt metrics after the account change | Dedicated service account resolved the failure and the role completed | PASS | [Retry](../evidence/ansible-remediation.txt) |
| Ansible lab second run | Identical rerun has changed=0, failed=0 and unreachable=0 | Identical post-remediation run returned changed=0, failed=0 and unreachable=0 | PASS | [Rerun](../evidence/ansible-second-run.txt) |
| Host firewall, logging and service checks | Fresh SSH, restricted exporters and healthy services | Fresh administrative key login succeeded. Chrony synchronized, journald uses persistent storage, libvirt responded, both exporter listeners restricted and tested | PASS | [Compute live](../evidence/compute-live.txt), [exporter network](../evidence/exporter-network.txt) |
| Full default-deny host firewall | Restrict SSH to a designated source | Operator requested continued unrestricted SSH source access. Exporter-only ACL verified separately | NOT RUN | [Exporter network](../evidence/exporter-network.txt) |
| QEMU guest lifecycle and real exporter series | Image verified, guest starts/stops and libvirt metrics reflect state | SHA-512-verified guest ran in QEMU emulation, shut down, fired VMUnexpectedState in both systems, and cleared after restart | PASS | [Live VM alert](../evidence/live-vm-alert.txt) |
| Guest DHCP and login | Obtain a lease and verify application-level guest access | Initial tests did not obtain a lease. Retest with the read-only virtio NoCloud seed obtained DHCP, completed cloud-init, and authenticated over SSH with strict guest host-key verification | PASS | [Guest network](../evidence/guest-network.txt) |
| Loopback RAID | Isolated loop RAID1 can degrade and clean up safely | Disposable RAID1 degraded to one of two active members, fired in Prometheus and Alertmanager, then cleared after cleanup | PASS | [Live RAID](../evidence/live-raid-alert.txt) |
| Monitoring deployment and service readiness | Monitoring connects to the real private exporters | All four containers started, three UI endpoints returned HTTP 200, and all three scrape jobs are up | PASS | [Monitoring runtime](../evidence/monitoring-live.txt), [exporter network](../evidence/exporter-network.txt) |
| YAML syntax | Every YAML file parses | 30 files parsed | PASS | [Static validation](../evidence/static-validation.txt) |
| Ansible syntax and lint | All five playbooks parse and role passes lint | Five playbooks accepted. Production lint profile passed with zero failures and warnings | PASS | [Static validation](../evidence/static-validation.txt) |
| Shell syntax | Disposable RAID script parses | Bash syntax check returned zero | PASS | [Static validation](../evidence/static-validation.txt) |
| Compose model | Configuration resolves | Local Docker Compose v2.30.3 accepted it | PASS | [Monitoring validation](../evidence/monitoring-validation.txt) |
| Compose runtime and container ICMP | Images pull and services start. Blackbox can open ICMP sockets in the container | The remote host pulled all four images and Blackbox returned probe_success=1 for compute | PASS | [Monitoring runtime](../evidence/monitoring-live.txt) |
| Prometheus, Alertmanager and Blackbox syntax | Native validators accept configs and rules | Configs and 18 Prometheus rules accepted | PASS | [Monitoring validation](../evidence/monitoring-validation.txt) |
| PromQL unit tests | Rules produce expected states | Four synthetic scenarios passed | PASS | [Monitoring validation](../evidence/monitoring-validation.txt) |
| Synthetic end-to-end RAID and VM alerts | Both alerts fire in Prometheus and appear active in Alertmanager, then clear | Both fired and cleared with restored fixture metrics | PASS | [API evidence](../evidence/synthetic-alerts.txt) |
| PDF layout | No clipped or overlapping content | All six pages rendered and visually checked | PASS | [Deliverables](../deliverables) |

## Employer requirement mapping

| Requirement | Deliverable or limitation |
|---|---|
| Fresh Debian virtualization host, security, NTP, tuning and logs | [Compute role](../ansible/roles/kvm_host). Debian 13 lab provisioning completed after remediation and the identical rerun had zero changes. |
| Exporters, six alert categories, severity and paging policy | [Monitoring stack](../monitoring) and [compute rules](../monitoring/rules/compute.yml). Live compute scrapes passed. |
| Two artificially triggered alerts in Alertmanager | [Synthetic exercise](../monitoring/synthetic) and live tests in the matrix. |
| HA design and incident response | [Architecture](architecture.md) and [incident response](incident-response.md). |
| Appendix A primary cause, timeline and noise | [Log analysis](log-analysis.md). |
| Reproducible handoff and trade-offs | [README](../README.md) and [trade-offs](assumptions-and-tradeoffs.md). |

The original employer brief calls for a fresh Debian host, without specifying its major release. The compute target is Debian 13 at the user's direction. The supplied host matches the target. The first live tests used the explicit QEMU override. After the CPU change, strict provisioning and the hardware-accelerated guest test passed with the override disabled.
