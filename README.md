# Nyxora Proxy Gen Checker

A fast, menu-driven proxy generator and checker for the terminal.
It scrapes public proxy lists, tests every proxy in parallel, and saves **only the working ones**.

Supports **HTTP, SOCKS4 and SOCKS5**. Works on Linux, Windows and Termux (Android).

---

## Features

- Scrapes proxies from multiple public sources (GitHub lists + ProxyScrape)
- Multi-threaded checking (up to 1000 threads)
- Live progress bar with speed and ETA
- Results sorted by response time (fastest first)
- Check your own proxy list from a file
- Adjustable threads, timeout, test URL and per-type limit
- Ctrl+C safe: stopping mid-run still saves what was found
- Clean output: only working proxies, one file per run

---

## Project Structure

```
nyxora/
├── main.py              # Entry point
├── handler.py           # Menu, UI, progress bar, settings screen
├── maincheckergen.py    # Core engine: generate -> check -> save
├── gen.py               # Scrapes proxy sources
├── checker.py           # Tests a single proxy
├── requirements.txt     # Dependencies
├── run.sh               # Styled launcher (installs deps + starts)
└── output/              # Working proxies: valid_<random>.txt
```

---

## How It Works

1. **Generate** (`gen.py`): downloads proxy lists from several public sources at the same time, extracts every `ip:port`, validates the format and removes duplicates.
2. **Check** (`checker.py` + `maincheckergen.py`): every proxy is used to open the test URL (default `http://httpbin.org/ip`). If it replies with status 200 within the timeout, it is marked working and its response time is recorded.
3. **Save** (`maincheckergen.py`): working proxies are sorted by speed and written to `output/valid_<random number>.txt`. Dead proxies are discarded.

All checks run in a thread pool, so thousands of proxies can be tested in a few minutes.

---

## Installation

**Requirements:** Python 3.9+

### Quick start (Linux / Termux)

```bash
unzip nyxora-proxy-gen-checker.zip
cd nyxora
chmod +x run.sh
./run.sh
```

`run.sh` installs the dependencies automatically and launches the menu.

### Manual

```bash
pip install -r requirements.txt
python3 main.py
```

### Termux

```bash
pkg update && pkg install python
./run.sh
```

---

## Menu

| Option | Action |
|--------|--------|
| 1 | Generate and check all types (HTTP + SOCKS4 + SOCKS5) |
| 2 | Generate and check HTTP only |
| 3 | Generate and check SOCKS4 only |
| 4 | Generate and check SOCKS5 only |
| 5 | Check proxies from your own file |
| 6 | Settings |
| 7 | View output files |
| 0 | Exit |

### Settings

| Setting | Default | Meaning |
|---------|---------|---------|
| Threads | 200 | How many proxies are checked at once |
| Timeout | 6 sec | Max wait time per proxy |
| Test URL | `http://httpbin.org/ip` | URL used to test each proxy |
| Max per type | unlimited | Limit proxies checked per type (random sample) |
| Save protocol prefix | ON | Save as `http://ip:port` instead of `ip:port` |

Settings last for the current session and reset when you restart.

---

## Using Your Own List (Option 5)

Create a text file with one proxy per line:

```
192.168.1.10:8080
45.67.89.12:3128
```

Choose option 5, enter the file path, then pick the protocol (`http`, `socks4` or `socks5`).

---

## Output

Each run creates a new file in `output/`:

```
output/valid_482913.txt
```

Content (with prefix ON):

```
http://45.67.89.12:3128
socks5://91.23.44.10:1080
```

Fastest proxies are at the top.

---

## Tips

- Free public proxies die quickly, so use the output soon after generating it.
- Low working rate? Increase the timeout to 10 to 15 seconds.
- Slow device or weak internet? Lower threads to 50 to 100.
- Crashes or freezes on Termux? Try 100 threads.
- SOCKS needs `PySocks`, which is installed through `requirements.txt`.

---

## Disclaimer

Nyxora only tests proxies that are publicly listed. Use it responsibly and follow the laws and the terms of service of any site or service you use proxies with. The author is not responsible for misuse.

---

Made by **Nyxora**
