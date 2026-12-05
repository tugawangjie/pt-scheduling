import pytest
import pandas as pd


def remaining_visits(required: int, booked: int) -> int:

    if not isinstance(required, int) or not isinstance(booked, int) or isinstance(required, bool) or isinstance(booked, bool):
        raise ValueError("invalid type")
    if required < 0 or booked < 0:
        raise ValueError("negative count")
    if booked > required: 
        return 0
    else: 
        return required - booked


# Read csv file
df = pd.read_csv("patient.csv")


# Keep rows with missing IDs for the error report.
missing_id = df["patient_id"].isna()
missing = df[missing_id] # filtered out any patient with n/a id

cleaned_df = df.dropna(subset=["patient_id"])


# Keep rows with empty string IDs for the error report.

stripped_ids = cleaned_df["patient_id"].str.strip() # strips each row in the column of whitespace

cleaned_df["patient_id"] = stripped_ids

is_empty = stripped_ids == "" # returns a SERIES that is filtered by the condition for each entry in that column
empty_rows = cleaned_df[is_empty] # keep each row marked True

# COMBINE THE ERROR ROWS


cleaned_df = cleaned_df[~is_empty] # ~ flips each true and false, so empty row that returned true is now omitted from the cleaned_df

is_duplicate = cleaned_df["patient_id"].duplicated(keep="first")
duplicate_rows = cleaned_df[is_duplicate]

cleaned_df = cleaned_df[~is_duplicate]

error_rows = pd.concat([missing, empty_rows]).sort_index() # Sorts them by original index order
error_rows = pd.concat([error_rows, duplicate_rows]).sort_index()

print("### CLEANED ROWS ###")
print(cleaned_df)

print("### ERRORS ###")
print(error_rows)











# TESTING NORMAL BEHAVIOR
assert remaining_visits(2, 3) == 0
assert remaining_visits(5, 2) == 3
assert remaining_visits(0, 0) == 0
assert cleaned_df["patient_id"].tolist() == ["P001", "P002", "P003", "P004", "P005", "P006", "P007", "P008", "P009", "P010", "P011"]

# TESTING ERRORS
with pytest.raises(ValueError, match="negative count"):
    remaining_visits(-1, 0)


with pytest.raises(ValueError, match="invalid type"):
    remaining_visits(2, False)
