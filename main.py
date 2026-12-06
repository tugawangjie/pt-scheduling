import asyncio
from agents import Agent, Runner
from agents.decorators import tool
import pandas as pd
import os
from openai.types.responses import ResponseTextDeltaEvent

from dotenv import load_dotenv
load_dotenv()
api_key = os.environ["OPENAI_API_KEY"]

@tool
def retrieve_patients() -> str:
    """
    Retrieve all valid patient records for scheduling.

    Use this tool when generating a patient schedule,
    checking patient availability, or determining
    outstanding visits.

    Records with missing, empty, or duplicate patient
    IDs are excluded.

    Returns:
        Valid patient records as a JSON string.
    """
    df = pd.read_csv("patient.csv")

    # Handle missing IDs
    missing = df[df["patient_id"].isna()]
    cleaned_df = df.dropna(subset=["patient_id"]).copy()

    # Normalize IDs
    cleaned_df["patient_id"] = cleaned_df["patient_id"].str.strip()

    # Handle empty IDs
    is_empty = cleaned_df["patient_id"] == ""
    empty_rows = cleaned_df[is_empty]
    cleaned_df = cleaned_df[~is_empty]

    # Handle duplicate IDs
    is_duplicate = cleaned_df["patient_id"].duplicated(keep="first")
    duplicate_rows = cleaned_df[is_duplicate]
    cleaned_df = cleaned_df[~is_duplicate]

    # Collect rejected records
    error_rows = pd.concat(
        [missing, empty_rows, duplicate_rows]
    ).sort_index()

    return cleaned_df.to_json(orient="records")

@tool
def remaining_visits(required: int, booked: int) -> int:
    """
    Calculate the number of additional visits a patient
    needs within a scheduling period.

    Use this tool to determine whether a patient requires
    additional visits before generating or updating a schedule.

    Args:
        required: Total number of visits required for the
            patient during the scheduling period.
        booked: Number of visits already scheduled for
            the patient during the same period.

    Returns:
        Number of remaining visits. Returns 0 if the
        number of booked visits meets or exceeds the
        required number of visits.

    Raises:
        ValueError: If either argument is not an integer,
            is a boolean, or is negative.
    """

    if not isinstance(required, int) or not isinstance(booked, int) or isinstance(required, bool) or isinstance(booked, bool):
        raise ValueError("invalid type")
    if required < 0 or booked < 0:
        raise ValueError("negative count")
    if booked > required: 
        return 0
    else: 
        return required - booked

agent = Agent(
    name="Scheduling Agent",
    instructions="Find all patients who still require visits this week, suggest an appropriate schedule, and explain any scheduling conflicts.",
    tools=[retrieve_patients, remaining_visits]
)

async def main():

    result = Runner.run_streamed(
        agent,
        input="Create a schedule based on the available patients.",
    )
    
    async for event in result.stream_events():
        if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
            print(event.data.delta, end="", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
