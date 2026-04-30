# 项目程序页面启动
import streamlit as st
import uuid
import os
from rag import RagService
from file_history_store import get_his
import config_data as config
from langchain_core.messages import HumanMessage, AIMessage
import json

# ==========================================
# 后端接口占位符 (待实现) -> 已实现
# ==========================================

def get_session_titles_file(username: str) -> str:
    return os.path.join(config.history_file_path, f"{username}_titles.json")

def load_custom_titles(username: str) -> dict:
    file_path = get_session_titles_file(username)
    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_custom_title(username: str, session_id: str, title: str):
    titles = load_custom_titles(username)
    titles[session_id] = title
    file_path = get_session_titles_file(username)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False)

def delete_session(username: str, session_id: str):
    # 从标题映射中删除
    titles = load_custom_titles(username)
    if session_id in titles:
        del titles[session_id]
        file_path = get_session_titles_file(username)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(titles, f, ensure_ascii=False)

    # 删除长时记忆实体文件
    history_file = os.path.join(config.history_file_path, session_id)
    if os.path.exists(history_file):
        try:
            os.remove(history_file)
        except Exception:
            pass

def get_user_sessions(username: str) -> list:
    """
    获取指定用户的所有历史会话记录
    :param username: 用户的唯一标识
    :return: [{"session_id": "...", "title": "..."}, ...]
    """
    if not os.path.exists(config.history_file_path):
        os.makedirs(config.history_file_path, exist_ok=True)

    titles_map = load_custom_titles(username)
    sessions = []
    all_sessions = set(titles_map.keys())

    for filename in os.listdir(config.history_file_path):
        # 忽略标题映射文件
        if filename == f"{username}_titles.json":
            continue

        if filename.startswith(f"{username}_"):
            all_sessions.add(filename)

    for sess_id in sorted(list(all_sessions)):
        # 获取用户设置的自定义标题，或者生成默认标题
        if sess_id in titles_map:
            title = titles_map[sess_id]
        else:
            short_id = sess_id.replace(f"{username}_", "")[:6]
            title = f"会话_{short_id}"
        sessions.append({"session_id": sess_id, "title": title})

    return sessions

def get_chat_history(username: str, session_id: str) -> list:
    """
    获取指定会话的历史聊天记录
    :param username: 用户标识
    :param session_id: 会话标识
    :return: [{"role": "user"/"assistant", "content": "..."}, ...]
    """
    history = get_his(session_id)
    chat_messages = []

    for msg in history.messages:
        if isinstance(msg, HumanMessage) or msg.type == "human":
            chat_messages.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage) or msg.type == "ai":
            chat_messages.append({"role": "assistant", "content": msg.content})

    return chat_messages

def generate_ai_response(username: str, session_id: str, user_message: str) -> str:
    """
    获取AI客服的回复 (可在此处整合 RAG, LLM 等大模型)
    :param username: 用户标识
    :param session_id: 当前会话标识
    :param user_message: 用户发送的消息内容
    :return: AI回复的文本字符串
    """
    if "rag_service" not in st.session_state:
        st.session_state["rag_service"] = RagService()

    rag = st.session_state["rag_service"]
    res = rag.chain.stream(
        {"question": user_message},
        config={"configurable": {"session_id": session_id}}
    )
    return res

# ==========================================
# Streamlit 前端页面搭建
# ==========================================

st.set_page_config(page_title="智能聊天客服", page_icon="💬", layout="wide")
st.title("💬 智能聊天客服中心")

# --- 1. 侧边栏：用户确认与会话管理 ---
with st.sidebar:
    st.header("👤 身份确认")
    current_user = st.text_input("请输入您的用户名/ID", value="user_test_01")

    if current_user:
        st.success(f"当前在线: {current_user}")
        st.divider()

        st.header("🗂️ 会话管理")

        # 获取用户历史会话的 Mock 调用
        sessions = get_user_sessions(current_user)
        session_titles = [s["title"] for s in sessions]

        # 新建会话按钮
        if st.button("➕ 开启新对话", use_container_width=True):
            new_session_id = f"{current_user}_{str(uuid.uuid4())}"
            st.session_state["current_session_id"] = new_session_id
            st.session_state["messages"] = [{"role": "assistant", "content": "您好！我是您的智能客服助手。这是一个全新的对话，有什么我可以帮您的吗？"}]
            new_session_title = f"会话_{new_session_id.replace(f'{current_user}_', '')[:6]}"
            save_custom_title(current_user, new_session_id, new_session_title)
            st.session_state["current_session_title"] = new_session_title
            st.rerun()

        st.divider()

        # 初始化选择框选项
        options = ["(请选择会话...)"] + session_titles

        # 确定当前会话在下拉列表中的索引
        current_index = 0
        if "current_session_title" in st.session_state and st.session_state["current_session_title"] in options:
            current_index = options.index(st.session_state["current_session_title"])

        # 选择历史会话
        selected_session_title = st.selectbox(
            "选择历史对话继续",
            options=options,
            index=current_index
        )

        # 会话标题编辑与删除
        if "current_session_id" in st.session_state and st.session_state["current_session_id"]:
            new_title = st.text_input("📝 编辑当前会话名称", value=st.session_state.get("current_session_title", ""))

            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 保存名称", use_container_width=True):
                    if new_title and new_title != st.session_state["current_session_title"]:
                        save_custom_title(current_user, st.session_state["current_session_id"], new_title)
                        st.session_state["current_session_title"] = new_title
                        st.success("会话名称已更新！")
                        st.rerun()
            with col2:
                if st.button("🗑️ 删除会话", type="primary", use_container_width=True):
                    delete_session(current_user, st.session_state["current_session_id"])
                    st.session_state["current_session_id"] = None
                    st.session_state["current_session_title"] = None
                    st.session_state["messages"] = []
                    st.rerun()

        # 根据选择切换会话上下文
        if selected_session_title != "(请选择会话...)":
            # 找到对应的 session_id
            selected_session = next((s for s in sessions if s["title"] == selected_session_title), None)
            if selected_session:
                selected_sess_id = selected_session["session_id"]

                # 如果是切换到了不同的会话，则重新加载历史记录
                if st.session_state.get("current_session_id") != selected_sess_id:
                    st.session_state["current_session_id"] = selected_sess_id
                    st.session_state["current_session_title"] = selected_session_title
                    # 调用接口加载历史记录
                    history = get_chat_history(current_user, selected_sess_id)
                    st.session_state["messages"] = history if history else [{"role": "assistant", "content": f"我们继续关于 '{selected_session_title}' 的讨论吧！"}]
                    st.rerun()
        else:
            # 用户选择了(请选择会话...)，清除当前会话状态
            st.session_state["current_session_id"] = None
            st.session_state["current_session_title"] = None
            st.session_state["messages"] = []

# --- 2. 主聊天区 ---
# 初始化默认消息状态
if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "current_session_id" not in st.session_state:
    st.session_state["current_session_id"] = None

# 如果未开启任何对话，显示提示
if not st.session_state["current_session_id"]:
    st.info("👈 请在左侧侧边栏选择历史对话或新建一个对话以开始聊天。")
else:
    # 显示当前聊天记录
    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# --- 3. 聊天输入与逻辑处理 ---
prompt = st.chat_input("在此输入您的问题...", disabled=not st.session_state.get("current_session_id"))
if prompt:
    if not current_user:
        st.warning("请先在左侧侧边栏确认用户身份！")
    elif not st.session_state.get("current_session_id"):
        st.warning("请先选择或新建一个会话！")
    else:
        # 显示用户提问
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state["messages"].append({"role": "user", "content": prompt})

        # 获取并显示AI回答
        with st.chat_message("assistant"):
            with st.spinner("AI 正在思考..."):
                response_text = generate_ai_response(
                    current_user,
                    st.session_state["current_session_id"],
                    prompt
                )
                res = st.write_stream(response_text)

        # 将AI回答添加到状态
        st.session_state["messages"].append({"role": "assistant", "content": res})
