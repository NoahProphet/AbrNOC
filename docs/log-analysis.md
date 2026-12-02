# Appendix A incident log analysis

The earliest demonstrated failure is the loss of usable I/O through the **nvme1 controller and namespace**. Multiple commands time out at 03:13:58. The kernel then attempts a reset, disables the controller after the reset fails and removes its namespace. The underlying physical cause remains open. The excerpt establishes the earliest logged storage failure, with no forensic basis to choose among controller, firmware, PCIe, backplane or power faults.

## Timeline

Times are September 9 as displayed in the journal. The embedded QEMU timestamp has a UTC suffix. The journal excerpt supplies no display timezone.

| Time | Observed event and significance |
|---|---|
| 03:11:52 | Cron starts snapshot rotation. The log provides no exit status, duration or workload data. |
| 03:12:40–03:12:47 | Ansible key authentication succeeds. The session opens and closes normally. |
| 03:13:58 | Three I/O queue commands and one queue-zero command on nvme1 time out. The driver attempts aborts. |
| 03:14:28 | Another timeout triggers a controller reset. The driver logs abort status 0x371. |
| 03:14:59 | Controller fails to become ready for reset. Kernel disables it, removes it after status -19 and reports namespace capacity dropping to zero. |
| 03:14:59 | Writes to nvme1n1 report I/O errors. md0 disables the failed partition and reports continuing on one RAID1 member. |
| 03:14:59 | Thin target 253:2 reports metadata insert failure with -5 (EIO), aborts its transaction and switches read-only. |
| 03:15:00 | EXT4 reports aborted journals on dm-7 and dm-12 and remounts both filesystems read-only. QEMU was the issuing process. |
| 03:15:02–03:15:03 | QEMU reports I/O error on nvme1n1. Libvirt records one guest crash and two I/O-paused guests. |
| 03:15:04–03:15:14 | The VM metrics exporter cannot open its database on the read-only filesystem. The service exits and systemd logs restart attempts. |
| 03:15:31 | Journal worker jbd2/dm-7-8 is reported blocked for more than 120 seconds in D state. The report time is later than the start of the stall. |
| 03:16:12 | The OOM killer kills QEMU PID 88213. Libvirt records a further guest crash. Memory counters include substantial dirty and writeback pages. |
| 03:16:44–03:16:58 | The ixgbe driver reports increasing RX ring drops due to unavailable receive buffers. |
| 03:17:03 | Node Exporter diskstats collection encounters the removed namespace's missing stat file. |
| 03:17:31 | A kworker is reported blocked for more than 120 seconds. The excerpt supplies no stack for attribution. |
| 03:17:44 | Reported RX ring drops rise to 2,201 frames. |
| 03:18:02 | The network watchdog reports a transmit queue timeout. ixgbe reports an adapter reset. |
| Approx. 03:18 | External incident context places host unreachability here. Management reachability and per-guest impact require independent evidence. |

## Causal assessment

**Strongly supported.** The failed reset and device removal explain failed requests to the removed namespace and the RAID member loss. The thin-pool failure, filesystem protection and guest I/O errors show storage impact. The VM exporter directly attributes its failure to the read-only filesystem. The OOM kill directly explains the later QEMU loss.

**RAID dependency gap.** Healthy RAID1 normally sustains loss of one member. The report of md0 continuing and the immediate thin metadata EIO leave the relevant storage path unresolved. Thin-pool data and metadata may use different PVs. The affected pool or a QEMU backing chain may depend directly on the failed namespace. The surviving member may also have experienced errors or delay. Shared PCIe, a backplane or power disruption could affect multiple paths. Outstanding requests and mapping behavior during removal could matter. Same-second timestamps do not establish the thin target's dependency on md0 or prove that any of these explanations occurred.

**Downstream symptoms and open links.** Hung journaling and dirty/writeback pages are consistent with blocked writes adding memory pressure. The OOM report alone cannot establish why memory was exhausted. RX buffer drops and a TX watchdog timeout establish network degradation. Storage stalls, CPU or interrupt starvation, and shared hardware problems are possible contributors. The excerpt does not establish a storage-to-network mechanism or a failed NIC.

**Low-value context.** Snapshot rotation may have raised I/O demand. Its start establishes no fault or causal mechanism. The Ansible session looks routine. Collector retries, the hung-task advisory and the kernel taint banner add little to primary fault attribution.

## Additional evidence

- Map md members, dm major/minor IDs, LVM data and metadata segments, filesystem mounts and QEMU backing stores to physical devices. Compare pre-incident maps with recovered state.
- Collect surviving member errors, md state, persistent NVMe health and error telemetry, device firmware, PCIe AER, BMC events, and backplane and power data.
- Correlate snapshot job records and device latency with off-host logs. Inspect hung-task stacks, PSI, OOM context, reclaim and writeback history.
- Align management probes, switch port errors and link events, NIC queue counters, interrupt activity and BMC console observations on a common timescale.
