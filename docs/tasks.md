# Tasks

## Completed

- [x] Inspect both hosts and record sanitized preflight findings.
- [x] Confirm Debian 13 as the compute target and verify passwordless sudo on both hosts.
- [x] Implement the compute role and the separate guest and loop RAID playbooks.
- [x] Implement the Compose stack, all six required alert categories, and Alertmanager routing.
- [x] Pass static validation for Ansible, YAML, shell scripts, Compose, and the monitoring configuration.
- [x] Fire synthetic RAID degradation and unexpected VM state alerts through Prometheus, confirm both in Alertmanager, and verify recovery.
- [x] Complete architecture, incident response, Appendix A analysis, and all requested submission files.
- [x] Persist the confirmed private IPv4 addresses and verify bidirectional private connectivity.
- [x] Deploy the four monitoring containers on isolated loopback ports. Verify HTTP readiness and container ICMP to compute.

- [x] Provision compute in explicit QEMU lab mode. Verify fresh SSH, libvirt, Chrony, persistent journaling and private exporter ACLs.
- [x] Verify both live exporter scrapes and unauthorized-source rejection.

- [x] Repeat provisioning with identical variables. Verified zero changes, failures and unreachable hosts.
- [x] Trigger and clear the live RAID degradation alert, verify one active member out of two, and verify disposable array cleanup.

- [x] Verify the software-emulated guest lifecycle and alert firing and recovery, then remove the disposable guest.

- [x] Verify nested KVM after the CPU change. Strict Ansible passed with zero changes, and a running guest reported hardware acceleration enabled.

- [x] Repair guest bootstrapping with a virtio NoCloud seed and verify DHCP and strict host-key-checked SSH login.
- [x] Review the final submission files, repository history and evidence for readability and sensitive material.

- [x] Publish the reviewed submission to GitHub and verify the remote main branch.

## Remaining

- [ ] Full default-deny lab firewall validation is deferred at the operator's direction to preserve SSH availability from changing addresses. The exporter-only ACL remains active.

See the [validation matrix](testing.md) for acceptance criteria and evidence.
