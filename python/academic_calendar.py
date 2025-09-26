"""
This script takes a downloaded csv from https://registrar.uoregon.edu/dates-deadlines/five-year-calendar 
called "dates-deadlines.csv" stored in the "data" folder and cleans it to be used in the dashboard
"""
import pandas as pd

# read source csv
dates_deadlines = pd.read_csv("./data/dates-deadlines.csv")

# dates from wayback machine
archived_dates = pd.DataFrame(data=[("2024-01-08", "202302"),
                                    ("2024-04-01", "202303"),
                                    ("2024-06-23", "202304")],
                              columns=["classes_begin", "term"])

# filter for undergraduate academic term
undergraduate = dates_deadlines[dates_deadlines["Student Level"].str.lower().str.contains("undergraduate") & dates_deadlines["Deadline"].str.lower().str.contains("classes begin")].reset_index()
undergraduate = undergraduate[["Date Start", "Term"]].rename(columns = {"Date Start" : "classes_begin", "Term" : "term"})

# concat
undergraduate = pd.concat([archived_dates, undergraduate])

# parse term
def decode_term(entry):
    entry = str(entry)
    year = entry[:4]
    quarter = entry[4:]
    quarter_dict = {(quarter == "01") : "Fall",
                     (quarter == "02") : "Winter",
                     (quarter == "03") : "Spring",
                     (quarter == "04") : "Summer"}
    if quarter != "01":
        year = str(int(year) + 1)
    return quarter_dict[True] + " " + year

undergraduate["term"] = undergraduate["term"].apply(decode_term)

# write csv
undergraduate.to_csv("./data/undergraduate_term_calendar.csv", index = False)