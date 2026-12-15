"""Install the official NYSED booklets locally for the ELA grading task."""

import hashlib
import subprocess
from pathlib import Path

BOOKLETS = [
    ("2025-06", "625/reela-62025-exam.pdf", "76549d9182cf9c270de55224604ef29f56f535d4da8e60140c808b92c2a4956c", ("001", "002")),
    ("2025-08", "825/reela-82025-exam.pdf", "43c1772914425e5c35ca0a0a83d054a5a804935456986804e21657f6456e9204", ("003", "004")),
    ("2026-01", "126/reela-12026-exam.pdf", "4d0f2278b4c7eff38fa96ea39b453b43288b313c21d2aa7fa42fbde687e8f2fa", ("005",)),
    ("2024-06", "624/reela-62024-exam.pdf", "da49a70537e8fcfc3c9a46c733394e80cf6a65191eca69576775b35c4be06483", ("006", "007")),
    ("2024-08", "824/reela-82024-exam.pdf", "a91115de721b60fed36b6df97c4064784858395517fe142c383de6e30c00220f", ("008", "009")),
    ("2025-01", "125/reela-12025-exam.pdf", "0fed203adf1d436049c52c53c34d95514d761843f9fdab5cc36d79b12d401c22", ("010",)),
]


def verified_booklet(cache, url, digest):
    if cache.exists():
        data = cache.read_bytes()
    else:
        print(f"Fetching {url}", flush=True)
        data = subprocess.check_output(["curl", "-fsSL", "--proto", "=https", "--max-time", "90", url])
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"NYSED booklet at {url} failed SHA-256 verification. Check {cache} and the official source.")
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(data)
    return data


def main():
    for date, source, digest, cases in BOOKLETS:
        cache = Path(".cache/regents") / date / "ela/exam" / Path(source).name
        data = verified_booklet(cache, f"https://www.nysedregents.org/hsela/{source}", digest)
        for case in cases:
            dest = Path("tasks/regents-ela-grading") / "use-cases/files" / case / "exam.pdf"
            if dest.exists():
                if dest.read_bytes() != data:
                    raise ValueError(f"{dest} differs from the verified NYSED booklet")
            else:
                dest.write_bytes(data)


if __name__ == "__main__":
    main()
