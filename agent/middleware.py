import logging

from langchain.agents.middleware import AgentMiddleware


logger = logging.getLogger(__name__)


class ModelCallLoggingMiddleware(AgentMiddleware):
    """
    Middleware that logs model requests and responses.
    """

    def wrap_model_call(self, request, handler):
        """Intercept synchronous model calls."""

        logger.info("Middleware: Sending request to model.")

        response = handler(request)

        logger.info("Middleware: Model response received.")

        return response

    async def awrap_model_call(self, request, handler):
        """Intercept asynchronous model calls."""

        logger.info("Middleware: Sending asynchronous request to model.")

        response = await handler(request)

        logger.info("Middleware: Asynchronous model response received.")

        return response