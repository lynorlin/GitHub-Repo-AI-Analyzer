# GitHub Repository Analyzer

Have you ever found a GitHub repository and wondered:
- What exactly does this do?
- How do I install it?
- Is it safe to run on my machine?

This Python tool automatically fetches the repository's data and uses Artificial Intelligence to analyze it. It reads the project's documentation and metadata to give you a clear, easy-to-understand breakdown of the project, including a safety assessment based on its popularity and requirements.

It supports **any** major AI API provider (OpenAI, Google Gemini, Anthropic) using the `litellm` library.

## Requirements

- Python 3.7+
- A FREE API Key from one of the supported providers:
  - Google Gemini: [Google AI Studio](https://aistudio.google.com/app/apikey)
  - OpenAI: [OpenAI Platform](https://platform.openai.com/api-keys)
  - Anthropic: [Anthropic Console](https://console.anthropic.com/settings/keys)

## Installation

1. Clone or download this repository to your local machine.
2. Open a terminal or command prompt in the project folder.
3. Install the required Python packages:

```bash
pip install -r requirements.txt
```

## Usage

You can run the script directly:

```bash
python repo_analyzer.py
```

When you run the script, it will:
1. Ask which AI provider you want to use.
2. Ask for your **API Key** for that provider.
3. Ask you to paste a **GitHub repository URL** (e.g., `https://github.com/psf/requests`).
4. Fetch the repository data and generate a comprehensive safety and usage report.

### Setting the API Key (Optional)
To avoid entering your API key every time, you can set it as an environment variable before running the script (`OPENAI_API_KEY`, `GEMINI_API_KEY`, or `ANTHROPIC_API_KEY`).

**Windows:**
```cmd
set GEMINI_API_KEY=your_api_key_here
```

**macOS/Linux:**
```bash
export GEMINI_API_KEY="your_api_key_here"
```

## How the Safety Assessment Works

The AI considers several factors to determine if a project is safe:
- **Popularity**: Repositories with thousands of stars and forks are heavily scrutinized by the community and are generally safer.
- **Age**: Older, actively maintained projects are more trustworthy than brand new ones with zero history.
- **Content**: The AI reads the README to check if the installation requires dangerous permissions (like `sudo` executing remote scripts) and warns you appropriately.

*Disclaimer: This tool provides a heuristic analysis based on documentation and metadata. It does not perform deep static code analysis. Always exercise caution when running unknown code.*
