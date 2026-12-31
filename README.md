# youtube-chinese-transcript-supadata

A Python CLI tool built with the [Supadata Python SDK](https://supadata.ai/r/X2MN0MC0) that extracts YouTube transcripts into both timestamped JSON (`transcript.json`) and clean plain text (`transcript.txt`). Designed for Chinese (`zh`) study workflows—such as synced players, subtitle review, and HSK vocabulary extraction—while supporting any language code available on YouTube.

https://supadata.ai/r/X2MN0MC0

## Installation

1. Clone this repository:
   ```bash
   git clone [https://github.com/ranbac/youtube-chinese-transcript-supadata.git](https://github.com/ranbac/youtube-chinese-transcript-supadata.git)
   cd youtube-chinese-transcript-supadata
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set your API key:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set `SUPADATA_API_KEY` to your key from [Supadata](https://supadata.ai/r/X2MN0MC0).

## Usage

```bash
python main.py --url "[https://www.youtube.com/watch?v=VIDEO_ID](https://www.youtube.com/watch?v=VIDEO_ID)" --lang zh
```

### CLI Options

| Argument | Default | Description |
| --- | --- | --- |
| `--url` | *(required)* | Full YouTube video URL. |
| `--lang` | `zh` | Preferred ISO 639-1 language code (e.g., `zh`, `zh-Hans`, `en`, `vi`). |
| `--mode` | `auto` | `auto` (default), `native` (existing captions only), or `generate` (AI transcription). |
| `--output-dir` | `output` | Directory where `transcript.json` and `transcript.txt` are written. |
| `--timeout` | `120` | Max seconds to poll when the API returns an async job. |

### Examples

Extract English subtitles to a custom folder:
```bash
python main.py --url "[https://www.youtube.com/watch?v=VIDEO_ID](https://www.youtube.com/watch?v=VIDEO_ID)" --lang en --output-dir ./en_notes
```

Force existing native captions only (fail fast instead of generating):
```bash
python main.py --url "[https://www.youtube.com/watch?v=VIDEO_ID](https://www.youtube.com/watch?v=VIDEO_ID)" --lang zh --mode native
```

## Error Handling & Async Jobs

The script exits with a non-zero status code and prints an actionable message to `stderr` for common failure cases:

- **Missing transcripts:** Raised when a video has captions disabled, is private/restricted, or returns empty content. Re-run with `--mode generate` if you want Supadata to transcribe the audio.
- **Unavailable languages:** Raised when the requested `--lang` track does not exist. Switch to another ISO 639-1 code (for example, `zh-Hans`, `zh-Hant`, or `en`).
- **Async job results:** For longer videos or generated transcripts, Supadata returns a `job_id`. The CLI automatically polls `get_job_status(job_id)` every 3 seconds until the job reaches `completed`, fails (`failed`), or exceeds `--timeout`.

## Sample Output

### `output/transcript.json`

```json
{
  "lang": "zh",
  "availableLangs": ["zh", "en"],
  "content": [
    {
      "text": "大家好，欢迎来到今天的中文听力练习。",
      "offset": 0,
      "duration": 3420,
      "lang": "zh"
    },
    {
      "text": "我们今天来复习几个常用的 HSK 词汇。",
      "offset": 3420,
      "duration": 3850,
      "lang": "zh"
    }
  ]
}
```

### `output/transcript.txt`

```text
大家好，欢迎来到今天的中文听力练习。
我们今天来复习几个常用的 HSK 词汇。
```

## License

MIT
