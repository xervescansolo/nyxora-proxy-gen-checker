"""Nyxora - UI + menu handler."""
import os
import shutil
import sys

from maincheckergen import Engine, DEFAULT_SETTINGS

# ---------- colors ----------
R = "\033[0m"
B = "\033[1m"
DIM = "\033[2m"
P = "\033[38;5;135m"   # purple
C = "\033[38;5;51m"    # cyan
G = "\033[38;5;83m"    # green
Y = "\033[38;5;220m"   # yellow
RED = "\033[38;5;203m"
W = "\033[38;5;255m"

BANNER = r"""
 _   _                                 
| \ | |_   ___  _____  _ __ __ _ 
|  \| | | | \ \/ / _ \| '__/ _` |
| |\  | |_| |>  < (_) | | | (_| |
|_| \_|\__, /_/\_\___/|_|  \__,_|
       |___/   PROXY GEN CHECKER
"""


class UI:
    """Console helpers the engine calls back into."""

    def info(self, msg):
        print(f" {C}[*]{R} {msg}")

    def ok(self, msg):
        print(f" {G}[+]{R} {msg}")

    def warn(self, msg):
        print(f"\n {Y}[!]{R} {msg}")

    def err(self, msg):
        print(f" {RED}[-]{R} {msg}")

    def source_log(self, proto, host, count, err):
        if err:
            self.err(f"{proto:<6} {host:<32} {RED}{err}{R}")
        else:
            self.ok(f"{proto:<6} {host:<32} {W}{count}{R}")

    def progress(self, done, total, good, secs):
        width = 28
        frac = done / total
        filled = int(width * frac)
        bar = f"{P}{'█' * filled}{DIM}{'░' * (width - filled)}{R}"
        cps = done / secs if secs else 0
        eta = int((total - done) / cps) if cps else 0
        sys.stdout.write(
            f"\r {bar} {W}{frac * 100:5.1f}%{R}  {done}/{total}  "
            f"{G}live:{good}{R}  {DIM}{cps:.0f}/s ETA {eta}s{R}   "
        )
        sys.stdout.flush()


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def banner():
    clear()
    print(f"{P}{B}{BANNER}{R}")
    cols = shutil.get_terminal_size((60, 20)).columns
    print(f"{DIM}{'─' * min(cols, 46)}{R}")


def ask(prompt, default=None):
    d = f" {DIM}[{default}]{R}" if default is not None else ""
    try:
        val = input(f" {P}›{R} {prompt}{d}: ").strip()
    except EOFError:
        return "0"
    return val if val else (str(default) if default is not None else "")


def pause():
    try:
        input(f"\n {DIM}Press Enter to continue...{R}")
    except EOFError:
        pass


def menu():
    banner()
    items = [
        ("1", "Generate & Check  (ALL types)"),
        ("2", "Generate & Check  (HTTP)"),
        ("3", "Generate & Check  (SOCKS4)"),
        ("4", "Generate & Check  (SOCKS5)"),
        ("5", "Check proxies from a file"),
        ("6", "Settings"),
        ("7", "View output files"),
        ("0", "Exit"),
    ]
    for k, v in items:
        print(f"  {P}[{k}]{R} {W}{v}{R}")
    print()
    return ask("Choose")


def show_results(good, stats, path):
    print("\n")
    print(f" {DIM}{'─' * 46}{R}")
    print(f" {C}Checked :{R} {stats['checked']}/{stats['total']}")
    print(f" {G}Working :{R} {stats['working']}")
    print(f" {Y}Time    :{R} {stats['secs']:.1f}s")
    if good:
        print(f"\n {B}Fastest:{R}")
        for g in good[:5]:
            print(f"   {G}{g['proto']}://{g['proxy']}{R}  {DIM}{g['ms']}ms{R}")
        print(f"\n {G}[✔] Saved ->{R} output/{os.path.basename(path)}")
    else:
        print(f"\n {RED}No working proxies found. Try a higher timeout.{R}")


def run_generate(engine, protos):
    banner()
    try:
        good, stats, path = engine.run(protos)
    except KeyboardInterrupt:
        print("\n cancelled.")
        return
    show_results(good, stats, path)
    pause()


def run_file(engine):
    banner()
    path = ask("Path to proxy list file")
    if not path or not os.path.isfile(path):
        print(f" {RED}File not found.{R}")
        pause()
        return
    proto = ask("Protocol (http/socks4/socks5)", "http").lower()
    if proto not in ("http", "socks4", "socks5"):
        print(f" {RED}Invalid protocol.{R}")
        pause()
        return
    good, stats, out = engine.run_file(path, proto)
    show_results(good, stats, out)
    pause()


def settings_menu(engine):
    s = engine.settings
    while True:
        banner()
        print(f" {B}Settings{R}\n")
        print(f"  {P}[1]{R} Threads        {Y}{s['threads']}{R}")
        print(f"  {P}[2]{R} Timeout (sec)  {Y}{s['timeout']}{R}")
        print(f"  {P}[3]{R} Test URL       {Y}{s['test_url']}{R}")
        print(f"  {P}[4]{R} Max per type   {Y}{s['max_per_type'] or 'unlimited'}{R}")
        print(f"  {P}[5]{R} Save protocol prefix  {Y}{'ON' if s['prefix_proto'] else 'OFF'}{R}")
        print(f"  {P}[6]{R} Reset to defaults")
        print(f"  {P}[0]{R} Back\n")
        c = ask("Choose")
        try:
            if c == "1":
                s["threads"] = max(1, min(1000, int(ask("Threads (1-1000)", s["threads"]))))
            elif c == "2":
                s["timeout"] = max(1.0, float(ask("Timeout seconds", s["timeout"])))
            elif c == "3":
                s["test_url"] = ask("Test URL", s["test_url"])
            elif c == "4":
                s["max_per_type"] = max(0, int(ask("Max per type (0 = unlimited)", s["max_per_type"])))
            elif c == "5":
                s["prefix_proto"] = not s["prefix_proto"]
            elif c == "6":
                s.update(DEFAULT_SETTINGS)
            elif c == "0":
                return
        except ValueError:
            print(f" {RED}Invalid number.{R}")
            pause()


def view_outputs():
    banner()
    rows = Engine.list_outputs()
    if not rows:
        print(f" {DIM}output/ is empty. Run a check first.{R}")
    else:
        print(f" {B}output/{R}\n")
        for name, n in rows:
            print(f"  {G}•{R} {name}  {DIM}({n} proxies){R}")
    pause()


def start():
    ui = UI()
    engine = Engine(ui=ui)
    while True:
        c = menu()
        if c == "1":
            run_generate(engine, ["http", "socks4", "socks5"])
        elif c == "2":
            run_generate(engine, ["http"])
        elif c == "3":
            run_generate(engine, ["socks4"])
        elif c == "4":
            run_generate(engine, ["socks5"])
        elif c == "5":
            run_file(engine)
        elif c == "6":
            settings_menu(engine)
        elif c == "7":
            view_outputs()
        elif c == "0":
            print(f"\n {P}Bye from Nyxora.{R}\n")
            break
