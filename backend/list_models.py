from dotenv import load_dotenv
import os
import google.genai as genai #google gemini sdk this sdk allows communication with Google Gemini APIs.

load_dotenv()
client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

for m in client.models.list():
    if "embed" in m.name.lower():
        print(m.name)


# Load your Google API key from .env
# Create a Google Gemini client
# Fetch all available Gemini models
# Filter only embedding-related models
# Print their names

# google.genai

# Official Google Generative AI Python SDK.

# Used for:

# chat models
# embeddings
# multimodal generation
# image understanding
# model listing

# os.environ.get -> It is reading the value frm env file