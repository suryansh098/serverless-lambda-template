"""
Login Controller Module

This module handles the login process for incoming requests. It utilizes `LoginSchema` 
to validate the login request data and runs a demo credential check. If validation fails, 
appropriate error responses are returned.

Classes:
    - LoginController: Manages the validation and authentication of login requests.

Usage:
    Instantiate the `LoginController` with the event data and process ID (pid).
    Call the `execute` method to process the login request and return the appropriate response.
"""

import hmac
import json
import logging
import os
from marshmallow import ValidationError
from utils.event_utils import EventUtils
from src.models.login_schema import LoginSchema


class LoginController:
    """
    LoginController

    Handles the login request by validating the request body and authenticating the user.

    Attributes:
        event (dict): The event data containing the login request.
        pid (str): The process ID associated with the current request.
        body (dict): The parsed body of the event, containing login credentials.

    Methods:
        _authenticate: Demo credential check; replace with a real identity provider.
        execute: Validates the request body, attempts to authenticate the user, and returns a response.
    """

    def __init__(self, event, pid) -> None:
        """
        Initializes the LoginController with the event and process ID.

        Args:
            event (dict): The event containing the login request.
            pid (str): The process ID associated with the current request.

        Initializes:
            body (dict): Parsed request body data from the event.
        """
        event_utils = EventUtils(event)
        self.body = event_utils.get_body()
        self.pid = pid

    def _authenticate(self, email: str, password: str) -> bool:
        """
        Demo only: checks the credentials against a single user configured through
        the DEMO_USER_EMAIL and DEMO_USER_PASSWORD environment variables.

        Replace this with a real identity provider (for example Amazon Cognito)
        before using the template for anything beyond local experiments.

        Returns:
            bool: True if both email and password match, False otherwise.
        """
        expected_email = os.environ.get("DEMO_USER_EMAIL")
        expected_password = os.environ.get("DEMO_USER_PASSWORD")
        if not expected_email or not expected_password:
            logging.error("DEMO_USER_EMAIL and DEMO_USER_PASSWORD must be set")
            return False

        # compare_digest takes the same time whether or not the values match
        email_ok = hmac.compare_digest(
            email.strip().lower().encode(), expected_email.strip().lower().encode()
        )
        password_ok = hmac.compare_digest(password.encode(), expected_password.encode())
        return email_ok and password_ok

    def execute(self):
        """
        Main method to execute the login process.

        This method validates the incoming request body using the `LoginSchema`.
        If validation passes, it attempts to authenticate the user. Depending on
        the outcome of the authentication, it returns a success or failure response.

        Returns:
            dict: A dictionary containing the HTTP status code and response body.
        """
        try:
            credentials = LoginSchema().load(self.body)
        except ValidationError as ve:
            logging.info("Login request failed validation: %s", list(ve.messages))
            return {
                "statusCode": 422,
                "body": json.dumps({"message": "Invalid request", "errors": ve.messages}),
            }

        if self._authenticate(credentials["email"], credentials["password"]):
            return {
                "statusCode": 200,
                "body": json.dumps({"message": "Login successful!"}),
            }

        return {
            "statusCode": 403,
            "body": json.dumps({"message": "Either email or password is incorrect!"}),
        }
