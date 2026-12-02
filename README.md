# AbrNOC compute provisioning and monitoring

This repository provisions a standalone Debian KVM host and monitors it from a separate Ubuntu host. The production design uses Ceph RBD and fenced VM ownership to reduce recovery time after a compute failure. The lab uses one compute VPS and one monitoring VPS.

## Repository layout

- `ansible/` — inventory example, compute role, and separate lab automation.
- `monitoring/` — Compose stack, scrape configuration, alert rules, and tests.
- `docs/` — design, incident response, assumptions, plan, and validation matrix.
- `evidence/` — sanitized observations and test outputs.
- `deliverables/` — submission artifacts.

## Provision compute

Use Debian 13 (Trixie) with working hardware acceleration, a reachable private interface, the dedicated administrative SSH key, and sudo. Install Ansible and dependencies:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install 'ansible-core==2.19.5' 'ansible-lint==25.12.0'
cd ansible
ansible-galaxy collection install -r requirements.yml
cp inventory/example.yml inventory/compute.local.yml
```

Set the public SSH address, private compute and monitoring addresses, and actual administrative CIDR in the ignored inventory. Verify the server fingerprint out of band and select your existing key with `ANSIBLE_PRIVATE_KEY_FILE`. The role pins the Linux amd64 libvirt exporter URL and verifies its SHA-256 before extraction. Run with `--ask-become-pass` when sudo requires a password.

```sh
ansible-playbook -i inventory/compute.local.yml provision.yml --syntax-check
ansible-playbook -i inventory/compute.local.yml provision.yml
ansible-playbook -i inventory/compute.local.yml provision.yml
```

For the explicit software-emulation override, lab guest setup, rollback commands, and guest and RAID exercises, see the [compute runbook](ansible/README.md).

Keep the exact same inputs for the second run and check the recap for zero changes, failures, and unreachable hosts. Retain the original console and a working SSH session while testing SSH or firewall changes. Enable security controls only after verifying separate key-based access, reviewing the current rules and ensuring console access. Test a new session and the monitoring source immediately afterward. If the firewall blocks access, use the console to remove the dedicated role table and disable its loader. If SSH drops access, restore the backed-up configuration from the console, validate with `sshd -t`, and reload SSH.

## Deploy monitoring

Use Docker Engine with Compose, a route to the compute private address, and access to the Docker daemon. Review existing listener ports, configure private scrape targets, and place a Grafana administrator password in the ignored local secret file. Keep published ports on loopback and reach them through SSH forwarding. See the [monitoring runbook](monitoring/README.md) for the deployment and alert exercise.

Latency and load alerts are sustained signals. Linux load includes tasks in uninterruptible sleep. Memory alerts combine pressure and capacity signals. The RAID alert detects loss of redundancy. VM alerts compare the exporter with expected running guests. Blackbox ICMP failures estimate packet loss over a series of sampled probes. Critical alerts are intended for 24/7 paging, with warnings routed for business-hours investigation. Lab routing makes alerts visible in Alertmanager.

## Validation and recovery

See [validation results](docs/testing.md) and [preflight](evidence/preflight.md). The supplied compute host runs Debian 13.8. The hosts communicate over the configured private link. Strict KVM validation passed after enabling nested virtualization on the compute VPS. Do not move exporter traffic to the public interfaces to bypass missing private connectivity.

Stop the monitoring project with `docker compose down` from the same Compose directory and project. This preserves its volumes. Remove lab guests and generated guest storage using the lab playbook procedure. Avoid altering the system disk and existing RAID arrays. Use an isolated synthetic alert fixture when disposable loopback RAID is unavailable.

## Design and operations

- [Production architecture](docs/architecture.md)
- [Incident response](docs/incident-response.md)
- [Appendix A analysis](docs/log-analysis.md)
- [Assumptions and trade-offs](docs/assumptions-and-tradeoffs.md)
