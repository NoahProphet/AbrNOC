#!/usr/bin/env python3
"""Exercise real Prometheus rules with synthetic metrics and an isolated Alertmanager."""
import contextlib
import datetime
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import tempfile
import threading
import time
from urllib.error import URLError
from urllib.request import urlopen


EXPECTED = {"RaidDegraded", "VMUnexpectedState"}
HERE = Path(__file__).resolve().parent


class Fixture(BaseHTTPRequestHandler):
    degraded = True

    def do_GET(self):
        if self.path == "/node":
            active = 1 if self.degraded else 2
            body = (
                'node_md_disks_required{device="md-fixture"} 2\n'
                f'node_md_disks{{device="md-fixture",state="active"}} {active}\n'
                'abrnoc_vm_expected_running{domain="synthetic-vm"} 1\n'
            )
        elif self.path == "/libvirt":
            state, description = (5, "the domain is shut off") if self.degraded else (1, "the domain is running")
            body = 'libvirt_up 1\n' + f'libvirt_domain_info_state{{domain="synthetic-vm",state_desc="{description}"}} {state}\n'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.end_headers()
        self.wfile.write(body.encode())


def fetch(port, path):
    with urlopen(f"http://127.0.0.1:{port}{path}", timeout=2) as response:
        return response.read().decode()


def active_alerts():
    prom = json.loads(fetch(19090, "/api/v1/alerts"))["data"]["alerts"]
    alertmanager = json.loads(fetch(19093, "/api/v2/alerts"))
    return [alert for alert in prom if alert["state"] == "firing"], [
        alert for alert in alertmanager if alert["status"]["state"] == "active"
    ]


def wait_until(check, processes):
    deadline = time.monotonic() + 100
    while time.monotonic() < deadline:
        if any(process.poll() is not None for process in processes):
            raise RuntimeError("Prometheus or Alertmanager exited before the demo finished")
        try:
            results = active_alerts()
            if all(check({alert["labels"]["alertname"] for alert in group}) for group in results):
                return results
        except URLError:
            pass
        time.sleep(1)
    raise RuntimeError("Timed out waiting for the expected alert transition")


def evidence(stage, alerts):
    print(json.dumps({
        "test": "synthetic",
        "stage": stage,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "fixture_node": fetch(19091, "/node").splitlines(),
        "fixture_libvirt": fetch(19091, "/libvirt").splitlines(),
        "prometheus_firing": alerts[0],
        "alertmanager_active": alerts[1],
    }, indent=2), flush=True)


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def main():
    with contextlib.ExitStack() as resources:
        work = Path(resources.enter_context(tempfile.TemporaryDirectory(prefix="abrnoc-synthetic-")))
        fixture = resources.enter_context(ThreadingHTTPServer(("127.0.0.1", 19091), Fixture))
        threading.Thread(target=fixture.serve_forever, daemon=True).start()
        resources.callback(fixture.shutdown)
        processes = []
        for command in (
            ["alertmanager", f"--config.file={HERE.parent / 'alertmanager.yml'}",
             f"--storage.path={work / 'alertmanager'}", "--web.listen-address=127.0.0.1:19093",
             "--cluster.listen-address="],
            ["prometheus", f"--config.file={HERE / 'prometheus.yml'}",
             f"--storage.tsdb.path={work / 'prometheus'}", "--web.listen-address=127.0.0.1:19090",
             "--web.external-url=http://127.0.0.1:19090", "--rules.alert.resend-delay=2s"],
        ):
            process = subprocess.Popen(command, stdout=None, stderr=None)
            processes.append(process)
            resources.callback(stop, process)
        evidence("firing", wait_until(lambda names: names == EXPECTED, processes))
        Fixture.degraded = False
        evidence("recovered", wait_until(lambda names: not names, processes))


if __name__ == "__main__":
    main()
