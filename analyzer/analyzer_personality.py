import json
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


class GeminiPersonalityAnalyzer:

    def __init__(self):
        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

    def build_prompt(self, data):

        captions = []
        comments = []

        for post in data.get("posts", []):
            if post.get("caption"):
                captions.append(post["caption"])

            for c in post.get("comments", []):
                comments.append(c)

        captions_text = "\n".join(captions[:20])
        comments_text = "\n".join(comments[:50])

        return f"""
Eres un psicólogo experto en análisis de personalidad basado en comportamiento digital.

Analiza el siguiente contenido de Instagram y estima la personalidad usando el modelo Big Five.

CAPTIONS:
{captions_text}

COMENTARIOS:
{comments_text}

Responde SOLO en JSON válido con esta estructura:

{{
  "openness": número entre 0 y 100,
  "conscientiousness": número entre 0 y 100,
  "extraversion": número entre 0 y 100,
  "agreeableness": número entre 0 y 100,
  "neuroticism": número entre 0 y 100,
  "analysis": "explicación breve"
}}
"""

    def analyze_file(self, filepath):

        if not os.path.exists(filepath):
            raise FileNotFoundError(f"No existe el archivo: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        prompt = self.build_prompt(data)

        # 🔥 llamada a Gemini moderna
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",  # puedes cambiar a gemini-2.0-flash si falla
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

        text = response.text.strip()

        try:
            return json.loads(text)
        except:
            return {
                "error": "No se pudo parsear JSON",
                "raw": text
            }