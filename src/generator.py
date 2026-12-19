import os
from typing import List
from pydantic import BaseModel, Field
from google import genai
from google.genai import types


class MCQ(BaseModel):
    question: str
    options: List[str] = Field(description="Exactly 4 answer options")
    correct_answer: str = Field(description="Exact text of the correct option")
    explanation: str = Field(description="Short explanation of why it is correct")


class QuizResponse(BaseModel):
    questions: List[MCQ]


def get_client(api_key: str | None = None) -> genai.Client:
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY missing hai. .env file ya sidebar mein add karo.")
    return genai.Client(api_key=key)


def generate_notes(transcript: str, language: str = "English", api_key: str | None = None) -> str:
    client = get_client(api_key)
    prompt = f"""
You are an expert study assistant. Convert the following lecture transcript into clean, structured study notes in {language}.

Include:
1. **Quick Summary** (3-4 lines)
2. **Key Concepts & Definitions** (bullet points)
3. **Detailed Breakdown** (organized with clear headings)
4. **Important Takeaways / Exam Tips**

Transcript:
{transcript[:25000]}
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return response.text


def generate_quiz(
    transcript: str,
    num_questions: int = 5,
    difficulty: str = "Medium",
    language: str = "English",
    api_key: str | None = None,
) -> QuizResponse:
    client = get_client(api_key)
    prompt = f"""
Create a {difficulty}-level multiple-choice quiz with exactly {num_questions} questions in {language} based on the lecture transcript below.
Each question must have 4 distinct options, the exact text of the correct_answer (matching one of the 4 options), and a brief explanation.

Transcript:
{transcript[:25000]}
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=QuizResponse,
        ),
    )
    return QuizResponse.model_validate_json(response.text)


def get_demo_data() -> tuple[str, str, QuizResponse]:
    """Sample data for testing UI without an API key."""
    demo_transcript = (
        "Welcome to this lecture on Machine Learning basics. "
        "Supervised learning uses labeled data, like predicting house prices or classifying spam. "
        "Unsupervised learning finds hidden patterns in unlabeled data, such as clustering. "
        "Overfitting happens when a model memorizes training data and performs poorly on unseen data."
    )
    demo_notes = """
### Quick Summary
This lecture introduces core Machine Learning paradigms—Supervised and Unsupervised Learning—along with the common pitfall of overfitting.

### Key Concepts
- **Supervised Learning:** Trains on labeled input-output pairs (e.g., regression, classification).
- **Unsupervised Learning:** Discovers structure in unlabeled data (e.g., K-Means clustering).
- **Overfitting:** Model fits training noise too closely and fails to generalize to new data.
"""
    demo_quiz = QuizResponse(
        questions=[
            MCQ(
                question="Which type of Machine Learning uses labeled data?",
                options=[
                    "Supervised Learning",
                    "Unsupervised Learning",
                    "Clustering",
                    "Dimensionality Reduction",
                ],
                correct_answer="Supervised Learning",
                explanation="Supervised learning trains on datasets that include both input features and known target labels.",
            ),
            MCQ(
                question="What happens when a model overfits?",
                options=[
                    "It trains too slowly",
                    "It memorizes training data and performs poorly on unseen data",
                    "It ignores all training features",
                    "It removes outliers automatically",
                ],
                correct_answer="It memorizes training data and performs poorly on unseen data",
                explanation="Overfitting means high training accuracy but poor generalization on test/new data.",
            ),
        ]
    )
    return demo_transcript, demo_notes, demo_quiz
