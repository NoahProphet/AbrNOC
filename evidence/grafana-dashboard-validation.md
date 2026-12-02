# Grafana dashboard validation

- Compose configuration and dashboard JSON passed local checks. The dashboard has 19 grid elements with unique IDs, no overlaps, and 16 host-filtered queries using the provisioned Prometheus datasource.
- Grafana 13.3.2 ran in a temporary loopback-only container using the monitoring host's cached image. The test copy of the datasource pointed at the existing lab Prometheus loopback endpoint. The running lab Compose project and its Grafana volume were left in place.
- The Grafana API reported one provisioned dashboard with UID `abrnoc-compute`, a healthy `prometheus` datasource, and the configured compute host in the selector query. All 16 panel expressions returned successfully through Grafana. Scrape, libvirt collection, ICMP, host pressure, and disk latency queries returned live series. RAID, VM, desired state, and firing-alert queries returned no series during the sample.
- After restarting the temporary Grafana container, the API still reported exactly one provisioned dashboard with the same UID and a healthy datasource. The test container was removed.
- Panel layout and units were checked in the JSON. Browser rendering was not inspected.
