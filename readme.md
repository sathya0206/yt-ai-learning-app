# AI YouTube Learning Assistant

A Streamlit web app that extracts transcripts from YouTube videos, generates AI-powered summaries, and creates interactive multiple-choice quizzes. Supports English and Tamil. Built using OpenAI and YouTube Transcript API.

## Features

- Extracts full transcript from any public YouTube video (with captions)
- Generates concise AI-powered summaries (English or Tamil)
- Creates multiple-choice quizzes based on video content (English or Tamil)
- User-friendly Streamlit interface

## Note

This is a test/demo application. For best results and faster responses, please use YouTube videos that are short (ideally between 10 and 20 minutes in length). Very long videos may result in incomplete transcripts, slow processing, or API limitations.

## Demo

![screenshot or gif here, if available]

## Getting Started

### Prerequisites

- Python 3.8+
- An OpenAI API key

### Installation

1. Clone the repository:
    ```bash
    git clone [https://github.com/yourusername/youtube-transcript-ai-assistant.git](https://github.com/yourusername/youtube-transcript-ai-assistant.git)
    cd youtube-transcript-ai-assistant
    ```

2. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3. Create a `.env` file in the project root and add your OpenAI API key:
    ```
    OPENAI_API_KEY=sk-...
    ```

### Usage

Run the Streamlit app:
```bash
streamlit run app.py