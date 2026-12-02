# Monitoring deployment and validation

Run from this directory on the monitoring host. Use Docker Engine 28 or later with the Compose plugin. Confirm the compute private address and verify that the Docker bridge can route to it without overlapping that subnet. A localhost port bind in older Docker releases can be reachable from the same layer-2 network.

1. Copy `targets/compute.example.yml` to `targets/compute.local.yml`. Substitute the compute host's private IPv4 address or private DNS name without a port. Give each compute host a unique `host` label. Retain this label across scrapes, desired-state data, and production integrations.
2. Inspect the exporter contract from the monitoring host before deployment. Query `http://COMPUTE_PRIVATE_IP:9100/metrics` for the diskstats, pressure and mdadm metric families. Query `http://COMPUTE_PRIVATE_IP:9177/metrics` for `libvirt_up` and `libvirt_domain_info_state`. An empty domain list has no state series. Confirm the desired-state series after the lab guest is registered.
3. Create an ignored local secret file and validate the stack. Use a unique Compose project name and free loopback ports.

```sh
umask 077
mkdir -p local
test -f local/grafana_admin_password || openssl rand -base64 32 > local/grafana_admin_password
docker compose -p abrnoc-monitoring config --quiet
docker compose -p abrnoc-monitoring run --rm --no-deps --entrypoint /bin/promtool prometheus check config /etc/prometheus/prometheus.yml
docker compose -p abrnoc-monitoring run --rm --no-deps --entrypoint /bin/promtool prometheus test rules /etc/prometheus/tests/compute.yml
docker compose -p abrnoc-monitoring run --rm --no-deps --entrypoint /bin/amtool alertmanager check-config /etc/alertmanager/alertmanager.yml
docker compose -p abrnoc-monitoring run --rm --no-deps blackbox --config.file=/etc/blackbox/blackbox.yml --config.check
docker compose -p abrnoc-monitoring up -d
docker compose -p abrnoc-monitoring ps
```

The Grafana container runs as UID 472 by default. On Linux, arrange for UID 472 to be able to read the secret using a narrowly scoped file ACL (for example, `setfacl -m u:472:r local/grafana_admin_password` on rootful Docker without user namespace remapping). Keep the local directory accessible only to its owner. A file-mounted Compose secret retains host file access semantics. If UID mapping differs, grant read access to the mapped host UID. Grafana applies the bootstrap password on the initial database creation.

Use private routes for scrape traffic. The three UI host ports default to Prometheus 9090, Alertmanager 9093 and Grafana 3000. Set `PROMETHEUS_PORT`, `ALERTMANAGER_PORT` or `GRAFANA_PORT` for host port conflicts. Use an administrative SSH tunnel. Set `PROMETHEUS_EXTERNAL_URL` if the browser-facing Prometheus URL differs from the default tunnel endpoint, so alert links resolve.

```sh
ssh -N -o ExitOnForwardFailure=yes \
  -L 9090:127.0.0.1:9090 -L 9093:127.0.0.1:9093 -L 3000:127.0.0.1:3000 USER@MONITOR_SSH_HOST
```

Check Prometheus `/targets` or `/api/v1/targets`, Alertmanager `/-/ready` and Grafana `/api/health`. Evaluate `up`, `libvirt_up{job="libvirt"}` and `probe_success{job="blackbox"}` in Prometheus. Expect 1 for healthy targets. `up=1` with `probe_success=0` means that Blackbox responded and the probe failed. Inspect Blackbox container logs with `docker compose -p abrnoc-monitoring logs blackbox` when debugging ICMP. The container uses the network namespace's ping-group range for its unprivileged group. Blackbox has no published host port.

Prometheus, Alertmanager and Grafana store state in project-scoped named volumes. Prometheus targets seven days or 4 GB of persisted blocks, plus WAL and compaction headroom. Alertmanager keeps 48 hours of state. `docker compose -p abrnoc-monitoring down` stops the stack and preserves volumes. For rollback, restore the previous configuration and image tags from version control and run `up -d --force-recreate` again. If a component changed its database format, restore a compatible volume backup before using the prior image.

## Grafana dashboard

Through the SSH tunnel above, open `http://localhost:3000/d/abrnoc-compute/abrnoc-compute-overview` and select a **Host**. Grafana provisions **AbrNOC Compute Overview** from the read-only dashboard JSON. The **Host** selector uses the Prometheus `host` label from the Node Exporter targets. Apply dashboard changes by updating the version-controlled JSON. Grafana checks the provisioning folder every 30 seconds.

Use the status panels to distinguish a scrape failure, a libvirt collection failure, and an ICMP probe failure. An idle disk can have no latency sample. A host with no Linux md array or monitored guest can have an empty RAID or VM panel. The separate desired-state panel only shows guests with published expectations. An empty firing-alert table can indicate that there are no firing alerts for the host. Check the scrape status alongside summary panels.

## Alert behavior

| Alert | Condition |
|---|---|
| Disk latency | Rate of time spent on I/O divided by rate of completed operations over five minutes, separately for reads and writes. Idle devices yield no series. Whole NVMe, SCSI and virtio disks are selected to avoid counting partitions and stacked dm/md devices again. Warning above 20 ms for 5 min. Critical above 100 ms for 2 min. Verify device selection and calibrate against actual workload SLOs. |
| RAID | An active member count below the required member count pages on the first evaluation. An absent active count for a known array raises a separate warning. An array missing all samples requires an explicit production array inventory or another health signal. A single-disk host may have no md series. |
| Load | Load5 per logical CPU above 1.5 for 10 min. Load includes tasks in uninterruptible sleep. Compare against CPU utilization and `rate(node_pressure_io_waiting_seconds_total[5m])`. |
| Memory | Warning for available memory below 10% or memory PSI some above 5% for 5 min. Critical for memory PSI full above 10% with available memory below 5% for 2 min, or a detected OOM kill. OOM and memory availability remain useful when PSI is unavailable. |
| VM state | An explicitly expected running domain alerts on a reported non-running state after 30 s. Libvirt running and blocked states are accepted. Paused includes I/O-paused domains. Inspect `virsh domstate DOMAIN --reason` and storage logs to identify the pause reason. Missing metrics from a healthy libvirt collection raise a separate alert after 2 min. |
| Packet loss | More than 10% failed ICMP samples over five minutes for 2 min, with at least 16 returned samples. At a 15 s interval, this estimates loss from roughly 20 sampled probes. Interface drops are a separate local signal. |
| Reachability and exporter health | Combined ICMP failure and failed Node Exporter scrape for 1 min raises host-unreachable. Failed scrapes and a failed libvirt collection have individual alerts. A Blackbox scrape outage is a probe warning. |

The guest playbook writes a Node Exporter textfile metric, `abrnoc_vm_expected_running{domain="abrnoc-lab-guest"} 1`. An absent or zero expected-state sample represents no current running expectation. Update the file atomically before planned guest stop and retain the expectation during a fault test. In production, emit desired state from the orchestrator using a stable instance ID and compute assignment, with a freshness alert independent of the failed host. The lab textfile is lost along with Node Exporter during a host-wide outage. The host-level alert covers that condition.

Critical alerts need 24/7 paging for current impact or imminent availability risk. Warnings go to business-hours triage. The lab receivers retain alerts in Alertmanager with no external delivery integration. Production should configure paging and warning destinations with protected receiver credentials and test delivery plus recovery. Grouping uses host and alert name. Compute-unreachable inhibits compute-dependent alerts for the same host. Critical alerts inhibit matching lower-severity alerts for the same signal and resource.

## Synthetic end-to-end replay

With Python 3 and the pinned Prometheus and Alertmanager binaries on `PATH`, run `python3 synthetic/demo.py` on a development machine with ports 19090, 19091 and 19093 free on loopback. It starts a temporary metrics server plus both native binaries. Production rule expressions, hold durations and Alertmanager routing are used. The fixture uses a short scrape interval and a short alert resend delay to keep the run bounded. A synthetic RAID drops from two active members to one, and an expected VM reports shut off. Both alerts must appear as firing in the Prometheus API and active in the Alertmanager API. The fixture then restores healthy values and asserts both alerts disappear. It shuts down its own processes and removes its temporary data. No persistent host storage, guest, or public endpoint is involved.

- [Prometheus release downloads and checksums](https://prometheus.io/download/)
- [Blackbox ICMP permissions](https://github.com/prometheus/blackbox_exporter#permissions)
- [Inovex libvirt exporter v1.7.2 metric contract](https://github.com/inovex/prometheus-libvirt-exporter/tree/v1.7.2)
- [Node Exporter collector reference](https://github.com/prometheus/node_exporter)
