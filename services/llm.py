from anthropic import (
    Anthropic,
    APITimeoutError,
    APIConnectionError,
    InternalServerError,
    AuthenticationError,
    RateLimitError,
    BadRequestError
)
from config import API_KEY, MODEL, MAX_TOKENS, CALL_TIMEOUT_SECONDS

if not API_KEY:
    raise ValueError("Api key was not found. check .env")

client = Anthropic(
    api_key=API_KEY,
    timeout=CALL_TIMEOUT_SECONDS,
    max_retries=0
)


def generate_response(system_prompt: str, user_prompt: str):
    try:
        response = client.messages.create(
            model = MODEL,
            max_tokens = MAX_TOKENS,
            system = system_prompt,
            messages=[
                {
                    "role" : "user",
                    "content" : user_prompt
                }
            ]
        )
        return {
            "success": True,
            "response": response,
            "error" : None,
            "retryable": False
        }
    except AuthenticationError:
        return {
            "success": False,
            "response": None,
            "error" : "Auth",
            "retryable": False
        }
    except APITimeoutError:
        return {
            "success": False,
            "response": None,
            "error" : "Timeout",
            "retryable": True
        }
    except APIConnectionError:
        return{
            "success": False,
            "response": None,
            "error" : "ConnectionError",
            "retryable" : True
        }
    except InternalServerError:
        return {
            "success": False,
            "response": None,
            "error" : "Server",
            "retryable" : True
        }
    except RateLimitError:
        return{
            "success": False,
            "response": None,
            "error" : "Ratelimit",
            "retryable" : True
        }
    except BadRequestError as e:
        error_message = str(e).lower()

        if "credit balance" in error_message or "billing" in error_message:
            error_type = "Billing"
        else:
            error_type = "BadRequest"

        return {
            "success": False,
            "response": None,
            "error": error_type,
            "retryable": False
        } 
    except Exception:
        return {
            "success": False,
            "response": None,
            "error" : "Unknown",
            "retryable" : False
        }
