# Production virtualization architecture

## Compute, ownership and fencing

Deploy KVM/libvirt hosts across rack and power domains. Run a three-voter control plane outside the compute failure domain. It stores authoritative VM definitions, desired state, disk IDs, tenant networks and current ownership. The scheduler commits ownership changes through quorum, serializes operations per VM and reconciles actual state at each boot. Disable independent libvirt autostart for orchestrated workloads.

Reserve enough CPU, RAM, network and boot IOPS to absorb the largest compute host, with compatible CPU models and VM placement constraints. For rack resilience, reserve the capacity of the largest eligible rack. Include maintenance in failure budgets, and test realistic 300-VM batches. Affinity, tenant quotas, pinned resources and network reachability can reduce effective capacity.

If a compute node stops reporting, quarantine placement and compare independent guest probes with management health. Where guests and I/O remain healthy, repair management access first. When failover is required, obtain quorum and fence through redundant, isolated BMC management paths. Verify the power state or equivalent externally enforced isolation before transferring ownership or starting replacement VMs. A missed heartbeat or expired lease alone leaves the old writer possible. Use RBD exclusive locking and Ceph client blocklisting as defense in depth. If fencing cannot be verified, keep the replacement guest stopped and escalate. Reintroduce the old host in quarantine and reconcile its VM state before accepting placement.

Ceph provides durable shared disks and storage recovery. The control plane provides detection, fencing, ownership, compute placement and guest recovery. An unreachable VM host ordinarily needs a cold restart elsewhere, with guest crash recovery.

## Storage and networks

Use dedicated Ceph storage hosts with enterprise NVMe OSDs, power-loss protection and redundant power. Use a replicated RBD pool with size 3 and min_size 2, placing replicas in distinct racks via CRUSH. Start with at least four properly sized racks for rack-level replica restoration after the loss of one rack. A site with fewer racks may instead adopt host-level protection and document the resulting rack exposure. Spread three MONs and two manager daemons across racks. Two of three MONs form quorum. A healthy MON quorum and sufficient replicas for affected placement groups are separate prerequisites.

Dual-connect each production host to independent switches. Isolate tenant, hypervisor control, Ceph client, Ceph replication and out-of-band traffic. RBD clients reach OSDs over the Ceph client network. Where a separate replication fabric is deployed, OSD replication and recovery use it. Validate failover, MTU and throughput under concurrent customer I/O and recovery. Use scoped cephx identities for compute clients, a separate identity for storage operations and an independent BMC access path.

Three copies consume about 3 TiB raw per 1 TiB logical before overhead. For 120 TiB raw across four equal racks, a planning ceiling of 70% raw after one rack loss leaves about 21 TiB logical: 90 × 0.70 / 3. Treat this as an upper planning bound. Allow separately for snapshots, metadata, uneven placement, growth and recovery performance. Set alerts below configured backfill and full thresholds per OSD and failure domain.

## State and data services

Place three PostgreSQL instances across racks with Patroni, a quorum-backed distributed configuration store, a primary-aware client endpoint and required watchdog fencing. For tiers requiring synchronous durability, use strict synchronous mode and require eligible synchronous replicas before accepting writes. Design for write unavailability when durability quorum cannot be met. Archive WAL and verify point-in-time restores.

Place three voting data-bearing MongoDB members across racks. Use majority write concern, journaling, explicit timeouts and replica-set-aware clients with safe retries. Monitor elections, replication lag and majority availability. Keep both databases' failure domains and recovery paths independent from the production guest control plane where possible.

Place monitoring and log receivers outside compute failure domains. Cover Ceph quorum and health, PG replica state, recovery throughput, client latency, NVMe errors, VM availability, fencing, database lag, backup age and restore drills. Send critical alerts to 24/7 on-call. Maintain encrypted, access-separated, immutable off-site backups of VM data, authoritative VM definitions, network metadata and database recovery material. Test application-consistent restore and recovery credentials.

## Recovery targets and maintenance

- Single compute host: target RPO 0 for writes durably acknowledged through the guest, QEMU and Ceph stack, with flushes honored and replicas available. Buffered guest or application data can be lost. Target 5–15 minutes to restore priority services and 30–60 minutes for all guests, conditional on successful fencing, sufficient spare capacity, staged startup and healthy shared storage. Measure from confirmed customer impact to application health.
- Single storage host: target RPO 0 for acknowledged durable writes. Expect continued access for PGs retaining min_size and healthy quorum. Target no VM restart and measure latency against the customer SLO throughout recovery. Size and test backfill so restoration of three replicas fits a defined operating window. Block placement and reassess if Ceph lacks sufficient surviving copies or headroom.
- Regional outage: initial target RPO ≤ 1 hour and RTO 4–24 hours for priority services, conditional on verified replication or backup freshness, tested standby capacity, credentials, network cutover and restore throughput. Keep asynchronous replication lag visible. Establish site-level ownership and fence the old site before promotion. Local replication alone offers no regional recovery guarantee.

Drain QEMU hosts with controlled live migration while healthy. Check cluster quorum, capacity and replica health before each maintenance step. Upgrade one failure domain at a time, validate guest probes and reestablish redundancy before proceeding. During OSD loss tune recovery load against guest latency, repair the hardware and confirm PGs recover before the next intervention. Follow supported upgrade paths and test rollback or recovery before change approval.

## Ceph and LINSTOR/DRBD

Ceph distributes placement and recovery across a storage fleet, making it suitable for larger shared VM estates with multiple failure domains. It requires dedicated network and operational capacity, plus expertise with quorum, CRUSH and recovery. LINSTOR with DRBD manages per-volume replicated block devices and can be simpler for a small fleet with few placement patterns. It still requires quorum, fencing, redundancy and reliable replication bandwidth. Topology, rebuild concurrency and operational ownership matter for both. Evaluate equivalent durability and headroom when comparing costs.

## Technical references

- [Ceph RBD with libvirt](https://docs.ceph.com/en/latest/rbd/libvirt/)
- [Ceph failure domain calculator](https://docs.ceph.com/en/latest/rados/operations/fdcalc/)
- [Patroni replication modes](https://patroni.readthedocs.io/en/latest/replication_modes.html)
- [Patroni watchdog support](https://patroni.readthedocs.io/en/latest/watchdog.html)
