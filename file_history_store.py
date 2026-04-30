# 长期记忆保存服务
# 用户的历史对话记录服务 包括更新和返回?

from typing import Sequence
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict
from langchain_core.chat_history import BaseChatMessageHistory
import os, json, config_data as config


def get_his(session_id):
    # 通过用户ID获取对应的历史记录对象，FileChatMessageHistory对象
    return FileChatMessageHistory(session_id=session_id, file_path=config.history_file_path)

class FileChatMessageHistory(BaseChatMessageHistory):

    def __init__(self, session_id, file_path: str):
        self.file_path = file_path
        self.session_id = session_id
        self.path = os.path.join(self.file_path, self.session_id)
        os.makedirs(os.path.dirname(self.path), exist_ok=True)


    def add_messages(self, message: Sequence[BaseMessage]) -> None:
        allmessages = list(self.messages)
        allmessages.extend(message)
        serialized = [message_to_dict(m) for m in allmessages]
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(serialized, f)

    @property
    def messages(self) -> list[BaseMessage]:
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                messages_data = json.load(f)
            return messages_from_dict(messages_data)
        except FileNotFoundError:
            return []

    def clear(self) -> None:
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump([], f)

