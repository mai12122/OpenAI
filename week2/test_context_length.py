import sys
import os

# Add local directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from llm import LLMService, ContextLengthError, InvalidRequestError, ConfigurationError

# 1. Test _classify_error
print("--- Testing _classify_error ---")

# Mock exception class representing OpenAI BadRequestError/InvalidRequestError
class MockBadRequestError(Exception):
    pass

# Case A: context length in message
exc1 = MockBadRequestError("This request has exceeded the context length of 8192 tokens.")
res1 = LLMService._classify_error(exc1)
print(f"Classified '{exc1}' as: {type(res1).__name__}")
assert isinstance(res1, ContextLengthError)

# Case B: maximum context in message
exc2 = MockBadRequestError("Maximum context length reached.")
res2 = LLMService._classify_error(exc2)
print(f"Classified '{exc2}' as: {type(res2).__name__}")
assert isinstance(res2, ContextLengthError)

# Case C: generic bad request (should NOT be ContextLengthError)
exc3 = MockBadRequestError("Invalid temperature parameter value.")
res3 = LLMService._classify_error(exc3)
print(f"Classified '{exc3}' as: {type(res3).__name__}")
assert isinstance(res3, InvalidRequestError)

print("Classification tests passed successfully!")

# 2. Test retry loop behavior (bypassing retries)
print("\n--- Testing _call_with_retries terminal behavior ---")

class MockClient:
    def __init__(self):
        self.call_count = 0

    @property
    def chat(self):
        return self

    @property
    def completions(self):
        return self

    def create(self, **kwargs):
        self.call_count += 1
        raise MockBadRequestError("This request has exceeded the context length of 8192 tokens.")

service = LLMService(max_retries=3)
# Inject mock client
service._client = MockClient()
service._get_client = lambda: service._client

try:
    service.ask([{"role": "user", "content": "Hello"}])
except ContextLengthError as e:
    print(f"Caught expected ContextLengthError: {e.user_message}")
    print(f"Client called: {service._client.call_count} time(s)")
    assert service._client.call_count == 1, f"Expected 1 call (no retries), but got {service._client.call_count}"
    print("Retry bypass test passed successfully!")
except Exception as e:
    print(f"Failed: Caught unexpected error: {type(e).__name__}")
    sys.exit(1)

print("\nAll ContextLengthError verification tests passed successfully!")
