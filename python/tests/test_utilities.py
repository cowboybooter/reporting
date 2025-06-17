import pytest
from utilities import question_mapping_to_column_name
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
    
    column_name_map = question_mapping_to_column_name()
    assert list(column_name_map.keys()) == ["q36388", "q36389", "q36390", "q37260", "q36391", "q36392", "q28481", "q28482", "q28483", "q28484", "q28485"]
    assert column_name_map == {
        "q36388" : "univeristyAffiliation",
        "q36389" : "consulteeID",
        "q36390" : "description",
        "q37260" : "inPerson",
        "q36391" : "courseOrDept",
        "q36392" : "subscribed",
        "q28481" : "univeristyAffiliation",
        "q28482" : "consulteeID",
        "q28483" : "description",
        "q28484" : "courseOrDept", # course or deptartment or description
        "q28485" : "subscribed"
    }