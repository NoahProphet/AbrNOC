# Incident response report

One powered-on compute host is unreachable after rising storage latency. It hosts 300 VMs. Establish which services lost availability, secure single-writer ownership, and preserve recovery options. Classify the storage failure and network symptoms independently until evidence links them.

## First 15 minutes

| Minute | Owner | Action and decision |
|---|---|---|
| 00 | On-call | Declare a major incident. Open a bridge and timeline. Record alert timestamps and page the incident commander. |
| 01 | Incident commander | Assign compute, network, storage, communications and scribe roles. Freeze unrelated changes and nominate a recovery approver. |
| 02 | Compute | Disable scheduler placement on the affected node. Pause automated migration and restart for its VM set while ownership is uncertain. |
| 03 | Impact lead | Export the 300-VM inventory. Compare tenant and external probes to separate unreachable guests, degraded guests and management-only loss. |
| 04 | Monitoring | Preserve pre-failure disk latency, queue depth, RAID, memory, network and VM history. Record the last successful observations and probe gaps. |
| 05 | Compute | Use the BMC console. Record host power, console output and BMC event log. Check whether the live kernel responds. |
| 06 | Network | Inspect switch link, LACP, MAC moves, CRC, discards and neighboring ports. Compare with passive host interface counters if available. |
| 07 | Storage | Check kernel logs and md status. Identify the affected device and surviving members. Map thin-pool data and metadata dependencies from existing inventory. |
| 08 | Compute | Inspect D-state tasks, kernel watchdog events and memory pressure. Stop launching repeated diagnostics if management or storage calls stall. |
| 09 | Hardware | Compare BMC thermal, power, PCIe and controller events. Verify BMC fencing can identify the right host and report completed power-off. |
| 10 | Communications | Publish confirmed customer impact, restoration activity and time of next update. Mark root cause under investigation. |
| 11 | Storage | Identify last verified backups, local disk accessibility and metadata health. For shared storage, verify quorum, PG availability and client latency. |
| 12 | Scheduling | Estimate spare RAM, CPU, boot IOPS and required networks against placement constraints. Establish recovery waves and priority owners. |
| 13 | Incident commander | Decide whether guests are healthy enough to preserve in place, whether local data can be recovered, and whether fenced failover is viable. |
| 14 | Recovery lead | Present recovery and rollback plan. Preserve logs and crash evidence. Obtain explicit authorization for any reboot or power fencing. |
| 15 | Incident commander | Execute the approved recovery path and record its gate results. If a safe path is unavailable, escalate to storage or hardware specialists and start isolated restore preparation. |

## Bounded diagnostics

Run from a working management channel or the out-of-band console. Capture UTC timestamps, target identity, command, output and return code in restricted incident storage.

- `date -u`; `uptime`; `journalctl -k -b -n 300 --no-pager` — establish time, load and recent kernel failure order. Persistent journal reads may stall if the underlying disk is unhealthy. Prefer console and independent log copies first.
- `cat /proc/mdstat`; `cat /proc/pressure/io`; `cat /proc/pressure/memory` — assess array member state and time lost to pressure. Cross-check array topology and expected member count from inventory.
- `ps -eo pid,stat,wchan:32,comm`; `vmstat 1 5` — look for D-state tasks and resource pressure. Collect once and correlate observed wait channels with kernel task reports.
- `ip -s link`; `ethtool -S <nic>` — compare interface counters to switch telemetry and pre-failure trends. An isolated drop count cannot establish whether traffic, driver or hardware is at fault.
- `lsblk -o NAME,TYPE,SIZE,PKNAME`; `lvs -a -o lv_name,lv_attr,data_percent,metadata_percent,devices` — use when storage responds and the storage lead agrees. Map backing devices and see whether thin-pool data or metadata is near exhaustion or unavailable.
- `ceph status`; `ceph health detail` — run from an unaffected management node for the proposed architecture. Verify no affected PG is unavailable before treating shared disks as restartable.

A timeout limits how long an operator waits in most cases. A task in uninterruptible kernel sleep may remain blocked despite a signal. Avoid parallel device scans, repeated read attempts or unapproved repair commands. Preserve available console and BMC evidence before power actions.

## Power decision

Reboot only with incident commander approval, working out-of-band control, evidence captured to the extent practical, and documented consequences for guest writes, data access and fallback. Verify healthier paths first. A management link outage with healthy customer traffic calls for network repair while keeping guests running. Power cycling a failing storage host can lose in-memory state, make a device disappear permanently or trigger unsafe recovery. If access is partial or metadata is suspect, consult the storage lead and preserve original media.

For shared-storage failover, verify the old host can no longer write before starting any replacement. Separate fencing from reboot. Keep the source powered off or otherwise independently isolated while replacement VMs own their disks and network identities. If fence verification fails, block duplicate startups. Rejoin the old host in quarantine after repair and reconciliation.

## Restore 300 VMs

### Existing local disks

Confirm disk and RAID accessibility, thin-pool health and where thin metadata actually resides. Preserve original devices and use clones or protected images for investigation where reliable reads permit. Confirm thin-pool metadata consistency before reactivating guest volumes. Select filesystem recovery methods on unmounted copies with a storage specialist. Verify availability and age of backup data, domain XML, VM UUIDs, boot firmware, disk mappings, MACs, addresses and tenant network policy. Locally stored disks require either the original accessible storage, a verified recoverable copy, or backup restore into replacement storage. Record per-VM recovery points and dependencies. Verify backup restoration in isolated networking before connecting guests to production.

### Proposed Ceph RBD

Check MON quorum, affected PG availability and latency. Fence the original host and obtain a verified result. Use the control plane to transfer VM ownership exactly once. Validate disk identity, network identity, destination storage credentials and scheduling capacity before each batch. Reuse the existing RBD images if healthy. Treat guest filesystems and applications as crash-recovery cases.

### Both paths

Start dependencies and priority workloads first. Begin with a small canary, then expand batches only if storage latency, boot IOPS, CPU, memory, network and application health remain acceptable. Queue lower-priority starts and pause when error or latency thresholds are exceeded. Preserve VM identity while preventing duplicate addresses and conflicting attachment. Verify tenant-facing service probes and data health. Track each VM as queued, starting, healthy, blocked or failed, with reason, owner and last check. Close the incident only after impact and deferred recoveries are accounted for.

## Prevention

Monitor NVMe media errors, PCIe link events, storage latency, disk queues, RAID and thin-pool metadata headroom. Maintain approved firmware and test upgrades, redundancy loss, management-network isolation, fencing and full-scale recovery in scheduled drills. Export kernel and BMC messages off-host. Forecast capacity for normal load, recovery and maintenance, and verify independent backup restores, including configuration and network state.

## Communications

The scribe updates the internal timeline continuously. The incident commander owns decisions and escalation to the storage, network and hardware leads. Communications publishes the first customer update within 10 minutes and updates every 15 minutes during active impact, then announces confirmed recovery or a revised cadence.

**Internal example.** Major incident declared after loss of reachability to one compute host with 300 registered VMs. Guest impact is being measured. Placement is disabled. Compute is on BMC, network is checking switch telemetry, and storage is reviewing pre-failure latency. Ownership is frozen pending a recovery decision.

**Customer example.** We are investigating a compute incident affecting availability for some virtual machines. Engineers are assessing customer impact and preparing service recovery. We will provide the next update within 15 minutes.
