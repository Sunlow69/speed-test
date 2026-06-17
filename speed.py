"""
Simple Internet speed test tool.

Usage examples:
  python speed.py --download-url https://example.com/largefile
  python speed.py --upload-url https://example.com/upload --upload-bytes 5000000
  python speed.py                 # falls back to speedtest.net (requires `speedtest-cli`)

The script measures:
 - Ping (ICMP via system ping)
 - Download throughput (bytes/sec -> Mbps)
 - Upload throughput (bytes/sec -> Mbps)

When testing against a custom server you should provide `--download-url` and/or
`--upload-url`. If none provided the script uses `speedtest` to test against
public speedtest servers.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import platform
import re
import random
import string
import socket
import subprocess
import sys
import time
from typing import Optional, Tuple

import requests


def mbps_from_bps(bps: float) -> float:
	return bps * 8 / 1_000_000


def measure_ping(host: str, count: int = 4, timeout: int = 4) -> Optional[Tuple[float, float, float]]:
	"""Return (min_ms, avg_ms, max_ms) or None if ping failed."""
	system = platform.system()
	if system == "Windows":
		cmd = ["ping", "-n", str(count), "-w", str(timeout * 1000), host]
	else:
		cmd = ["ping", "-c", str(count), "-W", str(timeout), host]

	try:
		out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, universal_newlines=True)
	except Exception:
		return None

	# Try Windows style: Minimum = 1ms, Maximum = 3ms, Average = 2ms
	m = re.search(r"Minimum = (\d+)ms, Maximum = (\d+)ms, Average = (\d+)ms", out)
	if m:
		mn, mx, av = map(float, (m.group(1), m.group(2), m.group(3)))
		return mn, av, mx

	# Try Unix style: rtt min/avg/max/mdev = 0.030/0.030/0.030/0.000 ms
	m = re.search(r"=\s*([0-9.]+)/([0-9.]+)/([0-9.]+)/", out)
	if m:
		mn, av, mx = map(float, (m.group(1), m.group(2), m.group(3)))
		return mn, av, mx

	return None


def measure_download(url: str, timeout: int = 30) -> Optional[float]:
	"""Measure download speed by streaming the response. Returns bytes/sec."""
	try:
		with requests.get(url, stream=True, timeout=10) as r:
			r.raise_for_status()
			start = time.time()
			total = 0
			for chunk in r.iter_content(chunk_size=64 * 1024):
				if not chunk:
					break
				total += len(chunk)
				# stop if timeout exceeded
				if time.time() - start > timeout:
					break
			elapsed = time.time() - start
			if elapsed <= 0:
				return None
			return total / elapsed
	except Exception:
		return None


def _data_generator(total_bytes: int, chunk_size: int = 64 * 1024):
	sent = 0
	while sent < total_bytes:
		remain = total_bytes - sent
		size = chunk_size if remain >= chunk_size else remain
		# send pseudo-random data
		yield os.urandom(size)
		sent += size


def measure_upload(url: str, total_bytes: int = 5 * 1024 * 1024, timeout: int = 60) -> Optional[float]:
	"""Measure upload speed by streaming POST data. Returns bytes/sec."""
	try:
		gen = _data_generator(total_bytes)
		start = time.time()
		r = requests.post(url, data=gen, timeout=timeout)
		elapsed = time.time() - start
		# we consider bytes uploaded = total_bytes if response returned
		if elapsed <= 0:
			return None
		return total_bytes / elapsed
	except Exception:
		return None


def run_speedtest_fallback() -> None:
	def print_speedtest_results(result: dict) -> None:
		print(f"Download: {mbps_from_bps(float(result.get('download', 0))):.2f} Mbps")
		print(f"Upload:   {mbps_from_bps(float(result.get('upload', 0))):.2f} Mbps")
		if result.get("ping") is not None:
			print(f"Ping: {float(result['ping']):.1f} ms")
		client = result.get("client")
		server = result.get("server")
		if client:
			print(f"Your public IP: {client.get('ip')}  ISP: {client.get('isp')}")
		if server:
			server_host = server.get('host')
			server_name = server.get('name') or server.get('sponsor')
			print(f"Speedtest server: {server_name} ({server_host})")
			if server_host:
				server_ip, server_rev = resolve_host_info(server_host)
				if server_ip:
					print(f"Speedtest destination IP: {server_ip}")
				if server_rev:
					print(f"Speedtest destination reverse name: {server_rev}")

	# Try Python speedtest library first.
	try:
		import speedtest

		s = speedtest.Speedtest()
		print("Finding best server...")
		s.get_best_server()
		print("Measuring download...")
		down = s.download()
		print("Measuring upload...")
		up = s.upload()
		print()
		print_speedtest_results(s.results.dict())
		return
	except Exception as e:
		print("Python speedtest library failed:", e)

	# Fallback to the speedtest CLI module if available.
	try:
		print("Trying speedtest CLI binary fallback...")
		proc = subprocess.run(
			[sys.executable, "-m", "speedtest", "--json"],
			capture_output=True,
			text=True,
			check=True,
		)
		result = json.loads(proc.stdout)
		print_speedtest_results(result)
		return
	except subprocess.CalledProcessError as e:
		stderr = e.stderr.strip() if e.stderr else ""
		print("speedtest CLI fallback failed:", stderr or str(e))
		if "403" in stderr or "Forbidden" in stderr:
			print("Server returned HTTP 403. Your network may be blocking the speedtest endpoint or the speedtest backend may require an updated client.")
		return
	except Exception as e:
		print("speedtest CLI fallback failed:", e)


def get_public_ip_info() -> Optional[dict]:
	"""Query public IP and ISP information from common services."""
	try:
		r = requests.get("https://ipinfo.io/json", timeout=5)
		if r.ok:
			j = r.json()
			return {"ip": j.get("ip"), "isp": j.get("org"), "city": j.get("city"), "region": j.get("region"), "country": j.get("country")}
	except Exception:
		pass

	try:
		r = requests.get("http://ip-api.com/json", timeout=5)
		if r.ok:
			j = r.json()
			return {"ip": j.get("query"), "isp": j.get("isp"), "city": j.get("city"), "region": j.get("regionName"), "country": j.get("country")}
	except Exception:
		pass

	return None


def resolve_host_info(hostname: str) -> Tuple[Optional[str], Optional[str]]:
	"""Resolve a hostname to IP and attempt reverse DNS. Returns (ip, reverse_name)."""
	try:
		ip = socket.gethostbyname(hostname)
	except Exception:
		return None, None
	try:
		rev = socket.gethostbyaddr(ip)[0]
	except Exception:
		rev = None
	return ip, rev


def get_url_destination_info(url: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
	"""Extract the destination host from a URL and resolve it to IP and reverse DNS."""
	from urllib.parse import urlparse

	try:
		parsed = urlparse(url)
		hostname = parsed.hostname
	except Exception:
		return None, None, None
	if not hostname:
		return None, None, None
	ip, rev = resolve_host_info(hostname)
	return hostname, ip, rev


def main() -> int:
	p = argparse.ArgumentParser(description="Simple internet speed test tool")
	p.add_argument("--download-url", help="Full URL to download from (streaming)")
	p.add_argument("--upload-url", help="Full URL to POST upload data to")
	p.add_argument("--ping-host", help="Hostname to ping (defaults to host in download/upload URL)")
	p.add_argument("--upload-bytes", type=int, default=5 * 1024 * 1024, help="Bytes to upload when testing upload")
	p.add_argument("--ping-count", type=int, default=4)
	args = p.parse_args()

	download_url = args.download_url
	upload_url = args.upload_url
	ping_host = args.ping_host

	if not download_url and not upload_url:
		print("No custom URLs provided — using speedtest.net fallback (requires 'speedtest-cli').")
		run_speedtest_fallback()
		return 0

	if not ping_host:
		# try to derive host from a provided URL
		url = download_url or upload_url
		if url:
			_, ping_host, _ = get_url_destination_info(url)

	if download_url:
		d_host, d_ip, d_rev = get_url_destination_info(download_url)
		if d_host:
			print(f"Download destination: {d_host}")
			if d_ip:
				print(f"Download destination IP: {d_ip}")
			if d_rev:
				print(f"Download destination reverse name: {d_rev}")

	if upload_url:
		u_host, u_ip, u_rev = get_url_destination_info(upload_url)
		if u_host:
			print(f"Upload destination: {u_host}")
			if u_ip:
				print(f"Upload destination IP: {u_ip}")
			if u_rev:
				print(f"Upload destination reverse name: {u_rev}")

	if ping_host:
		print(f"Pinging {ping_host}...")
		ping_res = measure_ping(ping_host, count=args.ping_count)
		if ping_res:
			mn, av, mx = ping_res
			print(f"Ping min/avg/max: {mn:.1f} / {av:.1f} / {mx:.1f} ms")
		else:
			print("Ping failed or blocked by permissions.")

	# Show public IP and ISP info
	pub = get_public_ip_info()
	if pub:
		print(f"Your public IP: {pub.get('ip')}  ISP: {pub.get('isp')}  Location: {pub.get('city')}, {pub.get('region')}, {pub.get('country')}")

	# Show resolved server IP/name if we have a host
	if ping_host:
		server_ip, server_rev = resolve_host_info(ping_host)
		if server_ip:
			print(f"Server IP: {server_ip}")
		if server_rev:
			print(f"Server reverse name: {server_rev}")

	if download_url:
		print(f"Testing download from {download_url} ...")
		down_bps = measure_download(download_url)
		if down_bps:
			print(f"Download: {mbps_from_bps(down_bps):.2f} Mbps ({down_bps / 1024:.1f} kB/s)")
		else:
			print("Download test failed.")

	if upload_url:
		print(f"Testing upload to {upload_url} ({args.upload_bytes} bytes) ...")
		up_bps = measure_upload(upload_url, total_bytes=args.upload_bytes)
		if up_bps:
			print(f"Upload: {mbps_from_bps(up_bps):.2f} Mbps ({up_bps / 1024:.1f} kB/s)")
		else:
			print("Upload test failed.")

	return 0


if __name__ == "__main__":
	raise SystemExit(main())

