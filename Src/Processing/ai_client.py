"""
=========================================================
KAVACH AI
AI CLIENT

Handles all communication with Ollama.

Author : Rekshit
=========================================================
"""

import time
from ollama import Client

from config import (
    MODEL_NAME,
    OLLAMA_HOST,
    MAX_RETRIES,
    REQUEST_DELAY
)

# ==========================================================
# CONNECT TO OLLAMA
# ==========================================================

client = Client(host=OLLAMA_HOST)


# ==========================================================
# TEST CONNECTION
# ==========================================================

def check_connection():
    """
    Check whether Ollama server is running.
    """

    try:

        client.list()

        return True

    except Exception as e:

        raise ConnectionError(

            f"""

Could not connect to Ollama.

Make sure:

1. Ollama is installed

2. Ollama is running

3. Model exists

Current Model:

{MODEL_NAME}

Original Error:

{e}

"""
        )


# ==========================================================
# CHAT
# ==========================================================

def chat(system_prompt, user_prompt):
    """
    Sends prompt to Ollama.

    Returns raw text.
    """

    messages = [

        {
            "role": "system",
            "content": system_prompt
        },

        {
            "role": "user",
            "content": user_prompt
        }

    ]

    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            response = client.chat(

                model=MODEL_NAME,

                messages=messages,

                options={

                    "temperature": 0.2

                }

            )

            return response["message"]["content"]

        except Exception as e:

            last_error = e

            print(

                f"[Retry {attempt}/{MAX_RETRIES}] {e}"

            )

            time.sleep(REQUEST_DELAY)

    raise RuntimeError(

        f"""

Model failed after {MAX_RETRIES} retries.

Last Error:

{last_error}

"""
    )


# ==========================================================
# SIMPLE TEST
# ==========================================================

if __name__ == "__main__":

    check_connection()

    print("Connected Successfully")

    answer = chat(

        "Reply with one sentence.",

        "Hello"

    )

    print(answer)