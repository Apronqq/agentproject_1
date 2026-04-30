# RAG 主逻辑程序
# 向量库检索器; 历史对话实例; 提示词构建; chain链组合; 实现问答效果

from vector_stores import VectorStoreService
from file_history_store import get_his
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableWithMessageHistory, RunnablePassthrough, RunnableLambda
from langchain_core.documents import Document
import config_data as config

class RagService:
    def __init__(self):
        # 向量库检索器
        self.retriever = VectorStoreService().get_retriever()

        # 模型和输出解析器
        self.model = ChatTongyi(model=config.model_name)
        self.parser = StrOutputParser()

        # 提示词构建
        self.prompts = ChatPromptTemplate.from_messages(
            [
                ("system", "根据历史对话信息和已提供的资料为主，回答用户提问。资料如下{content}。\n 历史对话记录如下"),
                MessagesPlaceholder("history"),
                ("human", "回答如下问题：{question}")
            ]
        )

        self.chain = self.__get_chain()

    def __get_chain(self):

        # 检索出的文档列表格式化为str形式
        def format_func(doc: list[Document]):
            if not doc:
                return "没有找到相关资料"
            texts = "["
            for r in doc:
                texts += r.page_content + "\n"
            texts += "]"
            return texts


        # 普通chain链组合
        # 首先 prompt需要dict类型参数,而retriever的输入是用户问题字符串str，
        # 所以需要用RunnablePassthrough把用户问题传递给retriever进行检索，
        # retriever的输出结果list[Document]又需要格式化成dict类型才能传入prompt

        # RunnablePassthrough.assign用法：参数中的新形参会append到原有输入参数中，作为新的输入传递给下一个组件;作为dict 用于给字典添加新字段
        from operator import itemgetter
        basechain =(RunnablePassthrough.assign(content=itemgetter("question") | self.retriever | format_func)
                    | self.prompts | self.model | self.parser)


        # 增强历史对话记忆的chain组合
        his_chain = RunnableWithMessageHistory(
            basechain, # 被增强的基础链
            get_his, # 通过会话ID获取对应的历史记录对象的函数 FileChatMessageHistory对象
            input_messages_key="question", # 用户输入在模板中的占位符
            history_messages_key="history" # 历史对话信息在模板中的占位符
        )
        return his_chain


"""
test code
res = RagService().chain.invoke({"question": "给出'飞快'的四字近义词5个"}, config.user_config)
print(res)
"""

