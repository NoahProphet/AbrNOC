# Laboratory preflight

Read-only SSH inspection performed on 2026-12-02. Both hosts authenticated as the supplied administrative user with the dedicated lab key and strict host key checking. The SSH client did not offer that non-default key on the first attempt. Neither host granted noninteractive sudo.

| Check | Compute | Monitoring |
|---|---|---|
| OS and kernel | Debian 13.8, 6.12.118+deb13-amd64 | Ubuntu 24.04.5 LTS, 6.8.0-149-generic |
| Architecture, CPU and RAM | x86-64, 8 vCPU, 15.6 GiB | x86-64, 2 vCPU, 3.8 GiB |
| Storage | One 150 GB system disk, 141 GiB free on root | One 60 GB system disk, 46 GiB free on root |
| Private link | Candidate NIC down, no address in requested subnet | Candidate NIC down, no address in requested subnet |
| Private reachability | BLOCKED pending addressing | BLOCKED pending addressing |
| Internet and DNS | Debian mirror resolved, HTTPS returned 200 | Debian mirror resolved, HTTPS returned 200 |
| SSH and firewall inspection | SSH active, root-only settings blocked by sudo | SSH active, root-only settings blocked by sudo |
| Existing services | SSH, journald, timesyncd, QEMU guest agent active. Docker absent | Docker, containerd, Grafana and node exporter already active. Compose v5.7.0 |
| KVM | Guest of KVM, zero CPU virtualization flags, no /dev/kvm | Guest of KVM, zero flags, no /dev/kvm |
| Loop and mdadm | mdadm not installed. Root loop check blocked by sudo | mdadm 4.3 available. Root loop check blocked by sudo |

At initial inspection the supplied compute host differed from the original Debian 12 target. Existing workloads on monitoring must be preserved. No host configuration changed during preflight. Public Git inspection returned no refs. The local repository initially had no commits or configured remote.

The monitoring account could run the Docker client but lacked Docker socket access. The host was already listening on ports 3000, 9090 and 9100. The assignment stack needs independent port bindings.

## Debian 13 retargeting follow-up

The compute target was changed to Debian 13 (Trixie). Read-only APT checks on Debian 13.8 found candidates for the role's packages and the guest seed utility. A simulated installation of libvirt, QEMU and dnsmasq with recommendations disabled selected libvirt's network, QEMU and storage drivers. No packages were installed by the check. Fresh SSH sessions on both hosts confirmed noninteractive sudo. Both candidate private interfaces were still down and unaddressed, and the compute KVM device was absent.
