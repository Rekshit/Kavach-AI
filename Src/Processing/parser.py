"""
=========================================================
KAVACH AI
JSON PARSER

Author : Rekshit

Responsible for:

✔ Extracting JSON from AI responses
✔ Removing markdown
✔ Handling extra text
✔ Validating required fields
✔ Returning clean Python dictionaries

=========================================================
"""

import json
import re

from config import OUTPUT_COLUMNS

# ==========================================================
# REQUIRED OUTPUT FIELDS
# ==========================================================

DEFAULT_DATA = {

    "language": "",

    "main_category": "",

    "subcategories": [],

    "keywords": [],

    "mentioned_platforms": [],

    "named_entities": [],

    "risk_level": "",

    "summary": ""

}

# ==========================================================
# REMOVE MARKDOWN
# ==========================================================

def remove_markdown(text):

    """
    Removes

    ```json
    ...
    ```

    """

    text = text.strip()

    text = text.replace("```json", "")

    text = text.replace("```", "")

    return text.strip()


# ==========================================================
# EXTRACT JSON OBJECT
# ==========================================================

def extract_json(text):

    """
    Finds first JSON object.
    """

    text = remove_markdown(text)

    match = re.search(

        r"\{.*\}",

        text,

        re.DOTALL

    )

    if match:

        return match.group(0)

    raise ValueError("No JSON object found.")


# ==========================================================
# LOAD JSON
# ==========================================================

def load_json(text):

    """
    Convert JSON string into dict.
    """

    json_text = extract_json(text)

    return json.loads(json_text)


# ==========================================================
# CLEAN LISTS
# ==========================================================

def clean_list(value):

    if value is None:

        return []

    if isinstance(value, list):

        return [

            str(v).strip()

            for v in value

            if str(v).strip()

        ]

    return [str(value)]


# ==========================================================
# VALIDATE OUTPUT
# ==========================================================

def validate(data):

    """
    Ensures every field exists.
    """

    clean = DEFAULT_DATA.copy()

    if not isinstance(data, dict):

        return clean

    clean["language"] = str(

        data.get(

            "language",

            ""

        )

    )

    clean["main_category"] = str(

        data.get(

            "main_category",

            ""

        )

    )

    clean["subcategories"] = clean_list(

        data.get(

            "subcategories",

            []

        )

    )

    clean["keywords"] = clean_list(

        data.get(

            "keywords",

            []

        )

    )

    clean["mentioned_platforms"] = clean_list(

        data.get(

            "mentioned_platforms",

            []

        )

    )

    clean["named_entities"] = clean_list(

        data.get(

            "named_entities",

            []

        )

    )

    clean["risk_level"] = str(

        data.get(

            "risk_level",

            ""

        )

    )

    clean["summary"] = str(

        data.get(

            "summary",

            ""

        )

    )

    return clean


# ==========================================================
# MAIN FUNCTION
# ==========================================================

def parse_response(response):

    """
    Full pipeline.

    Raw AI Response

            ↓

    Extract JSON

            ↓

    Load JSON

            ↓

    Validate

            ↓

    Return clean dictionary
    """

    data = load_json(response)

    return validate(data)


# ==========================================================
# TEST
# ==========================================================

if __name__ == "__main__":

    sample = '''
Here is the JSON response.

{
    "language":"Hindi",
    "main_category":"Cyber Security",
    "subcategories":[
        "UPI Fraud",
        "OTP Scam"
    ],
    "keywords":[
        "UPI",
        "OTP"
    ],
    "mentioned_platforms":[
        "PhonePe",
        "WhatsApp"
    ],
    "named_entities":[
        "RBI"
    ],
    "risk_level":"High",
    "summary":"Explains fake UPI calls."
}

Hope this helps.
'''

    result = parse_response(sample)

    print(result)