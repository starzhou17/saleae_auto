#!/usr/bin/env python3
"""Capture/export digital Saleae Logic 1.x data through the legacy socket API."""
import argparse
import socket
import subprocess
import time
from pathlib import Path


def send_command(sock, command, timeout=180, expect_nak=False):
    print(f">> {command}")
    sock.settimeout(timeout)
    sock.sendall((command + "\0").encode("utf-8"))
    buf = ""
    while "ACK" not in buf:
        chunk = sock.recv(4096).decode("utf-8", errors="replace")
        if not chunk:
            raise RuntimeError("Saleae socket closed")
        buf += chunk
        if buf.startswith("NAK"):
            if expect_nak:
                return None
            raise RuntimeError(f"Saleae returned NAK for {command}")
    ret, _ = buf.split("ACK", 1)
    return ret.strip()


def wait_for_port(host, port, seconds=12):
    deadline = time.time() + seconds
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            time.sleep(0.5)
    return False


def ensure_logic(logic_path, host, port):
    if wait_for_port(host, port, seconds=1):
        return
    if not Path(logic_path).exists():
        raise FileNotFoundError(logic_path)
    subprocess.Popen([logic_path, "-disablepopups", "-socket"])
    if not wait_for_port(host, port, seconds=15):
        raise RuntimeError("Saleae socket server did not start. Launch Logic with -socket manually.")


def choose_rate(rates_text, minimum):
    rates = []
    for line in rates_text.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 2:
            try:
                rates.append((int(parts[0]), int(parts[1])))
            except ValueError:
                pass
    digital_only = [r for r in rates if r[1] == 0]
    acceptable = [r for r in digital_only if r[0] >= minimum]
    if acceptable:
        return min(acceptable, key=lambda r: r[0])
    if digital_only:
        return max(digital_only, key=lambda r: r[0])
    raise RuntimeError("No digital-only Saleae sample rate found")


def wait_processing(sock):
    for _ in range(300):
        ret = send_command(sock, "IS_PROCESSING_COMPLETE", expect_nak=True)
        if ret and ret.upper() == "TRUE":
            return
        time.sleep(0.2)
    raise TimeoutError("Saleae processing did not complete")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--logic", default=r"E:\saleae lnc\Logic.exe")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=10429)
    parser.add_argument("--seconds", type=float, default=0.005)
    parser.add_argument("--min-rate", type=int, default=24_000_000)
    parser.add_argument("--channels", type=int, nargs="+", default=[0, 1, 2, 3])
    parser.add_argument("--output", required=True, help="CSV output path")
    args = parser.parse_args()

    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()

    ensure_logic(args.logic, args.host, args.port)
    with socket.create_connection((args.host, args.port), timeout=10) as sock:
        devices = send_command(sock, "GET_CONNECTED_DEVICES")
        print(devices)
        rate = choose_rate(send_command(sock, "GET_ALL_SAMPLE_RATES"), args.min_rate)
        print(f"Using sample rate: digital={rate[0]} analog={rate[1]}")
        send_command(sock, f"SET_SAMPLE_RATE, {rate[0]}, {rate[1]}")
        send_command(sock, f"SET_CAPTURE_SECONDS, {args.seconds}")
        send_command(sock, "CAPTURE", timeout=5)
        wait_processing(sock)
        channel_args = ", ".join(f"{ch} DIGITAL" for ch in args.channels)
        export_path = str(output).replace("\\", "/")
        # Legacy EXPORT_DATA is more reliable than EXPORT_DATA2 for Logic 1.2.x.
        send_command(
            sock,
            "EXPORT_DATA, " + export_path + ", digital_channels, "
            + ", ".join(str(ch) for ch in args.channels)
            + ", all_time, csv, headers, comma, time_stamp, separate, row_per_change, dec",
            timeout=180,
        )

    deadline = time.time() + 30
    while time.time() < deadline:
        if output.exists() and output.stat().st_size > 64:
            print(f"Exported {output} ({output.stat().st_size} bytes)")
            return
        time.sleep(0.5)
    raise RuntimeError(f"CSV export did not appear or was empty: {output}")


if __name__ == "__main__":
    main()
