"""Nyxora - core engine: generates proxies, checks them, manages results."""
import concurrent.futures as cf
import os
import random
import sys
import threading
import time

import checker
import gen

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")

DEFAULT_SETTINGS = {
    "threads": 200,
    "timeout": 6.0,
    "test_url": "http://httpbin.org/ip",
    "max_per_type": 0,        # 0 = no limit
    "prefix_proto": True,     # save as proto://ip:port
}


class Engine:
    def __init__(self, settings=None, ui=None):
        self.settings = dict(DEFAULT_SETTINGS)
        if settings:
            self.settings.update(settings)
        self.ui = ui
        self.stop = threading.Event()
        self.lock = threading.Lock()

    # ---------- generation ----------
    def generate(self, protos):
        result = {}
        for proto in protos:
            if self.ui:
                self.ui.info(f"Generating {proto.upper()} proxies...")
            result[proto] = gen.generate(proto, log=self.ui.source_log if self.ui else None)
        return result

    # ---------- checking ----------
    def check(self, pool):
        """pool = {proto: set/list of ip:port}. Returns (working list, stats)."""
        jobs = []
        cap = self.settings["max_per_type"]
        for proto, items in pool.items():
            items = sorted(items)
            if cap:
                items = random.sample(items, min(cap, len(items)))
            jobs += [(proto, p) for p in items]
        total = len(jobs)
        if not total:
            return [], {"total": 0, "checked": 0, "working": 0, "secs": 0}

        self.stop.clear()
        good, checked = [], 0
        start = time.time()
        s = self.settings

        def work(proto, proxy):
            if self.stop.is_set():
                return None
            return checker.check_proxy(proto, proxy, s["test_url"], s["timeout"])

        ex = cf.ThreadPoolExecutor(max_workers=s["threads"])
        try:
            futs = [ex.submit(work, p, x) for p, x in jobs]
            for fut in cf.as_completed(futs):
                res = fut.result()
                with self.lock:
                    checked += 1
                    if res:
                        good.append(res)
                if self.ui:
                    self.ui.progress(checked, total, len(good), time.time() - start)
        except KeyboardInterrupt:
            self.stop.set()
            ex.shutdown(wait=False, cancel_futures=True)
            if self.ui:
                self.ui.warn("Stopped by user. Saving what was found...")
        else:
            ex.shutdown()

        good.sort(key=lambda g: g["ms"])
        stats = {"total": total, "checked": checked, "working": len(good),
                 "secs": time.time() - start}
        return good, stats

    # ---------- saving ----------
    def save(self, good):
        """Write only working proxies to output/valid_<random>.txt."""
        if not good:
            return None
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        while True:
            path = os.path.join(OUTPUT_DIR, f"valid_{random.randint(100000, 999999)}.txt")
            if not os.path.exists(path):
                break
        lines = [f"{g['proto']}://{g['proxy']}" if self.settings["prefix_proto"]
                 else g["proxy"] for g in good]
        with open(path, "w") as f:
            f.write("\n".join(lines) + "\n")
        return path

    # ---------- full flows ----------
    def run(self, protos):
        pool = self.generate(protos)
        total = sum(len(v) for v in pool.values())
        if self.ui:
            self.ui.info(f"Scraped {total} unique proxies. Starting check...")
        return self._finish(pool)

    def run_file(self, path, proto):
        with open(path, errors="ignore") as f:
            items = gen.parse(f.read())
        if self.ui:
            self.ui.info(f"Loaded {len(items)} proxies from file.")
        return self._finish({proto: items})

    def _finish(self, pool):
        good, stats = self.check(pool)
        path = self.save(good)
        return good, stats, path

    @staticmethod
    def list_outputs():
        if not os.path.isdir(OUTPUT_DIR):
            return []
        files = [f for f in os.listdir(OUTPUT_DIR) if f.startswith("valid_")]
        rows = []
        for f in sorted(files):
            p = os.path.join(OUTPUT_DIR, f)
            with open(p) as fh:
                n = sum(1 for line in fh if line.strip())
            rows.append((f, n))
        return rows
