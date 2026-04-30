# 配置文件服务

md5_path = "./md5/md5.txt"  # 存储MD5值的文件路径

# chroma向量库配置
collection_name = "rag"  # 向量库的名称
persist_directory = "./chroma_db"  # 向量库的持久化目录

#splitter配置
chunk_size = 1000  # 每个文本块的最大长度，单位为字符
chunk_overlap = 100  # 文本块之间的重叠长度，单位为字符
separators = ["\n\n", "\n", ".", "!", "?", ",", " ", ""]  # 文本块的分割依据，按照自然段落、句子、单词等层次结构进行分割

# history配置
history_file_path = "./history"  # 存储历史记录的文件路径

# vector store配置
embedding_model = "text-embedding-v4"  # 用于将文本转换为向量的嵌入模型
search_kwargs_k = 2  # 向量检索时返回的最相似的Document数量

# model配置
model_name = "qwen3-max"  # 使用的语言模型名称

#user config
user_config = {
    "configurable": {
        "session_id": "usr1"
    }
}
