# Assumptions and trade-offs

- Debian 12 is the requested compute target. Preflight found Debian 13.8 on the supplied VPS. Its distribution packages integrate libvirt, QEMU, nftables and systemd, with updates managed through the configured Debian repositories. Ubuntu 24 was supplied for monitoring and can host Docker Compose independently of the hypervisor OS.
- Ansible records repeatable host state and can check for drift. The lab starts with existing VPS instances and provides no provisioning API, so Terraform adds little.
- Compose fits a single monitoring VM and keeps versioned configuration easy to reproduce. This VM is a single point of failure. Production requires independent monitoring and paging.
- Ceph RBD provides shared replicated VM disks across host failure domains. Hardware diversity, quorum, fencing and recovery capacity require infrastructure beyond the two lab VMs.
- The compute OS disk is the sole supplied disk. Physical NVMe fault injection would put the host at risk. Loopback RAID can exercise md state and alert collection, with both files sharing one storage path. Synthetic metrics can test alert evaluation and routing.
- Hardware acceleration requires nested KVM from the VPS provider. The explicit emulation path can exercise basic lifecycle and export behavior. Performance and hardware acceleration require separate verification.
- The latency, load, memory and probe thresholds are starting values. Calibrate each by workload and baseline, and correlate pressure with customer symptoms. Expected VM state must come from the production control plane and reflect maintenance and intentional shutdown.
- See the validation matrix for executed and outstanding checks. With more time, verify hard-fenced recovery at scale, measure restore throughput, integrate real on-call routing and exercise monitoring failure independently.

The original employer brief asks for two live Alertmanager alerts and a zero-change second Ansible run. The isolated alert exercise can satisfy the former with disclosed synthetic inputs. The latter requires a clean, supported host with authorized sudo and private network connectivity. The supplied monitoring VPS already has services on common monitoring ports, so the lab stack needs a distinct Compose project and nonconflicting loopback ports.
