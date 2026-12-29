#!/usr/bin/env python3
"""Deterministic synthetic EDL of domain names and single IPv4 addresses."""

from __future__ import annotations

import argparse
import random
import time
from pathlib import Path

DEFAULT_COUNT = 2_000_000
DEFAULT_CHURN = 10_000
DEFAULT_CHUNKS = 5
DEFAULT_SEED = 20261229
BUCKET_SECONDS = 10_800

SUFFIXES = ("example.com", "example.net", "example.org", "example", "test", "invalid")
HOSTS = ("", "www.", "cdn.", "api.", "login.", "mail.", "static.", "app.")
ADJECTIVES = (
    "amber", "ancient", "bold", "brave", "bright", "broken", "calm", "clever",
    "cosmic", "crimson", "daring", "dusty", "eager", "electric", "faded", "frozen",
    "gentle", "golden", "hidden", "hollow", "icy", "jolly", "lively", "lone",
    "lucky", "mellow", "misty", "noble", "pale", "quick", "quiet", "rapid",
    "rusty", "silent", "silver", "stormy", "sunny", "velvet", "wild", "young",
)
NOUNS = (
    "anchor", "badger", "beacon", "canyon", "cedar", "comet", "coral", "crane",
    "desert", "ember", "falcon", "forest", "garden", "glacier", "harbor", "heron",
    "lagoon", "jungle", "kettle", "lantern", "maple", "meadow", "meteor", "mirror",
    "nebula", "ocean", "orchard", "otter", "pebble", "pepper", "planet", "prairie",
    "raven", "river", "saddle", "summit", "thunder", "tiger", "valley", "willow",
)

# (first address, number of addresses)
IPV4_BLOCKS = (
    (0xC0000201, 254),  # 192.0.2.0/24
    (0xC6336401, 254),  # 198.51.100.0/24
    (0xCB007101, 254),  # 203.0.113.0/24
    (0xC6120001, 131_070),  # 198.18.0.0/15
    (0x0A000001, 16_777_214),  # 10.0.0.0/8
)


def make_domain(k: int) -> str:
    k, suffix = divmod(k, len(SUFFIXES))
    k, host = divmod(k, len(HOSTS))
    k, adjective = divmod(k, len(ADJECTIVES))
    number, noun = divmod(k, len(NOUNS))
    return f"{HOSTS[host]}{ADJECTIVES[adjective]}-{NOUNS[noun]}-{number + 1}.{SUFFIXES[suffix]}"


def make_ip(k: int) -> str:
    for start, size in IPV4_BLOCKS:
        if k < size:
            n = start + k
            return f"{n >> 24}.{(n >> 16) & 0xFF}.{(n >> 8) & 0xFF}.{n & 0xFF}"
        k -= size
    raise ValueError("IPv4 address space exhausted")


def generate_entries(count: int, churn: int, seed: int, bucket: int) -> list[str]:
    """Return `count` stable entries plus the `churn` entries active in this bucket."""
    if count < 0 or churn < 0:
        raise ValueError("count and churn must be >= 0")
    total = count + 2 * churn
    entries = [make_ip(i // 2) if i % 2 else make_domain(i // 2) for i in range(total)]
    random.Random(seed).shuffle(entries)
    start = count + (bucket % 2) * churn
    return entries[:count] + entries[start : start + churn]


def split_chunks(entries: list[str], chunks: int) -> list[list[str]]:
    """Deal rows out in turn, so stable rows keep their chunk and churn is spread evenly."""
    return [entries[i::chunks] for i in range(chunks)]


def write_edl(path: Path, entries: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.writelines(f"{entry}\n" for entry in entries)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT)
    parser.add_argument("--churn", type=int, default=DEFAULT_CHURN)
    parser.add_argument("--chunks", type=int, default=DEFAULT_CHUNKS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--epoch", type=int, default=None)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    epoch = int(time.time()) if args.epoch is None else args.epoch
    entries = generate_entries(args.count, args.churn, args.seed, epoch // BUCKET_SECONDS)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_edl(args.out_dir / "edl.txt", entries)
    for number, chunk in enumerate(split_chunks(entries, args.chunks), start=1):
        write_edl(args.out_dir / f"edl-chunk-{number}.txt", chunk)


if __name__ == "__main__":
    main()
