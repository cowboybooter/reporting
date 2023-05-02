# sample test for appointments query written by chat gpt-3

"""
This unit test sets up a mock response from the API for a specific year, and 
checks that the output DataFrame from the query_appointments function matches 
the expected DataFrame. You can add more tests to cover other scenarios, such as 
checking for NaN values or non-200 status codes.
"""

import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
import json
import calendar
import requests
from my_module import query_appointments

class TestQueryAppointments(unittest.TestCase):

    def setUp(self):
        self.user_ids = json.loads(config['Appointments']['stats_consulting_user_ids'])
        self.years = [2019, 2020, 2021, 2022, 2023]

    @patch.object(requests, 'get')
    def test_query_appointments(self, mock_get):
        # Define expected result
        expected_df = pd.DataFrame({
            'appointment_id': [12345],
            'user_id': [67890],
            'start_time': ['2022-01-01T09:00:00Z'],
            'end_time': ['2022-01-01T10:00:00Z'],
            'registrants': [{'registrant_id': 11111, 'name': 'John Doe'}],
            'appointment_type': ['consultation'],
            'reason': 'consultation with user',
            'client_type': ['customer'],
            'customer_id': ['C123'],
            'customer_email': ['john.doe@gmail.com'],
            'customer_phone': ['+1 555-1234'],
            'completed': [True],
            'rating': [5.0],
            'feedback': 'Great consultation!'
        })
        expected_df.set_index('appointment_id', inplace=True)

        # Set mock response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [{
            'id': 12345,
            'userId': 67890,
            'startTime': '2022-01-01T09:00:00Z',
            'endTime': '2022-01-01T10:00:00Z',
            'registrants': [{'registrantId': 11111, 'name': 'John Doe'}],
            'appointmentType': 'consultation',
            'reason': 'consultation with user',
            'clientType': 'customer',
            'customer': {
                'id': 'C123',
                'email': 'john.doe@gmail.com',
                'phone': '+1 555-1234'
            },
            'completed': True,
            'rating': 5.0,
            'feedback': 'Great consultation!'
        }]

        mock_get.return_value = mock_response

        # Call the function
        df_fixed = query_appointments(self.user_ids, 2022)

        # Assert the output matches the expected result
        pd.testing.assert_frame_equal(df_fixed, expected_df)

if __name__ == '__main__':
    unittest.main()
