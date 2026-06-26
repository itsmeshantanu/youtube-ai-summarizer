from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi
from dotenv import load_dotenv
from google import genai
import os

# ==================================================
# Load Environment Variables
# ==================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# ==================================================
# Extract Video ID
# ==================================================

def extract_video_id(url):
    parsed = urlparse(url)

    # Short URL
    if "youtu.be" in parsed.netloc:
        return parsed.path.strip("/")

    # Standard URL
    return parse_qs(parsed.query).get("v", [None])[0]


# ==================================================
# Get URL from User
# ==================================================

url = input("Enter YouTube URL: ").strip()

video_id = extract_video_id(url)

if video_id is None:
    print("Invalid YouTube URL")
    exit()

print(f"Video ID: {video_id}")


# ==================================================
# Fetch Transcript
# ==================================================

api = YouTubeTranscriptApi()

try:
    transcript = api.fetch(video_id)

    full_text = " ".join(
        snippet.text
        for snippet in transcript.snippets
    )

except Exception as e:
    print(f"Transcript Error: {e}")
    exit()

print(f"Transcript Length: {len(full_text)} characters")


# ==================================================
# Gemini
# ==================================================

client = genai.Client(
    api_key=API_KEY
)

try:
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""
Return ONLY valid JSON.

{{
    "title":"",
    "summary":"",
    "key_insights":[],
    "action_items":[]
}}

Transcript:
{full_text}
"""
    )

    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50 + "\n")

    # Shifted inside the try block:
    with open("summary.txt", "w", encoding="utf-8") as file:
        file.write(response.text)
        print("Summary saved to summary.txt")
    
except Exception as e:
    print(f"Gemini Error: {e}")