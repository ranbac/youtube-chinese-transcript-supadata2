# YouTube Chinese Transcript Extractor (Supadata SDK)

A lightweight Python template that extracts Chinese (`zh`) transcripts from YouTube videos using the [Supadata Python SDK](https://supadata.ai/r/X2MN0MC0) and exports both timestamped JSON and plain text for language-learning workflows (such as HSK study notes, vocabulary mining, or synced transcript players).

> Powered by **[Supadata](https://supadata.ai/r/X2MN0MC0)** — get your API key via this link: https://supadata.ai/r/X2MN0MC0

## Features

- Fetches YouTube transcripts with timestamps (`output/transcript.json`)
- Exports clean plain text (`output/transcript.txt`)
- Ready to plug into AI pipelines (e.g., HSK vocabulary extraction or quiz generation)

## Setup

1. Clone this repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/youtube-chinese-transcript-supadata.git](https://github.com/YOUR_USERNAME/youtube-chinese-transcript-supadata.git)
   cd youtube-chinese-transcript-supadata
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure your API key:
   ```bash
   cp .env.example .env
   ```
   Open `.env` and set `SUPADATA_API_KEY` with your key from [Supadata](https://supadata.ai/r/X2MN0MC0).

## Usage

Replace `sample_url` in `main.py` with any YouTube video URL, then run:

```bash
python main.py
```

The extracted files will be saved to the `output/` directory.

## Built For

Language learning tools and Chinese study workflows like [tiengtrungquoc.net](https://tiengtrungquoc.net).

## License

MIT
