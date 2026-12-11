"""Nyxora - single proxy checker."""
import time

import requests


def check_proxy(proto, proxy, url, timeout):
    """Return {'proto','proxy','ms'} if the proxy works, else None."""
    scheme = "socks5h" if proto == "socks5" else proto
    addr = f"{scheme}://{proxy}"
    proxies = {"http": addr, "https": addr}
    start = time.time()
    try:
        r = requests.get(url, proxies=proxies, timeout=timeout,
                         headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code == 200:
            return {"proto": proto, "proxy": proxy,
                    "ms": int((time.time() - start) * 1000)}
    except Exception:
        pass
    return None
