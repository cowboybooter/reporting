"""
This script takes a downloaded csv from https://registrar.uoregon.edu/dates-deadlines/five-year-calendar 
called "dates-deadlines.csv" stored in the "data" folder and cleans it to be used in the dashboard
"""
import pandas as pd

dates_deadlines = pd.read_csv("./data/dates-deadlines.csv")

undergraduate = dates_deadlines[dates_deadlines["Student Level"].str.lower().str.contains("undergraduate") & dates_deadlines["Deadline"].str.lower().str.contains("classes begin")].reset_index()
undergraduate = undergraduate[["Date Start", "Term"]].rename(columns = {"Date Start" : "classes_begin", "Term" : "term"})
undergraduate.to_csv("./data/undergraduate_term_calendar.csv", index = False)