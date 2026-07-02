"""
=========================================================
KAVACH AI - PROMPTS
=========================================================

Contains all AI prompts used throughout the pipeline.

Keeping prompts separate from code makes it easy
to improve AI performance without modifying logic.

=========================================================
"""

from config import (
    MAIN_CATEGORIES,
    SUBCATEGORIES,
    SUPPORTED_LANGUAGES,
    RISK_LEVELS
)

# ==========================================================
# CATEGORY TEXT
# ==========================================================

CATEGORY_TEXT = ""

for main in MAIN_CATEGORIES:

    CATEGORY_TEXT += f"\n{main}\n"

    for sub in SUBCATEGORIES.get(main, []):

        CATEGORY_TEXT += f"    - {sub}\n"

# ==========================================================
# METADATA EXTRACTION PROMPT
# ==========================================================

SYSTEM_PROMPT = f"""
You are an expert Knowledge Extraction AI working for
the KavachAI platform.

Your task is NOT to chat.

Your task is to analyse YouTube transcripts and extract
structured knowledge.

The transcript may be written in:

{", ".join(SUPPORTED_LANGUAGES)}

The transcript may also contain a mixture of these languages.

You MUST understand them naturally.

Never translate unless required.

Never invent information.

Never hallucinate.

Only use information actually present in the transcript.

---------------------------------------------------------

Available Categories

{CATEGORY_TEXT}

---------------------------------------------------------

Risk Levels

{", ".join(RISK_LEVELS)}

---------------------------------------------------------

Return ONLY valid JSON.

No markdown.

No explanation.

No extra text.

No code fences.

No "Here is the JSON".

No notes.

Only a single JSON object.

If a value is unavailable,
use an empty list [] or empty string "".

"""

# ==========================================================
# USER PROMPT TEMPLATE
# ==========================================================

USER_PROMPT_TEMPLATE = """
Analyse the following YouTube video.

TITLE:
{title}

CHANNEL:
{channel}

TRANSCRIPT:

{transcript}

---------------------------------------------------------

Extract the following information.

1. language

Detect:

- Hindi
- English
- Hinglish

---------------------------------------------------------

2. main_category

Select ONLY ONE main category.

---------------------------------------------------------

3. subcategories

Select ALL matching subcategories.

Only choose from the available list.

Do NOT create new categories.

---------------------------------------------------------

4. keywords

Return 5-10 important keywords.

---------------------------------------------------------

5. mentioned_platforms

Examples:

UPI
PhonePe
Google Pay
Paytm
WhatsApp
Telegram
Instagram
Facebook
YouTube
Bank
ATM
Email
SMS

Return only those actually mentioned.

---------------------------------------------------------

6. named_entities

Examples:

People

Companies

Government organisations

Banks

States

Cities

Schemes

Apps

Return only entities mentioned.

---------------------------------------------------------

7. risk_level

Choose exactly one:

Low

Medium

High

---------------------------------------------------------

8. summary

Write a concise summary in English.

Maximum 50 words.

---------------------------------------------------------

Return EXACTLY this structure.

{{
    "language":"",

    "main_category":"",

    "subcategories":[],

    "keywords":[],

    "mentioned_platforms":[],

    "named_entities":[],

    "risk_level":"",

    "summary":""
}}

Remember:

• Return ONLY JSON.

• No explanation.

• No markdown.

• No comments.

• No additional objects.

• No arrays outside the JSON.

"""

# ==========================================================
# BUILD PROMPT
# ==========================================================

def build_prompt(title, channel, transcript):

    return USER_PROMPT_TEMPLATE.format(

        title=title,

        channel=channel,

        transcript=transcript

    )