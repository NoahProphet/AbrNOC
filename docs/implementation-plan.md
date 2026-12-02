# Implementation plan

Target Debian 13 (Trixie) amd64 for compute and Ubuntu 24.04 LTS for monitoring. Verify the private link before deployment. Use the explicit QEMU lab override while nested KVM is unavailable.

1. Inspect Git and both hosts before changing infrastructure.
2. Build the compute role and private monitoring stack independently.
3. Validate static configuration, then provision compute twice with identical inputs.
4. Deploy monitoring, exercise guest and RAID alert paths, and record recovery.
5. Produce architecture, incident response and Appendix A deliverables. Review publication content before committing.
