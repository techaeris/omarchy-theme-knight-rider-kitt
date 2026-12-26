#!/usr/bin/env python3
"""K.I.T.T. Operations Desk collector: streams compact JSON telemetry snapshots
every N seconds (default 2s) for the Foundation OLED active wallpaper dashboard.

Pure Python 3 stdlib, direct /proc and /sys reads, read-only local SQLite lookup
for Antigravity session titles, and Hyprland client metadata for distinct
click-through window focus. Zero network calls.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import select
import sqlite3
import stat
import subprocess
import sys
import time
import unicodedata
from pathlib import Path
from urllib.parse import quote

HOME = Path(os.environ.get("HOME") or os.path.expanduser("~"))
TICK = os.sysconf("SC_CLK_TCK")
PAGE = os.sysconf("SC_PAGE_SIZE")
UID = os.getuid()

AGENT_NAMES = {
    "agy": "antigravity",
    "antigravity": "antigravity",
    "claude": "claude",
    "codex": "codex",
    "gemini": "gemini",
    "grok": "grok",
    "cursor-agent": "cursor",
    "opencode": "opencode",
}
PROVIDER_LABELS = {
    "antigravity": "ANTIGRAVITY",
    "claude": "CLAUDE",
    "codex": "CODEX",
    "gemini": "GEMINI",
    "grok": "GROK",
    "cursor": "CURSOR",
    "opencode": "OPENCODE",
}
GENERIC_TITLES = {
    "antigravity", "◆ antigravity", "ghostty", "foot", "kitty", "alacritty",
    "terminal", "bash", "zsh", "fish", "",
}
UUID_LOCK_RE = re.compile(r"/presence/([0-9a-fA-F-]{16,64})\.lock$")
JUNK = re.compile(r"[\s\x00-\x1f\x7f-\x9f\ud800-\udfff]+")


def clean(value, limit=100):
    text = "" if value is None else str(value)
    if not text.isascii():
        text = "".join(ch for ch in text if unicodedata.category(ch) != "Cf")
    text = JUNK.sub(" ", text).strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def guard(fn, default=None):
    try:
        return fn()
    except Exception:
        return default


def read(path, max_bytes=262144):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
    try:
        data = bytearray()
        while len(data) <= max_bytes:
            chunk = os.read(fd, min(65536, max_bytes + 1 - len(data)))
            if not chunk:
                return data.decode("utf-8", errors="replace")
            data.extend(chunk)
        raise ValueError("file exceeds byte limit")
    finally:
        os.close(fd)


def read_regular(path, max_bytes=262144):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("expected a regular file")
        data = bytearray()
        while len(data) <= max_bytes:
            chunk = os.read(fd, min(65536, max_bytes + 1 - len(data)))
            if not chunk:
                return data.decode("utf-8", errors="replace")
            data.extend(chunk)
        raise ValueError("file exceeds byte limit")
    finally:
        os.close(fd)


def num(value):
    if isinstance(value, float):
        return value if math.isfinite(value) else 0
    return value if isinstance(value, int) and not isinstance(value, bool) else 0


# ---------------------------------------------------------------- processes & windows

def scan_processes():
    procs = {}
    for name in os.listdir("/proc"):
        if not name.isdigit():
            continue
        try:
            raw = read(f"/proc/{name}/stat")
            end = raw.rindex(")")
            f = raw[end + 2:].split()
            procs[int(name)] = {
                "comm": raw[raw.index("(") + 1:end],
                "ppid": int(f[1]),
                "tty": int(f[4]),
                "ticks": int(f[11]) + int(f[12]),
                "start": int(f[19]),
                "rss": int(f[21]) * PAGE,
                "cpu": 0.0,
            }
        except (OSError, ValueError, IndexError):
            continue
    return procs


def link(pid, what):
    try:
        return os.readlink(f"/proc/{pid}/{what}").removesuffix(" (deleted)")
    except OSError:
        return None


def cmdline(pid):
    try:
        args = read(f"/proc/{pid}/cmdline").rstrip("\0").split("\0")
    except (OSError, ValueError):
        return []
    return args[0].split(" ") if len(args) == 1 and " --" in args[0] else args


def ancestors(procs, pid):
    seen = {pid}
    pid = procs[pid]["ppid"]
    while pid in procs and pid not in seen:
        seen.add(pid)
        yield pid
        pid = procs[pid]["ppid"]


def hyprland_clients_by_pid():
    """Map Hyprland window PID -> {address, title, workspace, class}."""
    try:
        raw = subprocess.check_output(["hyprctl", "clients", "-j"], text=True, timeout=0.35)
        items = json.loads(raw)
    except Exception:
        return {}
    by_pid = {}
    if not isinstance(items, list):
        return by_pid
    for c in items:
        if not isinstance(c, dict):
            continue
        pid = c.get("pid")
        addr = c.get("address")
        if not isinstance(pid, int) or pid <= 1 or not isinstance(addr, str):
            continue
        ws_obj = c.get("workspace") or {}
        ws_name = clean(ws_obj.get("name") or ws_obj.get("id") or "", 12)
        by_pid[pid] = {
            "address": addr if re.fullmatch(r"0x[0-9a-fA-F]+", addr) else "",
            "title": clean(c.get("title") or "", 64),
            "workspace": ws_name,
            "class": clean(c.get("class") or "", 40),
        }
    return by_pid


def agy_conversation_ids_for_tree(tree_pids):
    """Find Antigravity conversation UUID(s) locked by a running agy process tree."""
    found = []
    for p in tree_pids:
        fd_dir = Path(f"/proc/{p}/fd")
        try:
            for fd in fd_dir.iterdir():
                try:
                    target = os.readlink(fd)
                except OSError:
                    continue
                m = UUID_LOCK_RE.search(target)
                if m and m.group(1) not in found:
                    found.append(m.group(1))
        except OSError:
            continue
    return found


def agy_titles_from_db(conv_ids):
    """Read-only lookup of Antigravity conversation titles by UUID."""
    if not conv_ids:
        return {}
    db_path = HOME / ".gemini/antigravity-cli/conversation_summaries.db"
    if not db_path.is_file():
        return {}
    out = {}
    db = sqlite3.connect(f"file:{quote(str(db_path))}?mode=ro", uri=True, timeout=0.25)
    try:
        placeholders = ",".join("?" for _ in conv_ids)
        sql = f"SELECT conversation_id, title FROM conversation_summaries WHERE conversation_id IN ({placeholders})"
        for cid, title in db.execute(sql, conv_ids):
            t = clean(title, 52)
            if t:
                out[str(cid)] = t
    finally:
        db.close()
    return out


def agy_recent_active_titles(limit=6):
    """Fallback list of most recently modified top-level Antigravity titles."""
    db_path = HOME / ".gemini/antigravity-cli/conversation_summaries.db"
    if not db_path.is_file():
        return []
    db = sqlite3.connect(f"file:{quote(str(db_path))}?mode=ro", uri=True, timeout=0.25)
    try:
        rows = db.execute(
            "SELECT conversation_id, title, workspace_uris FROM conversation_summaries "
            "WHERE non_top_level = 0 AND killed = 0 AND title != '' "
            "ORDER BY last_modified_time DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [(str(r[0]), clean(r[1], 52), str(r[2] or "")) for r in rows]
    finally:
        db.close()


def agent_provider(pid, proc):
    if os.stat(f"/proc/{pid}").st_uid != UID:
        return None
    exe = link(pid, "exe") or ""
    provider = AGENT_NAMES.get(proc["comm"]) or AGENT_NAMES.get(os.path.basename(exe))
    if not provider:
        return None
    args = cmdline(pid)
    if any(a.startswith("--type=") for a in args):
        return None
    if provider == "claude" and "--chrome-native-host" in args:
        return None
    return provider


def host_of(procs, pid):
    for up in ancestors(procs, pid):
        comm = procs[up]["comm"]
        if comm in ("t3code", "t3"):
            return "T3 Code"
        if comm in ("foot", "kitty", "alacritty", "ghostty", "wezterm-gui"):
            return comm.upper()
    return "Terminal" if procs[pid]["tty"] else "Session"


def project_of(pid):
    cwd = link(pid, "cwd")
    if cwd is None:
        return None
    if cwd in (str(HOME), os.path.realpath(HOME)):
        return "Home"
    return clean(os.path.basename(cwd) or cwd, 48)


def window_for_pid(procs, pid, clients_by_pid):
    if pid in clients_by_pid:
        return clients_by_pid[pid]
    for up in ancestors(procs, pid):
        if up in clients_by_pid:
            return clients_by_pid[up]
    return None


def collect_agents(procs, uptime):
    found = {}
    for pid, proc in procs.items():
        provider = guard(lambda: agent_provider(pid, proc))
        if provider:
            found[pid] = provider

    children = {}
    for pid, proc in procs.items():
        children.setdefault(proc["ppid"], []).append(pid)

    clients_by_pid = guard(hyprland_clients_by_pid, {})

    raw_agents = []
    all_conv_ids = []
    for pid, provider in found.items():
        if any(found.get(up) == provider for up in ancestors(procs, pid)):
            continue
        tree, stack = set(), [pid]
        while stack:
            cur = stack.pop()
            if cur not in tree:
                tree.add(cur)
                stack.extend(children.get(cur, []))
        cids = agy_conversation_ids_for_tree(tree) if provider == "antigravity" else []
        all_conv_ids.extend(cids)
        win = window_for_pid(procs, pid, clients_by_pid)
        raw_agents.append((pid, provider, tree, cids, win))

    title_map = guard(lambda: agy_titles_from_db(list(dict.fromkeys(all_conv_ids))), {})
    recent_agy = guard(lambda: agy_recent_active_titles(6), []) if any(
        p == "antigravity" and not cids for _, p, _, cids, _ in raw_agents
    ) else []
    used_recent = set()

    out = []
    # Sort newest-started first for stable recent-title fallback matching
    raw_agents.sort(key=lambda item: -procs[item[0]]["start"])

    for pid, provider, tree, cids, win in raw_agents:
        label = PROVIDER_LABELS.get(provider, provider.upper())
        host = host_of(procs, pid)
        proj = project_of(pid) or "Workspace"
        ws = win["workspace"] if win else ""
        addr = win["address"] if win else ""
        win_title = win["title"] if win else ""

        # Resolve the cleanest, most distinguishable short session title:
        # 1. Exact locked Antigravity conversation title from DB
        # 2. Meaningful Hyprland window title (not generic "◆ Antigravity" / "ghostty")
        # 3. Recent Antigravity session title fallback if unlocked
        # 4. Crisp fallback: "<LABEL> // <project>" (+ workspace badge)
        session_title = ""
        for cid in cids:
            if cid in title_map:
                session_title = title_map[cid]
                break
        if not session_title and win_title and win_title.lower() not in GENERIC_TITLES:
            session_title = clean(win_title, 48)
        if not session_title and provider == "antigravity":
            for cid, rtitle, _ in recent_agy:
                if cid not in used_recent and rtitle:
                    session_title = rtitle
                    used_recent.add(cid)
                    break
        if not session_title:
            session_title = f"{label} // {proj}" + (f" ({ws})" if ws else "")

        subtitle = f"{label} • {proj}"

        out.append({
            "provider": provider,
            "label": label,
            "session_title": session_title,
            "subtitle": subtitle,
            "workspace": ws,
            "address": addr,
            "host": host,
            "project": proj,
            "pid": pid,
            "uptime_s": max(0, int(uptime - procs[pid]["start"] / TICK)),
            "cpu_pct": round(sum(procs[p]["cpu"] for p in tree), 1),
            "rss": sum(procs[p]["rss"] for p in tree),
        })
    return sorted(out, key=lambda a: (0 if a["provider"] == "antigravity" else 1, -a["cpu_pct"], a["workspace"], a["pid"]))


# ---------------------------------------------------------------- system hardware

PLACEHOLDER_MODELS = {
    "", "to be filled by o.e.m.", "default string", "system product name",
    "not specified", "none", "unknown", "oem", "product name",
}


def machine_model():
    """Detect a concise, human-readable hardware model from DMI sysfs."""
    for dmi_file in ("/sys/class/dmi/id/product_name", "/sys/class/dmi/id/product_family"):
        raw = clean(guard(lambda p=dmi_file: read(p, max_bytes=256), ""), 48)
        if not raw or raw.lower() in PLACEHOLDER_MODELS:
            continue
        # Simplify Dell XPS SKU suffixes like "XPS 14 DA14260" / "XPS 16 9640" -> "XPS 14" / "XPS 16"
        m = re.match(r"^(?:Dell\s+)?(XPS\s+\d+)(?:\s+\S+)?$", raw, re.I)
        if m:
            return m.group(1).upper()
        # Keep concise model label for ThinkPad, Framework, MacBook, desktops, etc.
        raw = re.sub(r"^(?:Dell\s+Inc\.|LENOVO|HP|ASUSTeK\s+COMPUTER\s+INC\.)\s+", "", raw, flags=re.I)
        return clean(raw, 20)
    return clean(guard(lambda: os.uname().nodename, "SYSTEM"), 20) or "SYSTEM"


def meminfo():
    values = {}
    for line in read("/proc/meminfo").splitlines():
        key, rest = line.split(":", 1)
        values[key] = int(rest.split()[0]) * 1024
    return values


def temperature():
    named = {}
    for hwmon in Path("/sys/class/hwmon").glob("hwmon*"):
        name = guard(lambda: read(hwmon / "name").strip())
        named.setdefault(name, []).append(hwmon)
    for name in ("coretemp", "k10temp", "zenpower", "macsmc_soc_die"):
        readings = [
            guard(lambda p=p: int(read(p)) / 1000.0)
            for hwmon in named.get(name, ())
            for p in hwmon.glob("temp*_input")
        ]
        hottest = max((r for r in readings if r is not None), default=None)
        if hottest is not None:
            return round(hottest, 1)
    for zone in sorted(Path("/sys/class/thermal").glob("thermal_zone*")):
        if re.search("soc|cpu|x86_pkg", guard(lambda z=zone: read(z / "type"), ""), re.I):
            value = guard(lambda z=zone: round(int(read(z / "temp")) / 1000.0, 1))
            if value is not None:
                return value
    return None


def fans_rpm():
    """Deduplicated fan reader: prefers vendor hwmon drivers (e.g. `dell_smm`,
    `dell_ddv`, `thinkpad`, `applesmc`, `macsmc_hwmon`) before generic hwmon
    so dual-driver reporting never doubles fans."""
    named = {}
    for hwmon in sorted(Path("/sys/class/hwmon").glob("hwmon*")):
        name = guard(lambda h=hwmon: read(h / "name").strip())
        if name:
            named.setdefault(name, []).append(hwmon)
    for preferred in ("dell_smm", "dell_ddv", "thinkpad", "applesmc", "macsmc_hwmon"):
        if preferred in named:
            vals = []
            for hwmon in named[preferred]:
                for p in sorted(hwmon.glob("fan*_input")):
                    v = guard(lambda fp=p: int(read(fp)))
                    if v is not None:
                        vals.append(v)
            if vals:
                return vals
    vals = []
    for p in sorted(Path("/sys/class/hwmon").glob("hwmon*/fan*_input")):
        v = guard(lambda fp=p: int(read(fp)))
        if v is not None:
            vals.append(v)
    return vals


def battery():
    for supply in sorted(Path("/sys/class/power_supply").glob("*")):
        if guard(lambda s=supply: read(s / "type").strip()) != "Battery":
            continue
        if guard(lambda s=supply: read(s / "scope").strip()) == "Device":
            continue
        pct = guard(lambda s=supply: int(read(s / "capacity")))
        if pct is not None:
            status = clean(guard(lambda s=supply: read(s / "status"), "Unknown"), 24)
            power_uw = guard(lambda s=supply: int(read(s / "power_now")))
            if power_uw is not None:
                watts = round(abs(power_uw) / 1_000_000.0, 1)
            else:
                current_ua = guard(lambda s=supply: int(read(s / "current_now")))
                voltage_uv = guard(lambda s=supply: int(read(s / "voltage_now")))
                if current_ua is not None and voltage_uv is not None:
                    watts = round((abs(current_ua) * abs(voltage_uv)) / 1_000_000_000_000.0, 1)
                else:
                    watts = None
            return {"pct": max(0, min(100, pct)), "status": status, "watts": watts}
    return None


def power_profile():
    raw = guard(lambda: read("/sys/firmware/acpi/platform_profile").strip().lower())
    if raw in ("low-power", "quiet", "power-saver"):
        return "power-saver"
    if raw in ("balanced", "balanced-performance"):
        return "balanced"
    if raw == "performance":
        return "performance"
    try:
        out = subprocess.check_output(["powerprofilesctl", "get"], text=True, timeout=0.4).strip().lower()
        if out in ("power-saver", "balanced", "performance"):
            return out
    except Exception:
        pass
    return "balanced"


def audio_active():
    for status_file in Path("/proc/asound").glob("card*/pcm*/sub*/status"):
        txt = guard(lambda p=status_file: read(p, max_bytes=2048), "")
        if "state: RUNNING" in txt:
            return True
    return False


def collect_usage():
    usage_dir = HOME / ".local/state/omarchy/agents/usage"
    if not usage_dir.is_dir():
        return []
    entries = []
    for path in sorted(usage_dir.glob("*.json")):
        data = guard(lambda p=path: json.loads(read_regular(p, max_bytes=262144)))
        if not isinstance(data, dict):
            continue
        raw_id = clean(data.get("id") or path.stem, 30).lower()
        pid = "antigravity" if raw_id in ("agy", "antigravity") else ("claude" if raw_id == "claudeagent" else raw_id)
        tokens = int(num(data.get("todayTotalTokens")))
        prompts = int(num(data.get("todayPrompts")))
        limits = []
        for lim in data.get("limits") or []:
            pct = lim.get("percent")
            if isinstance(pct, (int, float)) and 0 <= pct < math.inf:
                limits.append({
                    "label": clean(lim.get("label"), 40),
                    "pct": round(min(100.0, pct * 100.0), 1),
                })
        if tokens > 0 or limits:
            entries.append({
                "id": pid,
                "name": PROVIDER_LABELS.get(pid, clean(data.get("name") or pid, 30).upper()),
                "today_tokens": tokens,
                "today_prompts": prompts,
                "limits": limits[:2],
            })
    order = ["antigravity", "claude", "codex", "gemini", "cursor", "opencode", "grok"]
    return sorted(entries, key=lambda e: (order.index(e["id"]) if e["id"] in order else 99, e["name"]))[:4]


class Machine:
    def __init__(self):
        self.cores = os.cpu_count() or 1
        self.model = guard(machine_model, "SYSTEM")
        self.cpu_prev = None
        self.proc_prev = None

    def cpu(self):
        f = [int(x) for x in read("/proc/stat").split("\n", 1)[0].split()[1:9]]
        now, prev = (sum(f), f[3] + f[4]), self.cpu_prev
        self.cpu_prev = now
        if not prev or now[0] <= prev[0]:
            return None
        return round(max(0.0, min(100.0, 100.0 * (1.0 - (now[1] - prev[1]) / (now[0] - prev[0])))), 1)

    def rates(self, procs, uptime):
        now, prev = time.monotonic(), self.proc_prev
        self.proc_prev = (now, uptime, {(pid, p["start"]): p["ticks"] for pid, p in procs.items()})
        if not prev:
            return False
        span = max(now - prev[0], 1e-3) * TICK
        for pid, p in procs.items():
            before = prev[2].get((pid, p["start"]))
            if before is None:
                before = 0 if p["start"] / TICK >= prev[1] else p["ticks"]
            p["cpu"] = max(0.0, (p["ticks"] - before) * 100.0 / span)
        return True

    def snapshot(self, procs, measured):
        mem = guard(meminfo, {})
        mem_total = mem.get("MemTotal") or 0
        mem_avail = mem.get("MemAvailable") or 0
        mem_used = max(0, mem_total - mem_avail) if mem_total else 0

        groups = {}
        for p in procs.values():
            g = groups.setdefault(clean(p["comm"], 36), [0.0, 0])
            g[0] += p["cpu"]
            g[1] += p["rss"]
        top_order = sorted(groups.items(), key=lambda g: (-g[1][0], -g[1][1]) if measured else (-g[1][1], g[0]))

        return {
            "model": self.model,
            "cpu_pct": guard(self.cpu),
            "cores": self.cores,
            "load": guard(lambda: [float(x) for x in read("/proc/loadavg").split()[:3]], []),
            "temp_c": guard(temperature),
            "fans_rpm": guard(fans_rpm, []),
            "mem_used": mem_used,
            "mem_total": mem_total,
            "battery": guard(battery),
            "power_profile": guard(power_profile, "balanced"),
            "audio_active": guard(audio_active, False),
            "top": [{"name": n, "cpu_pct": round(c, 1), "rss": r} for n, (c, r) in top_order[:4]],
        }


class Collector:
    def __init__(self):
        self.machine = Machine()
        self.host = guard(lambda: clean(os.uname().nodename, 40), "SYSTEM")
        self.model = self.machine.model

    def snapshot(self):
        uptime = guard(lambda: float(read("/proc/uptime").split()[0]), 0.0)
        procs = guard(scan_processes, {})
        measured = guard(lambda: self.machine.rates(procs, uptime), False)
        return {
            "schema": 1,
            "ts": int(time.time() * 1000),
            "host": self.host,
            "model": self.model,
            "uptime_s": int(uptime),
            "machine": guard(lambda: self.machine.snapshot(procs, measured)),
            "agents": guard(lambda: collect_agents(procs, uptime), []),
            "usage": guard(collect_usage, []),
        }


def emit(snapshot):
    data = (json.dumps(snapshot, separators=(",", ":"), allow_nan=False) + "\n").encode()
    while data:
        data = data[os.write(1, data):]


def pause(seconds, parent, watcher):
    end = time.monotonic() + seconds
    while True:
        left = end - time.monotonic()
        if watcher.poll(max(0, min(left, 0.5)) * 1000) or os.getppid() != parent:
            return False
        if left <= 0.5:
            return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="print one snapshot and exit")
    parser.add_argument("--interval", type=float, default=2.0, metavar="N", help="seconds between snapshots")
    args = parser.parse_args()
    parent = os.getppid()
    try:
        collector = Collector()
        watcher = select.poll()
        watcher.register(1, 0)
        while True:
            began = time.monotonic()
            emit(collector.snapshot())
            if args.once:
                break
            spare = max(0.2, args.interval - (time.monotonic() - began))
            if not pause(spare, parent, watcher):
                break
    except (OSError, KeyboardInterrupt):
        pass


if __name__ == "__main__":
    sys.exit(main())
