"""Generate the production architecture diagram with ReportLab."""
from argparse import ArgumentParser
from math import atan2, cos, sin

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfgen import canvas

parser = ArgumentParser(description=__doc__)
parser.add_argument("output", nargs="?", default="deliverables/Architecture-Diagram.pdf")
args = parser.parse_args()
WIDTH, HEIGHT = landscape(A3)
pdf = canvas.Canvas(args.output, pagesize=(WIDTH, HEIGHT))
pdf.setTitle("AbrNOC Production Architecture")
INK = "#13263B"
MUTED = "#455B70"
TEAL = "#067A76"
PURPLE = "#5B4788"
GRAY = "#637C91"


def text(x, y, value, size=12, color=INK, bold=False):
    pdf.setFillColor(HexColor(color))
    pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    pdf.drawString(x, HEIGHT - y, value)


def panel(x, y, width, height, title, lines, accent, background):
    pdf.setFillColor(HexColor(background))
    pdf.setStrokeColor(HexColor(accent))
    pdf.roundRect(x, HEIGHT - y - height, width, height, 10, fill=1, stroke=1)
    text(x + 16, y + 24, title, 14, accent, True)
    for index, line in enumerate(lines):
        text(x + 16, y + 47 + 17 * index, line)


def arrow(points, color=TEAL, dashed=False):
    pdf.setStrokeColor(HexColor(color))
    pdf.setLineWidth(1.8)
    if dashed:
        pdf.setDash(4, 3)
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        pdf.line(x1, HEIGHT - y1, x2, HEIGHT - y2)
    pdf.setDash()
    x, y = points[-1]
    px, py = points[-2]
    angle = atan2(y - py, x - px)
    head = pdf.beginPath()
    head.moveTo(x, HEIGHT - y)
    for offset in (-0.5, 0.5):
        head.lineTo(x - 9 * cos(angle + offset), HEIGHT - (y - 9 * sin(angle + offset)))
    head.close()
    pdf.setFillColor(HexColor(color))
    pdf.drawPath(head, fill=1, stroke=0)


pdf.setFillColor(HexColor("#F7FAFC"))
pdf.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)
text(48, 44, "ABRNOC  /  PRODUCTION DESIGN", 11, TEAL, True)
text(48, 83, "Highly available KVM and Ceph RBD", 31, INK, True)
text(48, 109, "Single-region design across rack and power failure domains", 14, MUTED)

panel(48, 143, 296, 112, "Quorum control plane", [
    "Three voters across racks",
    "VM desired state, ownership and scheduler",
    "One owner per VM, N+1 capacity or greater"], PURPLE, "#F3EFF9")
panel(447, 143, 296, 112, "KVM / libvirt compute", [
    "N hypervisors across racks and power domains",
    "Tenant networks on dual-switch fabric",
    "Restore validated VM and network identity"], TEAL, "#EAF6F4")
panel(846, 143, 296, 112, "Out-of-band management", [
    "Independent, redundant BMC network",
    "Quorum-authorized power fencing",
    "Verify old writer is isolated before failover"], PURPLE, "#F3EFF9")
arrow([(344, 205), (447, 205)], PURPLE, True)
text(361, 195, "Placement", 11, PURPLE, True)
arrow([(344, 158), (371, 158), (371, 128), (992, 128), (992, 143)], PURPLE, True)
text(685, 123, "Fence and verify", 10, PURPLE, True)
arrow([(846, 205), (743, 205)], PURPLE, True)
text(757, 195, "Power fence", 11, PURPLE, True)

panel(447, 305, 296, 82, "Dual Ceph client fabric", [
    "Scoped cephx identities carry QEMU RBD I/O",
    "Independent switch paths"], TEAL, "#EAF6F4")
arrow([(595, 255), (595, 305)])
text(605, 283, "RBD client I/O", 11, TEAL, True)

panel(48, 305, 296, 124, "Ceph control services", [
    "Three MONs in separate racks, quorum 2 of 3",
    "Two managers across failure domains",
    "Client maps and health through Ceph fabric"], TEAL, "#EAF6F4")
arrow([(447, 351), (344, 351)])
text(368, 339, "Maps", 11, TEAL, True)

panel(447, 438, 296, 156, "Ceph storage across four racks", [
    "Dedicated storage hosts and local NVMe OSDs",
    "CRUSH spreads three RBD copies across racks",
    "Pool size 3 / min_size 2",
    "Dual OSD replication and recovery fabric",
    "Reserve rebuild headroom after one rack loss"], TEAL, "#EAF6F4")
arrow([(595, 387), (595, 438)])
text(605, 417, "RBD data", 11, TEAL, True)

panel(48, 471, 296, 123, "Independent data services", [
    "PostgreSQL: Patroni, DCS quorum, watchdog",
    "MongoDB: three voting data-bearing members",
    "Rack anti-affinity and durable write policies"], PURPLE, "#F3EFF9")
panel(846, 305, 296, 124, "Observability and on-call", [
    "Prometheus, Alertmanager and Grafana",
    "Guest probes, Ceph, host and database health",
    "Off-host logs and critical paging"], GRAY, "#EDF2F7")
arrow([(743, 226), (794, 226), (794, 343), (846, 343)], GRAY, True)
arrow([(743, 484), (794, 484), (794, 384), (846, 384)], GRAY, True)

panel(846, 471, 296, 123, "Independent off-site recovery", [
    "Encrypted, immutable VM and data backups",
    "VM definitions, networks and database logs",
    "Tested restore and regional cutover runbooks"], GRAY, "#EDF2F7")
arrow([(743, 539), (846, 539)], GRAY, True)
text(766, 528, "Backup", 11, GRAY, True)
arrow([(198, 594), (198, 620), (997, 620), (997, 594)], GRAY, True)
text(501, 638, "Database backups and recovery logs", 11, GRAY, True)

panel(48, 672, 1094, 98, "Failover sequence", [
    "Detect impact, quarantine placement, verify quorum, fence the old host and confirm isolation.",
    "Check storage and destination capacity, transfer VM ownership, start in controlled waves and verify guest services."], INK, "#FFFFFF")
arrow([(48, 802), (76, 802)], TEAL)
text(85, 806, "Storage", 10, MUTED)
arrow([(157, 802), (185, 802)], PURPLE, True)
text(194, 806, "Control and fencing", 10, MUTED)
arrow([(315, 802), (343, 802)], GRAY, True)
text(352, 806, "Telemetry and backup", 10, MUTED)

pdf.showPage()
pdf.save()
