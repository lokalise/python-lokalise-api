.. index:: Exception handling

Exception handling
==================

The SDK provides a common base exception, ``lokalise.errors.base.ClientError``,
as well as API-specific exceptions for handling errors returned by
the Lokalise APIs.

Expert API exceptions
---------------------

Learn more about Expert API error codes in the
`official documentation <https://developers.lokalise.com/reference/api-errors>`_.

The Expert API client may raise the following exceptions:

* ``lokalise.errors.expert.ClientHTTPError`` - base exception for Expert API HTTP errors. Also raised when no specific exception class is defined for the returned HTTP status code.
* ``lokalise.errors.expert.BadRequest`` (400) - the request is invalid, often due to a missing or incorrect parameter.
* ``lokalise.errors.expert.Unauthorized`` (401) - the API token is invalid or missing.
* ``lokalise.errors.expert.Forbidden`` (403) - the authenticated user does not have sufficient permissions to perform the requested action.
* ``lokalise.errors.expert.NotFound`` (404) - the requested endpoint or resource cannot be found.
* ``lokalise.errors.expert.MethodNotAllowed`` (405) - the HTTP method is not supported by the endpoint.
* ``lokalise.errors.expert.NotAcceptable`` (406) - the submitted resource is malformed.
* ``lokalise.errors.expert.Conflict`` (409) - the request conflicts with another request.
* ``lokalise.errors.expert.ContentTooLarge`` (413) - the request payload exceeds the allowed size.
* ``lokalise.errors.expert.Locked`` (423) - the API token is being used simultaneously in multiple requests.
* ``lokalise.errors.expert.TooManyRequests`` (429) - the API rate limit has been exceeded.
* ``lokalise.errors.expert.ServerError`` (500) - an internal server error occurred.
* ``lokalise.errors.expert.BadGateway`` (502) - an invalid response was received from an upstream server.
* ``lokalise.errors.expert.ServiceUnavailable`` (503) - the service is temporarily unavailable.
* ``lokalise.errors.expert.GatewayTimeout`` (504) - an upstream server did not respond in time.

All Expert API HTTP exceptions inherit from ``ClientHTTPError``,
which in turn inherits from ``ClientError``.

Handling Expert API exceptions
------------------------------

Import the corresponding exception class from ``lokalise.errors.expert``
to handle a specific Expert API error:

.. code-block:: python

    from lokalise.errors.expert import BadRequest

    try:
        project = client.project("invalid")
    except BadRequest as e:
        print("=== Lokalise API Error ===")
        print("Type:", type(e).__name__)
        print("Status code:", e.status_code)
        print("Message:", e.message)
        print("Headers:", e.headers)
        print("Raw text:", e.raw_text)

        if e.parsed:
            print("--- Parsed error ---")
            print("Parsed status:", e.parsed.status)
            print("Parsed message:", e.parsed.message)
            print("Parsed reason:", e.parsed.reason)
            print("Parsed code:", e.parsed.code)
            print("Parsed details:", e.parsed.details)

To handle any Expert API HTTP error regardless of its status code,
catch ``ClientHTTPError`` instead:

.. code-block:: python

    from lokalise.errors.expert import ClientHTTPError

    try:
        project = client.project("invalid")
    except ClientHTTPError as e:
        print(e.status_code, e.message)

To catch any SDK-specific exception, regardless of the API being used,
catch the common base exception:

.. code-block:: python

    from lokalise.errors.base import ClientError

    try:
        project = client.project("invalid")
    except ClientError as e:
        print(e)

Expert API rate limits
----------------------

Access to Expert API endpoints is limited to 6 requests per second.
This limit is applied per API token and per IP address.

If you exceed the rate limit, the API returns an HTTP 429 status code,
and the SDK raises a ``lokalise.errors.expert.TooManyRequests`` exception.

When retrying rate-limited requests, we recommend using an exponential
backoff mechanism with a limited number of retries.