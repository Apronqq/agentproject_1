# 知识库更新主程序,web页面前端
# 基于streamlit实现文件上传功能


# 由于streamlit 自身的刷新机制 当页面组件发生变化时会重新运行整个脚本 导致一些状态丢失 需要使用st.session_state来保存状态
# st.session_state是一个字典数据 可以用来保存一些变量的值 在页面刷新时不会丢失 适合用来保存一些需要跨组件共享的状态信息
import streamlit as st

st.title("知识库更新")

loader = st.file_uploader(" upload only one txt file",
                 type=["txt"],
                 accept_multiple_files=False # 仅支持上传一个文件
                )

from knowledge_base import KnowledgeBaseService

# 将service 对象保存在st.session_state中 以便在页面刷新时仍然可以访问
if "service" not in st.session_state:
    st.session_state["service"] = KnowledgeBaseService()


if loader is not None:
    st.subheader("上传的文件内容预览")
    st.write("文件名:", loader.name)
    st.write("文件类型:", loader.type)
    st.write("文件大小:", loader.size, "bytes")
    # 读取文件内容并显示
    file_content = loader.getvalue().decode("utf-8")  # 假设文件是文本文件，使用utf-8编码
    st.text_area("文件内容", value=file_content, height=100)

    with st.spinner("正在上传文件到知识库..."):
        import time
        time.sleep(1)  # 模拟上传过程中的等待时间
        service = st.session_state["service"]  # 从session_state中获取service对象
        res = service.upload_by_str(file_content, loader.name)  # 将文件内容上传到知识库中，文件名作为标识符
        st.write("上传结果:" + res)
