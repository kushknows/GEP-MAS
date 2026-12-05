from dotenv import load_dotenv
import os
from openai import OpenAI
load_dotenv()

OPEN_ROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def llm_with_reasoning(query: str,model='meta-llama/llama-3.3-70b-instruct', temperature=0):


    client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPEN_ROUTER_API_KEY,
    )
    system_message = """You are a helpful assistant that provides reasoning for your answers. But, don't provide reasoning for your answers. Just provide the answer to the question and don't add new information from your own knowledge"""

    # First API call with reasoning
    response = client.chat.completions.create(
    model=model,
    messages=[
            {
                "role": "user",
                "content": query
            }
            ],
    extra_body={"reasoning": {"enabled": False}},
    temperature=temperature #For error injection, we can set temperature to 0.6 to allow for some randomness in the output
    )

    # Extract the assistant message with reasoning_details
    #print(response)
    response = response.choices[0].message
    return response
    