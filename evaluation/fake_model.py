
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatResult, ChatGeneration


class ToolCallingFakeModel(BaseChatModel):
    """A fake chat model that supports simulated tool calls."""

    responses: list[AIMessage]
    response_index: int = 0

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(
        self,
        messages,
        stop=None,
        run_manager=None,
        **kwargs,
    ):
        if self.response_index >= len(self.responses):
            raise RuntimeError("No more fake model responses available.")

        response = self.responses[self.response_index]
        self.response_index += 1

        return ChatResult(
            generations=[
                ChatGeneration(message=response)
            ]
        )

    @property
    def _llm_type(self):
        return "tool-calling-fake-model"
