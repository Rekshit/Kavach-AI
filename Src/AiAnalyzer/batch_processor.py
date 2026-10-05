import json
import math
import re
import time
from pathlib import Path

import pandas as pd

from gemini_client import generate
from prompts import DAILY_BATCH_PROMPT


# ============================================================
# KAVACH AI - DAILY NEWS PROCESSOR
# ============================================================
#
# PURPOSE:
#
# 1. Read YouTube transcripts from CSV
# 2. Group videos by creator publication date
# 3. Split each date into technical API batches
# 4. Send each batch to Gemini
# 5. Extract ONLY actual news events
# 6. Preserve creator/video metadata
# 7. Save structured JSON
#
# IMPORTANT:
#
# publication_date = CSV published_at date
#
# This is the date Kavach AI uses for feed segregation.
#
# event_date = optional date of the real-world event
#
# These two dates are intentionally different.
#
# ============================================================


# ============================================================
# CONFIGURATION
# ============================================================

# Technical API batch size.
#
# This does NOT mean one batch = one date.
#
# Videos are first grouped by publication date.
# Then each date is split into groups of 25 videos.
#
BATCH_SIZE = 25


# Maximum retries for temporary API errors.
MAX_RETRIES = 3


# Initial wait for temporary errors.
RETRY_WAIT_SECONDS = 30


# ============================================================
# BASE DIRECTORY
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent.parent


# ============================================================
# INPUT CSV
# ============================================================

CSV_FILE = (
    BASE_DIR
    / "Data"
    / "1. Raw"
    / "YouTube"
    / "youtube_transcripts.csv"
)


# ============================================================
# NEW OUTPUT DIRECTORY
# ============================================================
#
# This is intentionally different from your old:
#
# Data/2. Processed/YouTube/Summaries
#
# New structure:
#
# Data/
#   2. Processed/
#       YouTube/
#           DailyNews/
#
#           Batches/
#               2026-04-02/
#                   batch_001.json
#
#           Final/
#               2026-04-02.json
#
# ============================================================

OUTPUT_ROOT = (
    BASE_DIR
    / "Data"
    / "2. Processed"
    / "YouTube"
    / "DailyNews"
)


BATCH_OUTPUT_FOLDER = OUTPUT_ROOT / "Batches"

FINAL_OUTPUT_FOLDER = OUTPUT_ROOT / "Final"


BATCH_OUTPUT_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)


FINAL_OUTPUT_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# REQUIRED CSV COLUMNS
# ============================================================

REQUIRED_COLUMNS = [
    "video_id",
    "creator",
    "title",
    "published_at",
    "video_url",
    "transcript",
]


# ============================================================
# HELPER: CLEAN DATE
# ============================================================

def extract_publication_date(value):
    """
    Convert published_at into YYYY-MM-DD.

    Example:

    2026-06-29T12:30:00Z
    ->
    2026-06-29

    This date comes from the CSV.

    It is NOT extracted from the transcript.
    """

    if pd.isna(value):
        return None

    value = str(value).strip()

    if not value:
        return None

    try:

        parsed_date = pd.to_datetime(
            value,
            errors="coerce",
            utc=True
        )

        if pd.isna(parsed_date):
            return None

        return parsed_date.strftime("%Y-%m-%d")

    except Exception:

        return None


# ============================================================
# HELPER: SAFE FILENAME
# ============================================================

def safe_filename(value):
    """
    Make a string safe for use as a filename.
    """

    value = str(value)

    return re.sub(
        r"[^a-zA-Z0-9_.-]",
        "_",
        value
    )


# ============================================================
# HELPER: BUILD TRANSCRIPT TEXT
# ============================================================

def build_transcript_text(batch_df):
    """
    Convert a DataFrame batch into the text sent to Gemini.

    IMPORTANT:
    Uses itertuples().

    This avoids the previous error:

    TypeError:
    string indices must be integers, not 'str'
    """

    sections = []

    for row in batch_df.itertuples(index=False):

        section = f"""
============================================================
SOURCE VIDEO
============================================================

Video ID:
{row.video_id}

Creator:
{row.creator}

Title:
{row.title}

Published At:
{row.published_at}

Video URL:
{row.video_url}

Transcript:
{row.transcript}

============================================================
"""

        sections.append(section)

    return "\n".join(sections)


# ============================================================
# HELPER: EXTRACT JSON FROM GEMINI
# ============================================================

def extract_json(text):
    """
    Extract valid JSON from Gemini response.

    Gemini should return pure JSON.

    However, if it accidentally returns:

    ```json
    {...}
    ```

    this function removes the code fences.
    """

    if not text:
        raise ValueError(
            "Gemini returned an empty response."
        )

    text = text.strip()

    # Remove markdown code fences
    text = re.sub(
        r"^```json\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"^```\s*",
        "",
        text
    )

    text = re.sub(
        r"\s*```$",
        "",
        text
    )

    text = text.strip()

    # First attempt: direct JSON parsing
    try:

        return json.loads(text)

    except json.JSONDecodeError:
        pass

    # Second attempt:
    # Find first { and last }
    first_object = text.find("{")
    last_object = text.rfind("}")

    if (
        first_object != -1
        and last_object != -1
        and last_object > first_object
    ):

        json_text = text[
            first_object:last_object + 1
        ]

        try:

            return json.loads(json_text)

        except json.JSONDecodeError as e:

            raise ValueError(
                f"Gemini returned invalid JSON: {e}"
            )

    raise ValueError(
        "Could not find valid JSON in Gemini response."
    )


# ============================================================
# HELPER: VALIDATE EVENT
# ============================================================

def validate_event(
    event,
    publication_date
):
    """
    Validate and normalize a single event.

    Source metadata is preserved.

    publication_date is forced to the CSV date.
    """

    if not isinstance(event, dict):
        return None

    headline = str(
        event.get("headline", "")
    ).strip()

    summary = str(
        event.get("summary", "")
    ).strip()

    if not headline or not summary:
        return None

    # --------------------------------------------------------
    # Source metadata
    # --------------------------------------------------------

    source_creators = event.get(
        "source_creators",
        []
    )

    source_video_ids = event.get(
        "source_video_ids",
        []
    )

    source_video_titles = event.get(
        "source_video_titles",
        []
    )

    source_urls = event.get(
        "source_urls",
        []
    )

    # Ensure lists
    if not isinstance(
        source_creators,
        list
    ):
        source_creators = []

    if not isinstance(
        source_video_ids,
        list
    ):
        source_video_ids = []

    if not isinstance(
        source_video_titles,
        list
    ):
        source_video_titles = []

    if not isinstance(
        source_urls,
        list
    ):
        source_urls = []

    # Clean list values
    source_creators = [
        str(x).strip()
        for x in source_creators
        if str(x).strip()
    ]

    source_video_ids = [
        str(x).strip()
        for x in source_video_ids
        if str(x).strip()
    ]

    source_video_titles = [
        str(x).strip()
        for x in source_video_titles
        if str(x).strip()
    ]

    source_urls = [
        str(x).strip()
        for x in source_urls
        if str(x).strip()
    ]

    # Remove duplicates
    source_creators = list(
        dict.fromkeys(
            source_creators
        )
    )

    source_video_ids = list(
        dict.fromkeys(
            source_video_ids
        )
    )

    source_video_titles = list(
        dict.fromkeys(
            source_video_titles
        )
    )

    source_urls = list(
        dict.fromkeys(
            source_urls
        )
    )

    # --------------------------------------------------------
    # Confidence
    # --------------------------------------------------------

    confidence = event.get(
        "confidence",
        0.0
    )

    try:

        confidence = float(
            confidence
        )

    except Exception:

        confidence = 0.0

    confidence = max(
        0.0,
        min(
            1.0,
            confidence
        )
    )

    # --------------------------------------------------------
    # Final normalized event
    # --------------------------------------------------------

    return {
        "publication_date": publication_date,

        "headline": headline,

        "summary": summary,

        "category": event.get(
            "category",
            "Other"
        ),

        "location": event.get(
            "location"
        ),

        "event_date": event.get(
            "event_date"
        ),

        "source_creators": source_creators,

        "source_video_ids": source_video_ids,

        "source_video_titles": source_video_titles,

        "source_urls": source_urls,

        "confidence": confidence,
    }


# ============================================================
# HELPER: PROCESS GEMINI RESPONSE
# ============================================================

def normalize_response(
    response_text,
    publication_date
):
    """
    Parse Gemini JSON and normalize events.
    """

    data = extract_json(
        response_text
    )

    if not isinstance(
        data,
        dict
    ):

        raise ValueError(
            "Gemini response must be a JSON object."
        )

    events = data.get(
        "events",
        []
    )

    if not isinstance(
        events,
        list
    ):

        raise ValueError(
            "'events' must be a list."
        )

    normalized_events = []

    for event in events:

        normalized_event = validate_event(
            event,
            publication_date
        )

        if normalized_event:

            normalized_events.append(
                normalized_event
            )

    return {
        "publication_date": publication_date,
        "events": normalized_events
    }


# ============================================================
# HELPER: SAVE JSON
# ============================================================

def save_json(
    data,
    output_file
):
    """
    Save JSON using UTF-8.
    """

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=4
        )


# ============================================================
# LOAD CSV
# ============================================================

print("=" * 70)
print("KAVACH AI - DAILY NEWS PROCESSOR")
print("=" * 70)

print("\nLoading transcripts...\n")


if not CSV_FILE.exists():

    raise FileNotFoundError(
        f"CSV file not found:\n{CSV_FILE}"
    )


df = pd.read_csv(
    CSV_FILE
)


# ============================================================
# CHECK COLUMNS
# ============================================================

missing_columns = [
    column
    for column in REQUIRED_COLUMNS
    if column not in df.columns
]


if missing_columns:

    raise ValueError(
        "Missing required CSV columns:\n"
        + "\n".join(
            missing_columns
        )
    )


# ============================================================
# CLEAN TRANSCRIPTS
# ============================================================

df = df.dropna(
    subset=[
        "transcript"
    ]
)


df["transcript"] = (
    df["transcript"]
    .astype(str)
    .str.strip()
)


df = df[
    df["transcript"] != ""
]


# ============================================================
# CREATE PUBLICATION DATE
# ============================================================
#
# IMPORTANT:
#
# This date is derived ONLY from:
#
# published_at
#
# It is NOT derived from transcript text.
#
# ============================================================

df["publication_date"] = (
    df["published_at"]
    .apply(
        extract_publication_date
    )
)


# Remove rows without valid publication date

df = df.dropna(
    subset=[
        "publication_date"
    ]
)


df = df.reset_index(
    drop=True
)


print(
    f"Total valid transcripts: {len(df)}"
)


print(
    "Unique publication dates:",
    df["publication_date"].nunique()
)


print(
    "Technical API batch size:",
    BATCH_SIZE,
    "videos"
)


# ============================================================
# GROUP BY PUBLICATION DATE
# ============================================================

date_groups = (
    df
    .groupby(
        "publication_date",
        sort=True
    )
)


print(
    "\nDates will be processed chronologically."
)


# ============================================================
# PROCESS EACH DATE
# ============================================================

for publication_date, date_df in date_groups:

    publication_date = str(
        publication_date
    )

    date_df = date_df.reset_index(
        drop=True
    )

    total_videos = len(
        date_df
    )

    total_batches = math.ceil(
        total_videos
        / BATCH_SIZE
    )


    # --------------------------------------------------------
    # FINAL DATE OUTPUT
    # --------------------------------------------------------

    final_file = (
        FINAL_OUTPUT_FOLDER
        / f"{publication_date}.json"
    )


    # --------------------------------------------------------
    # RESUME SUPPORT
    # --------------------------------------------------------

    if final_file.exists():

        print(
            f"\nSkipping completed date: "
            f"{publication_date}"
        )

        continue


    # --------------------------------------------------------
    # DATE BATCH FOLDER
    # --------------------------------------------------------

    date_batch_folder = (
        BATCH_OUTPUT_FOLDER
        / safe_filename(
            publication_date
        )
    )


    date_batch_folder.mkdir(
        parents=True,
        exist_ok=True
    )


    print("\n")
    print("=" * 70)
    print(
        f"DATE: {publication_date}"
    )
    print(
        f"Videos published on this date: "
        f"{total_videos}"
    )
    print(
        f"Technical API batches required: "
        f"{total_batches}"
    )
    print("=" * 70)


    # ========================================================
    # PROCESS TECHNICAL BATCHES
    # ========================================================

    for batch_number in range(
        total_batches
    ):

        start = (
            batch_number
            * BATCH_SIZE
        )

        end = min(
            start + BATCH_SIZE,
            total_videos
        )


        batch_df = date_df.iloc[
            start:end
        ].copy()


        batch_file = (
            date_batch_folder
            / f"batch_{batch_number + 1:03d}.json"
        )


        # ----------------------------------------------------
        # RESUME BATCH
        # ----------------------------------------------------

        if batch_file.exists():

            print(
                f"\nSkipping existing batch: "
                f"{batch_file.name}"
            )

            continue


        print(
            "\n"
            + "-" * 60
        )

        print(
            f"Date: {publication_date}"
        )

        print(
            f"Technical Batch: "
            f"{batch_number + 1}/{total_batches}"
        )

        print(
            f"Videos: "
            f"{start + 1} -> {end}"
        )


        # ----------------------------------------------------
        # BUILD TRANSCRIPT TEXT
        # ----------------------------------------------------

        transcript_text = (
            build_transcript_text(
                batch_df
            )
        )


        # ----------------------------------------------------
        # BUILD PROMPT
        # ----------------------------------------------------

        prompt = (
            DAILY_BATCH_PROMPT
            .replace(
                "{publication_date}",
                publication_date
            )
            .replace(
                "{transcript_text}",
                transcript_text
            )
        )


        # ----------------------------------------------------
        # SEND TO GEMINI
        # ----------------------------------------------------

        print(
            "Sending to Gemini..."
        )


        success = False


        for attempt in range(
            1,
            MAX_RETRIES + 1
        ):

            try:

                response = generate(
                    prompt
                )


                result = normalize_response(
                    response,
                    publication_date
                )


                # ------------------------------------------------
                # SAVE BATCH JSON
                # ------------------------------------------------

                save_json(
                    result,
                    batch_file
                )


                print(
                    f"Saved: "
                    f"{batch_file.name}"
                )


                print(
                    f"Actual news events found: "
                    f"{len(result['events'])}"
                )


                success = True

                break


            except Exception as e:

                error_text = str(
                    e
                )


                print(
                    "\nERROR:"
                )

                print(
                    error_text
                )


                # ------------------------------------------------
                # API QUOTA EXCEEDED
                # ------------------------------------------------
                #
                # IMPORTANT:
                #
                # Do NOT endlessly retry daily quota errors.
                #
                # A daily quota cannot be fixed by sleeping 60 sec.
                #
                # Stop the entire pipeline so you can resume later.
                #
                # ------------------------------------------------

                if (
                    "quota" in error_text.lower()
                    or "resource_exhausted"
                    in error_text.lower()
                ):

                    print(
                        "\n"
                        "API QUOTA LIMIT REACHED."
                    )

                    print(
                        "Stopping safely."
                    )

                    print(
                        "Completed batch files "
                        "will remain saved."
                    )

                    print(
                        "Run the script again later."
                    )

                    raise SystemExit


                # ------------------------------------------------
                # TEMPORARY 503 ERROR
                # ------------------------------------------------

                if (
                    "503"
                    in error_text
                    or "UNAVAILABLE"
                    in error_text
                ):

                    if attempt < MAX_RETRIES:

                        wait_time = (
                            RETRY_WAIT_SECONDS
                            * attempt
                        )

                        print(
                            f"\nGemini temporarily unavailable."
                        )

                        print(
                            f"Retry "
                            f"{attempt}/{MAX_RETRIES}"
                        )

                        print(
                            f"Waiting "
                            f"{wait_time} seconds..."
                        )

                        time.sleep(
                            wait_time
                        )

                        continue


                # ------------------------------------------------
                # OTHER ERRORS
                # ------------------------------------------------

                print(
                    "\nUnexpected error."
                )

                break


        # --------------------------------------------------------
        # STOP DATE PROCESSING IF BATCH FAILED
        # --------------------------------------------------------

        if not success:

            print(
                "\nBatch failed."
            )

            print(
                "Stopping pipeline safely."
            )

            print(
                "Run the script again after fixing the issue."
            )

            raise SystemExit


    # ========================================================
    # MERGE ALL BATCH JSON FILES FOR THIS DATE
    # ========================================================

    print(
        "\n"
        + "-" * 60
    )

    print(
        f"Merging batches for "
        f"{publication_date}..."
    )


    all_events = []


    for batch_number in range(
        total_batches
    ):

        batch_file = (
            date_batch_folder
            / f"batch_{batch_number + 1:03d}.json"
        )


        if not batch_file.exists():

            print(
                f"Missing batch file: "
                f"{batch_file.name}"
            )

            print(
                "Date will be processed again "
                "on the next run."
            )

            break


        with open(
            batch_file,
            "r",
            encoding="utf-8"
        ) as f:

            batch_data = json.load(
                f
            )


        events = batch_data.get(
            "events",
            []
        )


        if isinstance(
            events,
            list
        ):

            all_events.extend(
                events
            )


    else:

        # ====================================================
        # SAVE FINAL DATE JSON
        # ====================================================

        final_data = {
            "publication_date":
                publication_date,

            "total_events":
                len(all_events),

            "events":
                all_events
        }


        save_json(
            final_data,
            final_file
        )


        print(
            f"\nSaved final daily file:"
        )

        print(
            final_file
        )


        print(
            f"Total events: "
            f"{len(all_events)}"
        )


# ============================================================
# FINISHED
# ============================================================

print(
    "\n"
    + "=" * 70
)

print(
    "KAVACH AI DAILY NEWS PROCESSING FINISHED"
)

print(
    "=" * 70
)

print(
    "\nFinal output folder:"
)

print(
    FINAL_OUTPUT_FOLDER
)

print(
    "\nBatch output folder:"
)

print(
    BATCH_OUTPUT_FOLDER
)