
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
        self.recent_source_calls = recent_source_calls
        self.compressed_source_chars = compressed_source_chars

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

    def normalize_message(self, message):

        if isinstance(message, dict):
            return deepcopy(message)

        if hasattr(message, "model_dump"):
            return message.model_dump(
                exclude_none=True
            )

        raise TypeError(
            "Unsupported message type"
        )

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

    def compress_source_arguments(self, messages):

        completed_calls = set()

        for message in messages:

            if message.get("role") == "tool":

                call_id = message.get(
                    "tool_call_id"
                )

                if call_id:
                    completed_calls.add(call_id)

        source_calls = []

        for message in messages:

            if message.get("role") != "assistant":
                continue

            for tool_call in (
                message.get("tool_calls") or []
            ):

                function = tool_call.get(
                    "function", {}
                )

                tool_name = function.get("name")

                if tool_name not in (
                    "write_file",
                    "edit_file"
                ):
                    continue

                if tool_call.get("id") not in completed_calls:
                    continue

                source_calls.append(tool_call)

        if self.recent_source_calls > 0:

            older_calls = source_calls[
                :-self.recent_source_calls
            ]

        else:

            older_calls = source_calls

        for tool_call in older_calls:

            function = tool_call["function"]

            try:

                arguments = json.loads(
                    function["arguments"]
                )

            except (
                KeyError,
                TypeError,
                json.JSONDecodeError
            ):

                continue

            if not isinstance(arguments, dict):
                continue

            if function["name"] == "write_file":

                fields = ["content"]

            else:

                fields = [
                    "old_text",
                    "new_text"
                ]

            modified = False

            for field in fields:

                value = arguments.get(field)

                if not isinstance(value, str):
                    continue

                if len(value) <= self.compressed_source_chars:
                    continue

                marker = (
                    "[Historical tool argument omitted: "
                    f"{len(value)} characters. "
                    "This is a compressed record, "
                    "not executable source code. "
                    "Consult the tool result for the "
                    "operation outcome. Use read_file "
                    "if current file contents are needed.]"
                )

                if len(marker) < len(value):

                    arguments[field] = marker
                    modified = True

            if modified:

                function["arguments"] = json.dumps(
                    arguments,
                    ensure_ascii=False,
                    separators=(",", ":")
                )

        return messages

    def prepare_messages(self, messages):

        prepared = [
            self.normalize_message(message)
            for message in messages
        ]

        tool_indices = [
            index
            for index, message in enumerate(prepared)
            if message.get("role") == "tool"
        ]

        if self.recent_tool_results > 0:

            recent_indices = set(
                tool_indices[
                    -self.recent_tool_results:
                ]
            )

        else:

            recent_indices = set()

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

        prepared = self.compress_source_arguments(
            prepared
        )

        return prepared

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
