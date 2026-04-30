# 向量库储存服务
# 通过此文件获取向量检索器retriever，利用此方法可以将检索入链
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_chroma import Chroma
import config_data as config

class VectorStoreService(object):
    def __init__(self):
        self.chroma = Chroma(
            collection_name= config.collection_name, # 向量库的名称，可以根据需要自定义
            embedding_function=DashScopeEmbeddings(model=config.embedding_model), # 用于将文本转换为向量的嵌入模型
            persist_directory=config.persist_directory # 向量库的持久化目录，指定了向量库数据存储的位置
        )

    def get_retriever(self):
        return self.chroma.as_retriever(search_kwargs={"k": config.search_kwargs_k})
