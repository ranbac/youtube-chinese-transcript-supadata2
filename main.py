import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from supadata import Supadata
from supadata.errors import SupadataError

load_dotenv()


def to_serializable(obj: Any) -> Any:
    """Convert SDK response objects to JSON-serializable dicts/lists."""
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if hasattr(obj, "__dict__"):
        return {k: to_serializable(v) for k, v in obj.__dict__.items()}
    if isinstance(obj, list):
        return [to_serializable(item) for item in obj]
    return obj


def wait_for_job(client: Supadata, job_id: str, timeout: int = 120, interval: int = 3) -> Any:
    """Poll an async Supadata transcript job until completed or failed."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        result = client.transcript.get_job_status(job_id)
        status = getattr(result, "status", None)

        if status == "completed":
            return result
        if status == "failed":
            error_msg = getattr(result, "error", "Unknown async job failure")
            raise RuntimeError(f"Async transcript job {job_id} failed: {error_msg}")

        print(f"Job {job_id} status: {status}. Waiting {interval}s...", file=sys.stderr)
        time.sleep(interval)

    raise TimeoutError(f"Async transcript job {job_id} timed out after {timeout}s.")


def fetch_transcript(
    video_url: str,
    lang: str = "zh",
    output_dir: Path = Path("output"),
    mode: str = "auto",
    timeout: int = 120,
) -> None:
    api_key = os.getenv("SUPADATA_API_KEY")
    if not api_key:
        raise ValueError("Missing SUPADATA_API_KEY. Copy .env.example to .env and add your key.")

    client = Supadata(api_key=api_key)
    print(f"Requesting transcript for: {video_url} (lang={lang}, mode={mode})")

    try:
        response = client.transcript(url=video_url, lang=lang, text=False, mode=mode)
    except SupadataError as exc:
        err_text = str(exc).lower()
        if "unavailable" in err_text or "not found" in err_text:
            raise RuntimeError(
                f"Transcript unavailable for '{video_url}'. "
                "The video may have captions disabled or may be private/restricted."
            ) from exc
        if "lang" in err_text or "language" in err_text:
            raise RuntimeError(
                f"Language '{lang}' is not available for this video. "
                "Try passing another ISO 639-1 code with --lang (e.g., en, zh-Hans, zh-Hant)."
            ) from exc
        raise RuntimeError(f"Supadata API error: {exc}") from exc

    # Handle async job responses (long videos or generated transcripts)
    job_id = getattr(response, "job_id", None)
    if job_id:
        print(f"Async job started (job_id={job_id}). Polling for result...")
        response = wait_for_job(client, job_id=job_id, timeout=timeout)

    data = to_serializable(response)
    content = data.get("content") if isinstance(data, dict) else None

    if not content:
        raise RuntimeError(
            f"No transcript content returned for '{video_url}' with lang='{lang}'. "
            "Check available languages or try --mode generate."
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    # Save structured JSON (with timestamps)
    json_path = output_dir / "transcript.json"
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # Derive plain text from timestamped segments
    if isinstance(content, list):
        plain_text = "\n".join(
            segment.get("text", "").strip()
            for segment in content
            if isinstance(segment, dict) and segment.get("text", "").strip()
        )
    else:
        plain_text = str(content)

    txt_path = output_dir / "transcript.txt"
    txt_path.write_text(plain_text + "\n", encoding="utf-8")

    print(f"Saved JSON to: {json_path}")
    print(f"Saved plain text to: {txt_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract YouTube transcripts in JSON (timestamped) and plain text using the Supadata SDK."
    )
    parser.add_argument(
        "--url",
        required=True,
        help="Full YouTube video URL (e.g., https://www.youtube.com/watch?v=VIDEO_ID)",
    )
    parser.add_argument(
        "--lang",
        default="zh",
        help="Preferred ISO 639-1 language code (default: zh). Examples: zh, zh-Hans, en, vi.",
    )
    parser.add_argument(
        "--mode",
        choices=["auto", "native", "generate"],
        default="auto",
        help="Transcript fetch mode: 'auto' (default), 'native' (existing captions only), or 'generate'.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory to write transcript.json and transcript.txt (default: ./output).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Maximum seconds to wait for async transcript jobs (default: 120).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        fetch_transcript(
            video_url=args.url,
            lang=args.lang,
            output_dir=args.output_dir,
            mode=args.mode,
            timeout=args.timeout,
        )
    except (ValueError, RuntimeError, TimeoutError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
