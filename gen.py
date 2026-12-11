"""Nyxora - proxy generator (scrapes public proxy sources)."""
import concurrent.futures as cf
import re

import requests

SOURCES = {
    "http": [
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt",
        "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt",
        "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt",
        "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all",
    ],
    "socks4": [
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks4.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks4.txt",
        "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks4.txt",
        "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks4&timeout=10000&country=all",
    ],
    "socks5": [
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt",
        "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/socks5.txt",
        "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks5&timeout=10000&country=all",
    ],
}

PROXY_RE = re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3}):(\d{2,5})\b")


def parse(text):
    """Extract valid-looking ip:port pairs from any text."""
    out = set()
    for ip, port in PROXY_RE.findall(text):
        if all(0 <= int(o) <= 255 for o in ip.split(".")) and 1 <= int(port) <= 65535:
            out.add(f"{ip}:{port}")
    return out


def _fetch(url, timeout):
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent": "Mozilla/5.0"})
        return url, parse(r.text), None
    except Exception as e:
        return url, set(), type(e).__name__


def generate(proto, log=None, timeout=15):
    """Scrape every source for `proto`. Returns a set of ip:port strings."""
    found = set()
    urls = SOURCES[proto]
    with cf.ThreadPoolExecutor(max_workers=len(urls)) as ex:
        for url, hits, err in ex.map(lambda u: _fetch(u, timeout), urls):
            found |= hits
            if log:
                host = url.split("/")[2]
                log(proto, host, len(hits), err)
    return found
