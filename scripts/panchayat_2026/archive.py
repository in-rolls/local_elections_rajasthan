"""File receipts, checksums, and structured logging for the 2026 collections."""

import csv
import hashlib
import logging
import subprocess
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from local_elections_rajasthan.runlog import JsonFormatter, get_logger


@contextmanager
def run_log(stage, collection):
    import fcntl

    collection.mkdir(parents=True, exist_ok=True)
    with (collection / "events.jsonl").open("a", encoding="utf-8") as stream:
        # One writer owns the CSV checkpoint across both collection commands.
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        handler = logging.StreamHandler(stream)
        handler.setFormatter(JsonFormatter())
        logger = get_logger(stage)
        logger.addHandler(handler)
        run_id = uuid4().hex

        def event(name, level=logging.INFO, **fields):
            logger.log(
                level,
                name,
                extra={"event": name, "run_id": run_id, "stage": stage, **fields},
            )

        event("started")
        try:
            yield event
        except BaseException as exc:
            event("stopped", logging.ERROR, error=repr(exc))
            raise
        else:
            event("finished")
        finally:
            logger.removeHandler(handler)


def save_csv(path, rows, fields):
    with NamedTemporaryFile(
        mode="w", dir=path.parent, delete=False, newline="", encoding="utf-8"
    ) as out:
        writer = csv.DictWriter(out, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    Path(out.name).replace(path)


def verify(content, digest, size=None):
    actual = hashlib.sha256(content).hexdigest()
    if actual != digest or (size is not None and len(content) != size):
        raise ValueError(
            f"Expected {digest} ({size} bytes), got {actual} ({len(content)} bytes)"
        )


def download(url, path, digest, size, event):
    partial = path.with_suffix(path.suffix + ".part")
    for attempt in range(1, 4):
        response = subprocess.run(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--location",
                "--max-time",
                "30",
                "--output",
                str(partial),
                "--write-out",
                "%{http_code}",
                url,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if response.returncode == 0:
            content = partial.read_bytes()
            if digest is not None:
                verify(content, digest, size)
            else:
                digest = hashlib.sha256(content).hexdigest()
            partial.replace(path)
            fetched = datetime.now(UTC).isoformat()
            event(
                "downloaded",
                source_file=path.name,
                attempt=attempt,
                fetched_at_utc=fetched,
                bytes=len(content),
                sha256=digest,
                url=url,
            )
            return fetched
        status = response.stdout.strip()
        error = response.stderr.strip()
        event(
            "download_failed",
            logging.ERROR,
            source_file=path.name,
            attempt=attempt,
            url=url,
            http_status=status,
            error=error,
            curl_exit=response.returncode,
        )
        if attempt == 3 or (status.startswith("4") and status not in {"408", "429"}):
            raise OSError(error)
        time.sleep(2**attempt)
