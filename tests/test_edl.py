from __future__ import annotations

import ipaddress
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from generate import (  # noqa: E402
    DEFAULT_CHURN,
    DEFAULT_COUNT,
    DEFAULT_SEED,
    generate_entries,
    split_chunks,
)

ALLOWED_NETWORKS = [
    ipaddress.IPv4Network(cidr)
    for cidr in ("10.0.0.0/8", "198.18.0.0/15", "192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")
]
RESERVED_DOMAIN = re.compile(
    r"^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+(example\.(com|net|org)|example|test|invalid)$"
)


def is_ip(entry: str) -> bool:
    return re.fullmatch(r"[\d.]+", entry) is not None


class EdlTests(unittest.TestCase):
    def test_entries_are_reserved_domains_or_single_ips(self) -> None:
        entries = generate_entries(count=20_000, churn=100, seed=1, bucket=0)
        ips = [entry for entry in entries if is_ip(entry)]
        domains = [entry for entry in entries if not is_ip(entry)]

        self.assertAlmostEqual(len(ips) / len(entries), 0.5, delta=0.01)
        for ip in ips:
            address = ipaddress.IPv4Address(ip)
            self.assertTrue(any(address in network for network in ALLOWED_NETWORKS), ip)
        for domain in domains:
            self.assertRegex(domain, RESERVED_DOMAIN)

    def test_full_size_list_is_unique_and_churns(self) -> None:
        first, second = (
            generate_entries(DEFAULT_COUNT, DEFAULT_CHURN, DEFAULT_SEED, bucket) for bucket in (0, 1)
        )

        self.assertEqual(len(first), DEFAULT_COUNT + DEFAULT_CHURN)
        self.assertEqual(len(set(first)), len(first))
        self.assertEqual(len(set(second)), len(second))
        self.assertEqual(len(set(first) - set(second)), DEFAULT_CHURN)
        self.assertEqual(len(set(second) - set(first)), DEFAULT_CHURN)

    def test_chunks_partition_the_list_and_share_churn(self) -> None:
        first, second = (generate_entries(count=1000, churn=50, seed=1, bucket=bucket) for bucket in (0, 1))
        first_chunks, second_chunks = split_chunks(first, 5), split_chunks(second, 5)

        self.assertEqual([len(chunk) for chunk in first_chunks], [210] * 5)
        self.assertEqual(sorted(sum(first_chunks, [])), sorted(first))
        for before, after in zip(first_chunks, second_chunks):
            self.assertEqual(len(set(before) - set(after)), 10)

    def test_same_bucket_is_deterministic(self) -> None:
        self.assertEqual(generate_entries(500, 20, 1, 4), generate_entries(500, 20, 1, 4))


if __name__ == "__main__":
    unittest.main()
