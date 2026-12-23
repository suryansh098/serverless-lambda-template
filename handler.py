"""
Handler Module

This module provides the main event handler function that processes incoming API events,
extracts relevant request data (like resource and request type), and routes the request 
to the appropriate controller for execution. The controller is dynamically loaded based 
on predefined routes, and if no matching controller is found, a 404 response is returned.

It leverages utility functions to parse the event and manage request types and paths.

Usage:
    The `handle(event, context)` function should be invoked as part of an AWS Lambda function,
    or similar serverless architecture, to process incoming requests and route them appropriately.
"""

import re
import json
import logging
import importlib
from utils.event_utils import EventUtils
from src.routes import ROUTES

logging.getLogger().setLevel(logging.INFO)


def get_controller(resource: str, request_type: str):
    """
    Retrieves the appropriate controller class for the provided resource and request type.

    Args:
        resource (str): The API resource (e.g., endpoint path) to match against the routes.
        request_type (str): The HTTP method (e.g., GET, POST) used for the request.

    Returns:
        tuple: (controller name or None, whether any route matched the resource).
    """
    for pattern, methods in ROUTES.items():
        if re.fullmatch(pattern, str(resource)):
            return methods.get(request_type), True
    return None, False


def _error(status_code: int, message: str) -> dict:
    return {"statusCode": status_code, "body": json.dumps({"message": message})}


def handle(event: dict, context) -> dict:
    """
    Main handler function that processes an event and routes it to the appropriate controller.

    Args:
        event (dict): The event object received by the API handler, typically containing request data.
        context (object): The context object provided by AWS Lambda, containing runtime information.

    Returns:
        dict: The response object, containing a status code and body.
    """
    event_utils = EventUtils(event)
    pid = context.aws_request_id

    try:
        resource = event_utils.get_resource()
        request_type = event_utils.get_request_type()
    except ValueError:
        return _error(400, "Malformed request")

    # Log the route only: the body can contain credentials
    logging.info("%s %s pid=%s", request_type, resource, pid)

    controller, route_found = get_controller(resource=resource, request_type=request_type)
    if not route_found:
        return _error(404, "Resource not found!")
    if not controller:
        return _error(405, "Method not allowed")

    # Dynamically import and instantiate the controller class
    module = importlib.import_module(
        "src.controllers." + controller.lower() + "_controller"
    )
    class_ = getattr(module, controller + "Controller")

    try:
        response = class_(event, pid).execute()
    except (ValueError, json.JSONDecodeError):
        return _error(400, "Request body is missing or not valid JSON")

    logging.info("Responded %s pid=%s", response.get("statusCode"), pid)
    return response
