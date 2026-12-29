# Synthetic domain and IP EDL

A public mock external dynamic list (EDL) for scale testing: about 2,000,000 rows, half domain names and half single IPv4 addresses, shuffled together. No CIDRs, ranges, wildcards, or comment lines.

Files are served from the root of this repository's GitHub Pages site:

| File | Rows |
| --- | --- |
| `edl.txt` | 2,010,000 (full list) |
| `edl-chunk-1.txt` to `edl-chunk-5.txt` | 402,000 each |

The five chunks don't overlap, and together they contain exactly the rows in `edl.txt`. Each chunk takes every fifth row of the full list, so stable rows never move between chunks.

This is **not** threat intelligence. Every entry comes from reserved or private space:

- Domains (RFC 2606): under `example.com`, `example.net`, `example.org`, `.example`, `.test`, `.invalid`
- IPs: `10.0.0.0/8` (RFC 1918), `198.18.0.0/15` (RFC 2544), `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24` (RFC 5737)

The list includes private addresses, so don't attach it to a production tenant.

## Churn

The list has 2,000,000 stable rows plus 10,000 rows that alternate between two sets every 3 hours. Each change removes 10,000 rows and adds 10,000 in the full list, or 2,000 of each per chunk. Output is deterministic within a 3-hour bucket.

GitHub Actions rebuilds and publishes the files every 3 hours, on push to `main`, and on manual dispatch. The lists are not committed.

```bash
gh workflow run deploy-pages.yml
```

## Local

Python 3.12, standard library only.

```bash
python generate.py --out-dir _site
python generate.py --count 1000 --churn 10 --out-dir _site
python -m unittest discover -s tests -v
```
