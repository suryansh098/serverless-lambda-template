# Serverless Lambda Template

[![tests](https://github.com/suryansh098/serverless-lambda-template/actions/workflows/tests.yml/badge.svg)](https://github.com/suryansh098/serverless-lambda-template/actions/workflows/tests.yml)

This repository provides a **Serverless** template for building Lambda-based APIs with schema validation and structured controller logic. It includes utilities for handling event data, routing requests, and validating user inputs using Marshmallow.

## Table of Contents

- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Event Handling](#event-handling)
- [Validation](#validation)
- [Testing](#testing)
- [Contributing](#contributing)

## Project Structure

```
serverless-lambda-template/
├── handler.py              # Lambda entry point: routes the request to a controller
├── src/
│   ├── routes.py           # path regex → {HTTP method: controller}
│   ├── controllers/        # one class per endpoint
│   ├── models/             # Marshmallow request schemas
│   ├── cron_jobs/          # scheduled handlers
│   └── mocks/              # test fixtures
├── utils/event_utils.py    # helpers for API Gateway events
├── test/                   # unittest suite, run in CI
└── serverless.yml          # Serverless Framework config (Python 3.12)
```

## Installation

To use this template, clone the repository and install dependencies:

```bash
git clone https://github.com/suryansh098/serverless-lambda-template.git
cd serverless-lambda-template
pip install -r requirements.txt
```

## Usage

### Event Handling

The `handler.py` serves as the main entry point for processing Lambda events. It delegates requests to controllers based on routes defined in `src/routes.py`.

### Request Validation

`Marshmallow` is used for request validation. Input schemas are defined in `src/models/` and are used by the controllers to validate incoming requests.

### Routes

Routes are defined in `src/routes.py`, mapping resource paths to their respective controllers.

### Responses

| Case | Status |
|---|---|
| Unknown path | 404 |
| Known path, unsupported method | 405 |
| Missing or invalid JSON body | 400 |
| Body fails schema validation | 422, with per-field errors |

Request bodies are never logged, because they can contain credentials.

### Example: login (demo only)

`POST /user/login/` shows the full flow: schema validation in `LoginSchema`, then a credential check in `LoginController`. The check compares against one demo user from environment variables, using a constant-time comparison:

```bash
export DEMO_USER_EMAIL=test@gmail.com
export DEMO_USER_PASSWORD=strongpassword
```

It exists to show the controller pattern, not to be used as real authentication. Replace `_authenticate` with Amazon Cognito or your own user store before deploying.

## Testing

Tests live in `test/` and run on every push through GitHub Actions. To run them locally:

```bash
python -m unittest discover -s test -t . -v
```

## Contributing

If you'd like to contribute, please fork the repository and submit a pull request. Issues and bug reports are welcome!
