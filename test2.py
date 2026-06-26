from youtube_transcript_api import YouTubeTranscriptApi

api = YouTubeTranscriptApi()

transcript = api.fetch("jkUg7b4v9-w")

print(transcript.snippets)
