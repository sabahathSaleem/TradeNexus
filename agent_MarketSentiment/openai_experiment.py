
import os

from dotenv import load_dotenv
from openai import OpenAI


# Load configuration from our local .env file.
load_dotenv(override=True)


if __name__ == "__main__":

    client = OpenAI(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url=os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
    )

    response = client.responses.create(

        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),

        instructions=(
            "You are a financial education assistant. "
            "Explain concepts in simple language."
        ),

        input=(
            "What is the difference between bullish "
            "and bearish market sentiment? "
            "Explain in four lines."
        ),

        max_output_tokens=500,

        store=False
    )

    print(response.output_text)
