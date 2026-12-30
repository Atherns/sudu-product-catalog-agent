from agent.middleware import ModelCallLoggingMiddleware

middleware = ModelCallLoggingMiddleware()

print("Middleware imported successfully!")

print(
    "Synchronous wrapper:",
    callable(middleware.wrap_model_call)
)

print(
    "Asynchronous wrapper:",
    callable(middleware.awrap_model_call)
)