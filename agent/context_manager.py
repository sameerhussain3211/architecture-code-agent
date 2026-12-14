
import json
from copy import deepcopy


class ContextManager:

    def __init__(
        self,
        max_tool_output_chars=12000,
        recent_tool_results=8,
        compressed_output_chars=1500,
        recent_source_calls=4,
        compressed_source_chars=600
    ):

        self.max_tool_output_chars = max_tool_output_chars
        self.recent_tool_results = recent_tool_results
        self.compressed_output_chars = compressed_output_chars

        # Retained for backward compatibility.
        # Historical source arguments are no longer compressed.

        self.recent_source_calls = recent_source_calls
        self.compressed_source_chars = compressed_source_chars

    # ==========================================
    # TRUNCATE LONG TOOL OUTPUT
    # ==========================================

    def truncate_text(self, text, limit):

        if len(text) <= limit:
            return text

        half = max(1, limit // 2)

        removed = len(text) - (half * 2)

        return (
            text[:half]
            + f"\n... {removed} characters omitted ...\n"
            + text[-half:]
        )

    # ==========================================
    # NORMALIZE MESSAGES
    # ==========================================

    def normalize_message(self, message):

        if isinstance(message, dict):

            return deepcopy(message)

        if hasattr(message, "model_dump"):

            return deepcopy(
                message.model_dump(
                    exclude_none=True
                )
            )

        raise TypeError(
            "Unsupported message type"
        )

    # ==========================================
    # ESTIMATE CONTEXT SIZE
    # ==========================================

    def estimate_characters(self, messages):

        normalized = [
            self.normalize_message(message)
            for message in messages
        ]

        return len(
            json.dumps(
                normalized,
                ensure_ascii=False
            )
        )

    # ==========================================
    # PRESERVE HISTORICAL SOURCE ARGUMENTS
    # ==========================================

    def compress_source_arguments(self, messages):

        """
        Retained for backward compatibility.

        Historical source arguments must remain intact.

        Replacing source code with compression markers
        can cause the language model to reproduce those
        markers in subsequent file-writing operations.
        """

        return messages

    # ==========================================
    # PREPARE MESSAGES FOR THE LLM
    # ==========================================

    def prepare_messages(self, messages):

        # Create independent copies to ensure the original
        # conversation history is never modified.

        prepared = [
            self.normalize_message(message)
            for message in messages
        ]

        # Identify tool result messages.

        tool_indices = [
            index
            for index, message in enumerate(prepared)
            if message.get("role") == "tool"
        ]

        # Preserve more detail in recent tool results.

        if self.recent_tool_results > 0:

            recent_indices = set(
                tool_indices[
                    -self.recent_tool_results:
                ]
            )

        else:

            recent_indices = set()

        # Compress only tool result content.

        for index in tool_indices:

            message = prepared[index]

            content = message.get("content", "")

            if not isinstance(content, str):
                continue

            if index in recent_indices:

                limit = self.max_tool_output_chars

            else:

                limit = self.compressed_output_chars

            message["content"] = self.truncate_text(
                content,
                limit
            )

        # IMPORTANT:
        # Never compress assistant tool-call arguments.
        # Preserve write_file content and edit_file
        # old_text/new_text exactly as originally supplied.
        #
        # System messages, user messages, tool-call IDs
        # and historical source arguments remain intact.

        return prepared

    # ==========================================
    # CONTEXT STATISTICS
    # ==========================================

    def get_statistics(
        self,
        original_messages,
        prepared_messages
    ):

        original_size = self.estimate_characters(
            original_messages
        )

        prepared_size = self.estimate_characters(
            prepared_messages
        )

        saved = original_size - prepared_size

        reduction = (
            saved / original_size * 100
            if original_size > 0
            else 0
        )

        return {
            "original_characters": original_size,
            "prepared_characters": prepared_size,
            "characters_saved": saved,
            "reduction_percentage": round(
                reduction,
                2
            ),
            "message_count": len(prepared_messages)
        }
