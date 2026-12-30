import json
import os
from pathlib import Path
from dotenv import load_dotenv
from supadata import Supadata

load_dotenv()

def fetch_transcript(video_url: str, lang: str = "zh") -> None:
    api_key = os.getenv("SUPADATA_API_KEY")
    if not api_key:
        raise ValueError("Missing SUPADATA_API_KEY in .env file")

    client = Supadata(api_key=api_key)

    print(f"Fetching transcript for: {video_url} (lang={lang})...")
    transcript = client.youtube.transcript(url=video_url, lang=lang, text=False)

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    # Save structured JSON (with timestamps for synced players / HSK study)
    json_path = output_dir / "transcript.json"
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(transcript.model_dump() if hasattr(transcript, "model_dump") else transcript, f, ensure_ascii=False, indent=2)

    # Save plain text version
    txt_path = output_dir / "transcript.txt"
    plain_text = client.youtube.transcript(url=video_url, lang=lang, text=True)
    content = plain_text.content if hasattr(plain_text, "content") else str(plain_text)
    txt_path.write_text(content, encoding="utf-8")

    print(f"Saved JSON to: {json_path}")
    print(f"Saved plain text to: {txt_path}")


if __name__ == "__main__":
    sample_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    fetch_transcript(sample_url, lang="zh")
