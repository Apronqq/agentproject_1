# 知识库更新基础服务


# 1. MD5的使用 包括  检查MD5字符串、保存MD5字符串、获取MD5字符串
# MD5作用：用于检查传入的文件是否与之前保存的文件相同，如果相同则不需要更新知识库，节省资源和时间。
import config_data as config
import hashlib
import os
# 检查传入文件的MD5值是否与指定MD5文件中的值匹配
def check_md5(md5_str:str):
    if not os.path.exists(config.md5_path):
        open(config.md5_path, "w").close()  # 创建空的MD5文件
        return False
    else:
        for line in open(config.md5_path, "r").readlines():
            if line.strip() == md5_str:  # 从MD5文件中读取每一行，并去除空白字符，比较是否与传入的MD5值匹配
                return True
    return False

# 保存传入文件的MD5值到指定MD5文件
def save_md5(md5_str:str):
    with open(config.md5_path, "a") as f:  # 以追加模式打开MD5文件，将传入的MD5值写入文件中，每个MD5值占一行
        f.write(md5_str + "\n")

# 获取传入字符串的MD5值
def get_string_md5(inp_str:str):
    # 将传入的字符串编码为UTF-8格式的字节串，并计算其MD5值，返回一个十六进制字符串表示的MD5值 长度固定为32个字符
    return hashlib.md5(inp_str.encode("utf-8")).hexdigest()


#2. 知识库更新 向量存储
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime

class KnowledgeBaseService(object):
    def __init__(self):
        # 向量存储的Chroma实例数据库
        self.chroma = Chroma(
            collection_name=config.collection_name, # 向量库的名称，可以根据需要自定义
            embedding_function=DashScopeEmbeddings(model="text-embedding-v4"), # 用于将文本转换为向量的嵌入模型
            persist_directory=config.persist_directory # 向量库的持久化目录，指定了向量库数据存储的位置
        )
        # 文档分割器实例
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size, # 每个文本块的最大长度，单位为字符
            chunk_overlap=config.chunk_overlap, # 文本块之间的重叠长度，单位为字符
            separators=config.separators, # 文本块的分割依据，按照自然段落、句子、单词等层次结构进行分割
            length_function=len # 计算文本块长度的函数，默认为len函数，即计算字符数
        )

    # 将输入的字符串存入向量库中
    def upload_by_str(self, data:str, filename):
        data_hex = get_string_md5(data)  # 获取输入字符串的MD5值
        if check_md5(data_hex):  # 检查MD5值是否已经存在
            return "数据已存在，无需更新知识库"
        else:
            save_md5(data_hex)  # 保存新的MD5值
        if len(data) > config.chunk_size:  # 如果输入字符串的长度超过分割器的chunk_size，则进行分割
            spd_data = self.splitter.split_text(data)  # 使用分割器将输入字符串分割成多个文本块，返回list[str]
        else:
            spd_data = [data]  # 要添加的文本数据列表，统一格式为list[str]，即使只有一个文本数据也需要放在列表中

        self.chroma.add_texts(
            texts=spd_data,
            # 与文本数据相关的元数据列表，每个文本对应一个元数据字典，此处包含一个键值对，键为"source"，值为filename
            metadatas=[{"source": filename, "datatime": datetime.now().strftime("%Y-%m-%d %H:%M:%S")} for _ in spd_data],
            # 每个文本数据的唯一标识符列表，此处使用filename作为标识符
            ids=[filename + str(i) for i in range(len(spd_data))]
        )
        return "知识库更新成功"








'''test func

print(get_string_md5("example_string"))  # 获取字符串的MD5值
print(check_md5("example_md5_value"))  # 检查MD5值是否存在
save_md5("example_md5_value")  # 保存MD5值
print(check_md5("example_md5_value"))  # 再次检查MD5值


service = KnowledgeBaseService()
print(service.upload_by_str("test", "test_file"))  # 将输入字符串存入向量库中，并返回更新结果
'''

