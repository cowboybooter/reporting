# sample_unit_test for events.py written by ChatGPT. 
# needs to be fixed

import unittest
import pandas as pd
import numpy as np
import json
from unittest.mock import patch
from pandas._testing import assert_frame_equal

# import the functions you want to test
from mymodule import query_events

class TestQueryEvents(unittest.TestCase):
    
    def setUp(self):
        # set up variables that will be used in the tests
        self.cal_id = 'abc123'
        self.year = 2022
    
    @patch('requests.get')
    def test_query_events_success(self, mock_get):
        # set up mock response
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = [{'id': '12345', 'name': 'event1'}]
        # call the function and get the result
        result = query_events(self.cal_id, self.year)
        # set up the expected result
        expected = pd.DataFrame([{'id': '12345', 'name': 'event1'}])
        # assert that the result and the expected result are equal
        assert_frame_equal(result, expected)
        
    @patch('requests.get')
    def test_query_events_status_code_not_200(self, mock_get):
        # set up mock response
        mock_get.return_value.status_code = 404
        # call the function and expect an exception to be raised
        with self.assertRaises(Exception):
            query_events(self.cal_id, self.year)
        
    @patch('requests.get')
    def test_query_events_empty_response(self, mock_get):
        # set up mock response
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = []
        # call the function and expect None to be returned
        result = query_events(self.cal_id, self.year)
        self.assertIsNone(result)
        
    @patch('requests.get')
    def test_query_events_nan_events(self, mock_get):
        # set up mock response
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = [{'id': '12345', 'name': 'event1', 'events': None}]
        # call the function and get the result
        result = query_events(self.cal_id, self.year)
        # set up the expected result
        expected = pd.DataFrame([{'id': '12345', 'name': 'event1'}])
        # assert that the result and the expected result are equal
        assert_frame_equal(result, expected)
        
    @patch('requests.get')
    def test_query_events_non_nan_events(self, mock_get):
        # set up mock response
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = [{'id': '12345', 'name': 'event1', 'events': [{'id': '1111', 'name': 'session1'}, {'id': '2222', 'name': 'session2'}]}]
        # call the function and get the result
        result = query_events(self.cal_id, self.year)
        # set up the expected result
        expected = pd.DataFrame([{'id': '12345', 'name': 'event1', 'id.0': '1111', 'name.0': 'session1', 'id.1': '2222', 'name.1': 'session2'}])
        # assert that the result and the expected result are equal
        assert_frame_equal(result, expected)
        
if __name__ == '__main__':
    unittest.main()
