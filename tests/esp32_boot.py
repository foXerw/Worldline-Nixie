"""Boot the actual merged Arduino image on Espressif QEMU, check its UART.

Requires the Espressif fork of qemu-system-xtensa. No physical port is opened.
"""
import argparse
import os
from pathlib import Path
import re
import selectors
import shutil
import subprocess
import tempfile
import time

FRAME = re.compile(r"[0-9]\.[0-9]{6}")
HOME = "1.048596"


class SerialConsole:
    def __init__(self, process):
        self.process = process
        self.pending = bytearray()
        self.history = []
        self.selector = selectors.DefaultSelector()
        self.selector.register(process.stdout, selectors.EVENT_READ)

    def line(self, deadline):
        while b'\n' not in self.pending:
            if not self.selector.select(max(0.0, deadline - time.monotonic())):
                raise TimeoutError("ESP32 UART timed out")
            data = os.read(self.process.stdout.fileno(), 4096)
            if not data:
                raise RuntimeError("QEMU exited before READY")
            self.pending.extend(data)
        end = self.pending.index(10)
        line = bytes(self.pending[:end]).decode(errors='replace').strip()
        del self.pending[:end + 1]
        self.history.append(line)
        if any(s in line for s in ("Guru Meditation", "assert failed", "Rebooting...")):
            raise RuntimeError(line)
        return line

    def exchange(self, command, expected, *, moving=True, diagnostics=None):
        if command:
            self.process.stdin.write(command.encode("ascii"))
            self.process.stdin.flush()
        frames, messages = [], []
        deadline = time.monotonic() + 55
        while time.monotonic() < deadline:
            line = self.line(deadline)
            if line == 'READY':
                break
            if FRAME.fullmatch(line):
                frames.append(line)
            else:
                messages.append(line)
        else:
            raise TimeoutError("No READY received")
        if not frames or frames[-1] != expected or (moving and len(set(frames)) < 2):
            raise RuntimeError(f"{command!r}: unexpected readings {frames!r}")
        if diagnostics and not any(diagnostics in m for m in messages):
            raise RuntimeError(f"Missing {diagnostics!r} in {messages!r}")
        print(f"PASS  {command.strip() or 'boot':<12} {frames[-1]}   {len(frames)} frames", flush=True)
        return frames


def verify(console):
    console.exchange("", HOME, diagnostics="No OLED")
    for target in ("0.571024", "0.337187", HOME):
        console.exchange('j', target)
    console.exchange("s", HOME, moving=False, diagnostics="No OLED")
    console.exchange("0.012345\r\n", "0.012345")
    console.exchange("0.0123456\n", "0.012345", moving=False, diagnostics="INVALID")
    frames = console.exchange('t', "0.012345")
    if frames != [f"{i}.{str(i)*6}" for i in range(10)] + ["1.234567", "0.012345"]:
        raise RuntimeError(f"Incorrect segment test sequence: {frames}")
    console.exchange("j", HOME)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--qemu', default='qemu-system-xtensa')
    args = parser.parse_args()
    if args.image.stat().st_size != 4 * 1024 * 1024:
        parser.error('Use the 4 MiB .ino.merged.bin file, not the app partition.')
    with tempfile.TemporaryDirectory() as folder:
        flash = Path(folder) / "flash.bin"
        shutil.copyfile(args.image, flash)
        with subprocess.Popen(
            [args.qemu, '-M', 'esp32', '-nographic', '-nic', 'none', '-icount', '3',
             '-drive', f'file={flash},if=mtd,format=raw'],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        ) as proc:
            console = SerialConsole(proc)
            try:
                verify(console)
            except Exception:
                print('\n'.join(console.history[-25:]))
                raise
            finally:
                console.selector.close()
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()


if __name__ == "__main__":
    main()
