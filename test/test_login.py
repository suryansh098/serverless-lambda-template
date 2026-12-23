"""
TestLogin Module

This module contains unit tests for the login functionality. It creates a mock event
and context and calls the `handle` function to simulate login behavior. The tests ensure
the expected status code for valid and invalid credentials, bad bodies,
unknown routes and unsupported methods.

Classes:
    - EventContext: Creates a mock event containing the request details for the login process.
    - Context: Represents a mock AWS Lambda context object for testing.
    - TestLogin: Contains unit tests for the login functionality.

Usage:
    Use `TestLogin` to execute tests on the login handler and ensure proper behavior.
"""

from unittest import TestCase, mock
import os
import sys
import json
import warnings
from handler import handle

# Adjusting the import path to include the parent directory for the handler module
test_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, test_path + "/../")


def ignore_warnings(test_func):
    """Decorator to filter out the warnings in tests
    Args:
        test_func (func): any test function
    """

    def do_test(self, *args, **kwargs):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", ResourceWarning)
            test_func(self, *args, **kwargs)

    return do_test


USER_ID = 1000


class EventContext:
    """
    EventContext

    This class simulates the event object passed to the AWS Lambda handler function.
    It represents a login request event.

    Attributes:
        event (dict): The event object simulating the login request.
    """

    def __init__(self):
        """
        Initializes the EventContext with a predefined POST login request.

        The request contains:
            - Path: "/user/login/"
            - HTTP method: POST
            - Headers: Mock origin header
            - Request context: Simulated user ID
            - Body: Encoded JSON object with email and password
        """
        self.event = {
            "resource": "/user/login/",
            "path": "/user/login/",
            "httpMethod": "POST",
            "headers": {"origin": "https://google.com/"},
            "multiValueHeaders": None,
            "requestContext": {"authorizer": {"user_id": USER_ID}},
            "pathParameters": None,
            "queryStringParameters": None,
            "body": json.dumps(
                {"email": "test@gmail.com", "password": "strongpassword"}
            ),
        }


class Context:
    """
    Context

    Simulates the AWS Lambda context object for testing purposes.

    Attributes:
        aws_request_id (str): The unique request ID for the Lambda function invocation.
    """

    def __init__(self, aws_request_id) -> None:
        """
        Initializes the Context with an AWS request ID.

        Args:
            aws_request_id (str): The AWS request ID passed during the Lambda invocation.
        """
        self.aws_request_id = aws_request_id


def login_event(body, method="POST", path="/user/login/"):
    """Builds an API Gateway event for the login route."""
    event = EventContext().event
    event["httpMethod"] = method
    event["path"] = event["resource"] = path
    event["body"] = body if body is None or isinstance(body, str) else json.dumps(body)
    return event


@mock.patch.dict(
    os.environ,
    {"DEMO_USER_EMAIL": "test@gmail.com", "DEMO_USER_PASSWORD": "strongpassword"},
)
class TestLogin(TestCase):
    """Tests the login route end to end through the Lambda handler."""

    def call(self, event):
        return handle(event, Context("from_integration_testcase"))

    @ignore_warnings
    def test_login_succeeds_with_demo_credentials(self):
        response = self.call(EventContext().event)
        self.assertEqual(response["statusCode"], 200)

    def test_email_is_case_insensitive(self):
        event = login_event({"email": "Test@Gmail.com", "password": "strongpassword"})
        self.assertEqual(self.call(event)["statusCode"], 200)

    def test_wrong_password_is_rejected(self):
        event = login_event({"email": "test@gmail.com", "password": "wrong"})
        self.assertEqual(self.call(event)["statusCode"], 403)

    def test_other_email_with_right_password_is_rejected(self):
        event = login_event({"email": "someone@else.com", "password": "strongpassword"})
        self.assertEqual(self.call(event)["statusCode"], 403)

    def test_missing_field_returns_422(self):
        response = self.call(login_event({"email": "test@gmail.com"}))
        self.assertEqual(response["statusCode"], 422)
        self.assertIn("password", json.loads(response["body"])["errors"])

    def test_empty_body_returns_400(self):
        self.assertEqual(self.call(login_event(None))["statusCode"], 400)

    def test_invalid_json_returns_400(self):
        self.assertEqual(self.call(login_event("{not json"))["statusCode"], 400)

    def test_unknown_route_returns_404(self):
        event = login_event({}, path="/user/login/extra")
        self.assertEqual(self.call(event)["statusCode"], 404)

    def test_wrong_method_returns_405(self):
        self.assertEqual(self.call(login_event({}, method="GET"))["statusCode"], 405)

    @mock.patch.dict(os.environ, {"DEMO_USER_EMAIL": "", "DEMO_USER_PASSWORD": ""})
    def test_login_fails_closed_without_demo_user(self):
        self.assertEqual(self.call(EventContext().event)["statusCode"], 403)
