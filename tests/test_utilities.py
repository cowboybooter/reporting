import pytest
from python.utilities import question_mapping_to_column_name


def test_util_question_mapping_to_column_name():
    question_mappings =  {'36388': {'label': 'Are you', 'options': ['Undergraduate', 'Graduate', 'Faculty', 'Staff', 'Other']}, 
                          '36389': {'label': 'UO ID Number (or NA)'}, 
                          '36390': {'label': 'Brief description of the topic you would like to discuss.'}, 
                          '37260': {'label': 'Would you like to meet in person or via Zoom?', 'options': ['In person at the NEW Data Services Help Desk (Knight Library)', 'Over Zoom']}, '36391': {'label': 'Department, course number or lab'}, 
                          '36392': {'label': 'Send occasional announcements of future workshops and services?', 'options': ['Yes', 'No']}, 
                          '28481': {'label': 'Are you?', 'options': ['Undergraduate', 'Graduate', 'Faculty', 'Staff', 'Other']}, 
                          '28482': {'label': 'UO ID Number (or NA)'}, 
                          '28483': {'label': 'Brief description of the topic you would like to discuss.  '}, 
                          '28484': {'label': 'Course Number (If not for a class please describe project):'}, 
                          '28485': {'label': 'Send occasional announcements of future workshops and services? (yes/no)', 'options': ['Yes', 'No']}}
    mapping_info = question_mapping_to_column_name(question_mappings)
    print(f"mapping info: {mapping_info}")
    column_name_map = mapping_info["map"]
    duplicates = mapping_info["duplicates"]
    assert list(column_name_map.keys()) == ["q36388", "q36389", "q36390", "q37260", "q36391", "q36392", "q28481", "q28482", "q28483", "q28484", "q28485"]
    assert column_name_map == {
        "q36388" : "universityAffiliation",
        "q36389" : "consulteeID",
        "q36390" : "description",
        "q37260" : "inPerson",
        "q36391" : "courseOrDept",
        "q36392" : "subscribed",
        "q28481" : "universityAffiliation",
        "q28482" : "consulteeID",
        "q28483" : "description",
        "q28484" : "description", # course or deptartment or description
        "q28485" : "subscribed"
    }
    assert duplicates == {
        "universityAffiliation" : {"count" : 2, "question_ids" : ["q36388", "q28481"]},
        "consulteeID" : {"count" : 2, "question_ids" : ["q36389", "q28482"]},
        "description" : {"count" : 3, "question_ids" : ["q36390","q28483","q28484"]},
        "inPerson" : {"count" : 1, "question_ids" : ["q37260"]},
        "courseOrDept" : {"count" : 1 , "question_ids" : ["q36391"]},
        "subscribed" : {"count" : 2, "question_ids" : ["q36392", "q28485"]}
    }