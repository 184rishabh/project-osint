import csv
import json
import sys
import time
import functools
from dataclasses import dataclass, asdict, field
from datetime import datetime
from pathlib import Path

from colorama import Fore, Style, init
from ddgs import DDGS
from ddgs.exceptions import DDGSException, RatelimitException, TimeoutException

init(autoreset=True)

# ==========================================================
# CONFIGURATION
# ==========================================================

RESULTS_CHOICES = {"1": 5, "2": 10, "3": 20, "4": 50}
DEFAULT_MAX_RESULTS = 5
INTER_QUERY_DELAY = 1.5
MAX_RETRIES = 3
RETRY_BASE_DELAY = 4.0
SAVE_DIR = Path("scraped_data")

# ==========================================================
# PRINTER (INLINE)
# ==========================================================

def _print_colored(msg, color, prefix, end="\n"):
    print(f"{color}{prefix}{Style.RESET_ALL} {msg}", end=end)

def info(msg): _print_colored(msg, Fore.LIGHTBLUE_EX, "[*]")
def success(msg): _print_colored(msg, Fore.LIGHTGREEN_EX, "[+]")
def warning(msg): _print_colored(msg, Fore.LIGHTYELLOW_EX, "[-]")
def error(msg): _print_colored(msg, Fore.LIGHTRED_EX, "[!]")
def debug(msg):
    if "--debug" in sys.argv:
        _print_colored(msg, Fore.LIGHTMAGENTA_EX, "[>]")

def section(title):
    total = 60
    left = "─── "
    fill = total - len(left) - len(title)
    right = " " + "─" * max(fill, 3)
    info(left + title + right)

def noprefix(msg=""): print(msg)

def user_input(prompt):
    _print_colored(prompt, Fore.LIGHTBLUE_EX, "[?]", end="")
    return input()

# ==========================================================
# TIMER DECORATOR
# ==========================================================

def timer(require_input=True):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            result = func(*args, **kwargs)
            elapsed = time.perf_counter() - start
            info(f"Completed in {elapsed:.4f} seconds.")
            if require_input:
                user_input("Press Enter to continue...")
            return result
        return wrapper
    return decorator

# ==========================================================
# DATA MODEL
# ==========================================================

@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str = field(default="")
    label: str = field(default="")

# ==========================================================
# DORK DEFINITIONS
# ==========================================================

PERSON_DORKS = [
    ("General mention", '"{name}"'),
    ("LinkedIn", '"{name}" site:linkedin.com'),
    ("Twitter/X", '"{name}" (site:twitter.com OR site:x.com)'),
    ("Facebook", '"{name}" site:facebook.com'),
    ("Instagram", '"{name}" site:instagram.com'),
    ("GitHub", '"{name}" site:github.com'),
    ("YouTube", '"{name}" site:youtube.com'),
    ("News", '"{name}" (news OR article OR interview)'),
    ("Public records", '"{name}" (court OR record OR lawsuit)'),
    ("Images", '"{name}" photos OR pictures'),
]

EMAIL_DORKS = [
    ("Direct mention", '"{email}"'),
    ("Paste sites", '"{email}" (site:pastebin.com OR site:ghostbin.com)'),
    ("GitHub", '"{email}" site:github.com'),
    ("LinkedIn", '"{email}" site:linkedin.com'),
    ("Forum", '"{email}" (forum OR thread OR post)'),
    ("Same domain users", '"@{domain}" email'),
    ("Data breach", '"{email}" (breach OR leaked OR dump)'),
]

DOMAIN_DORKS = [
    ("All pages", "site:{domain}"),
    ("Subdomains", "site:*.{domain}"),
    ("PDF files", "site:{domain} filetype:pdf"),
    ("Office docs", "site:{domain} (filetype:doc OR filetype:xls OR filetype:ppt)"),
    ("Config files", "site:{domain} filetype:env OR filetype:conf"),
    ("Admin panels", "site:{domain} inurl:admin"),
    ("Login pages", "site:{domain} inurl:login"),
    ("API endpoints", "site:{domain} inurl:api"),
    ("Emails", '"@{domain}"'),
    ("Mentions elsewhere", '"{domain}" -site:{domain}'),
]

USERNAME_DORKS = [
    ("General mention", '"{username}"'),
    ("GitHub", 'site:github.com "{username}"'),
    ("Reddit", 'site:reddit.com "{username}"'),
    ("Twitter/X", '(site:twitter.com OR site:x.com) "{username}"'),
    ("Instagram", 'site:instagram.com "{username}"'),
    ("LinkedIn", 'site:linkedin.com "{username}"'),
    ("HackerNews", 'site:news.ycombinator.com "{username}"'),
    ("TikTok", 'site:tiktok.com "{username}"'),
    ("Twitch", 'site:twitch.tv "{username}"'),
    ("YouTube", 'site:youtube.com "{username}"'),
]

PHONE_DORKS = [
    ("Direct mention", '"{phone}"'),
    ("Owner lookup", '"{phone}" (owner OR name OR who)'),
    ("TrueCaller", '"{phone}" site:truecaller.com'),
    ("Social", '"{phone}" (site:linkedin.com OR site:facebook.com)'),
    ("Business listing", '"{phone}" (company OR office OR ltd)'),
    ("Directory", '"{phone}" (directory OR whitepages)'),
    ("Address links", '"{phone}" (address OR location)'),
]

MODES = {
    "1": ("General", []),
    "2": ("Person", PERSON_DORKS),
    "3": ("Email", EMAIL_DORKS),
    "4": ("Domain", DOMAIN_DORKS),
    "5": ("Username", USERNAME_DORKS),
    "6": ("Phone", PHONE_DORKS),
    "7": ("Custom Dork", []),
}

# ==========================================================
# SEARCH ENGINE
# ==========================================================

def fetch_results(query, max_results, label=""):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            with DDGS() as ddgs:
                raw = ddgs.text(query, max_results=max_results) or []

            return [
                SearchResult(
                    title=r.get("title", "").strip(),
                    url=r.get("href", "").strip(),
                    snippet=r.get("body", "").strip(),
                    label=label,
                )
                for r in raw if r.get("href")
            ]

        except RatelimitException:
            delay = RETRY_BASE_DELAY * (2 ** (attempt - 1))
            warning(f"Rate limited. Waiting {delay}s...")
            time.sleep(delay)

        except TimeoutException:
            warning("Timeout. Retrying...")
            time.sleep(RETRY_BASE_DELAY)

        except DDGSException as e:
            error(f"Search error: {e}")
            return []

    error("All retries failed.")
    return []

# ==========================================================
# SAVE RESULTS
# ==========================================================

def save_results(results, mode, target, fmt):
    SAVE_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = SAVE_DIR / f"{mode}_{target}_{timestamp}.{fmt}"

    if fmt == "txt":
        with open(filename, "w", encoding="utf-8") as f:
            for r in results:
                f.write(f"[{r.label}]\n{r.title}\n{r.url}\n{r.snippet}\n\n")

    elif fmt == "csv":
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Label", "Title", "URL", "Snippet"])
            for r in results:
                writer.writerow([r.label, r.title, r.url, r.snippet])

    elif fmt == "json":
        with open(filename, "w", encoding="utf-8") as f:
            json.dump([asdict(r) for r in results], f, indent=2)

    success(f"Saved to {filename}")

# ==========================================================
# MAIN CLI
# ==========================================================

@timer(require_input=True)
def main():
    section("OSINT CLI Search Tool")

    for key, (name, dorks) in MODES.items():
        hint = f"({len(dorks)} queries)" if dorks else "(free-form)"
        noprefix(f"{key}. {name} {hint}")

    mode = user_input("Select mode [1-7]: ").strip()

    if mode not in MODES:
        error("Invalid mode.")
        return

    mode_name, dorks = MODES[mode]
    max_results = RESULTS_CHOICES.get(
        user_input("Results per query (1:5 2:10 3:20 4:50): ").strip(),
        DEFAULT_MAX_RESULTS,
    )

    results = []

    if mode == "1":
        query = user_input("Enter search query: ").strip()
        results = fetch_results(query, max_results, "General")

    elif mode == "7":
        template = user_input("Enter dork template (use {target}): ").strip()
        target = user_input("Enter target value: ").strip()
        query = template.format(target=target)
        results = fetch_results(query, max_results, "Custom")

    else:
        key_name = mode_name.lower()
        target = user_input(f"Enter {key_name}: ").strip()

        extra = {}
        if mode == "3" and "@" in target:
            extra["domain"] = target.split("@")[1]

        for label, template in dorks:
            query = template.format(**{key_name: target}, **extra)
            debug(f"Query: {query}")
            results.extend(fetch_results(query, max_results, label))
            time.sleep(INTER_QUERY_DELAY)

    if not results:
        warning("No results found.")
        return

    section("Results")

    seen = set()
    unique = []

    for r in results:
        if r.url not in seen:
            seen.add(r.url)
            unique.append(r)
            success(r.title)
            noprefix(f"    {r.url}")
            if r.snippet:
                noprefix(f"    {r.snippet[:200]}")
            noprefix()

    info(f"Total unique results: {len(unique)}")

    if user_input("Save results? (y/N): ").lower() in ("y", "yes"):
        fmt = user_input("Format (txt/csv/json): ").lower() or "txt"
        save_results(unique, mode_name, "target", fmt)

# ==========================================================
# RUN
# ==========================================================

if __name__ == "__main__":
    main()