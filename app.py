import streamlit as st
import pandas as pd
import time
import random
from datetime import datetime
from openai import OpenAI  # 引入 OpenAI 库用于连接 DeepSeek

# ==========================================
# 🔧 1. 系统配置
# ==========================================
st.set_page_config(
    page_title="志愿智能体 V3.0 (AI大脑版)",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 🎨 样式优化
st.markdown("""
    <style>
    .stApp {background-color: #fcfcfc;}
    .big-input .stTextArea textarea {font-size: 18px !important;}
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 🧠 2. 核心逻辑：DeepSeek 调用函数
# ==========================================
def call_deepseek_analysis(user_text, api_key):
    """
    调用 DeepSeek 大模型分析用户的自然语言需求
    """
    if not api_key:
        # 如果没有 Key，进入【模拟智能模式】（比赛兜底用）
        time.sleep(1.5)
        if "药" in user_text or "病" in user_text:
            return "💊 医疗陪护", "高", "检测到医疗关键词，已标记为高优需求"
        elif "吃" in user_text or "菜" in user_text or "米" in user_text:
            return "🥦 生活物资", "中", "识别为生活物资代买需求"
        elif "聊" in user_text or "闷" in user_text:
            return "💬 心理慰藉", "低", "识别为老年陪伴需求"
        else:
            return "❓ 其他需求", "中", "通用需求，需人工复核"

    try:
        # 【真实 AI 模式】连接 DeepSeek API
        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        
        # 提示词工程 (Prompt Engineering)
        system_prompt = """
        你是一个专业的志愿服务调度员。请分析用户的求助内容，提取以下信息：
        1. 需求类型（如：医疗陪护、生活物资、清洁打扫、心理慰藉、紧急救援）
        2. 紧急程度（高、中、低）
        3. 一句话摘要（不超过15字）
        请用 '|' 分隔这三项内容。例如：医疗陪护|高|老人突发胸闷求助
        """
        
        response = client.chat.completions.create(
            model="deepseek-chat",  # DeepSeek 模型名称
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text},
            ],
            temperature=0.3
        )
        # 解析返回结果
        result = response.choices[0].message.content.split("|")
        if len(result) == 3:
            return result[0].strip(), result[1].strip(), result[2].strip()
        else:
            return "📝 综合需求", "中", result[0][:15]
            
    except Exception as e:
        return "⚠️ 系统离线", "高", "AI 连接超时，转人工处理"

# ==========================================
# 💾 3. 数据库与状态初始化
# ==========================================
# 定义演示数据
demo_projects = [
    {"id": 101, "title": "社区长者智能手机培训", "status": "招募中", "type": "助老", "applicants": 5},
    {"id": 102, "title": "周末公园环境维护", "status": "进行中", "type": "环保", "applicants": 12},
]
demo_requests = [
    {"id": 501, "content": "腿脚不便，急需代买高血压药", "category":"💊 医疗陪护", "urgency":"高", "status": "待审核", "time": "10分钟前"},
    {"id": 502, "content": "家里灯泡坏了，独居老人求助", "category":"🔧 居家维修", "urgency":"中", "status": "已匹配", "time": "2小时前"},
]

# 初始化 Session State
if 'db_projects' not in st.session_state:
    st.session_state.db_projects = demo_projects.copy()
if 'db_requests' not in st.session_state:
    st.session_state.db_requests = demo_requests.copy()
if 'user_score' not in st.session_state:
    st.session_state.user_score = 120

# ==========================================
# 📌 4. 侧边栏设置
# ==========================================
with st.sidebar:
    st.title("🧠 志愿智能体 V3.0")
    st.caption("DeepSeek 驱动 | 全场景覆盖")
    st.markdown("---")
    
    role = st.selectbox(
        "🎭 当前视角",
        ["👵 被服务对象 (AI求助)", "🏢 组织管理者 (智能审核)", "🙋 志愿者 (接单端)"]
    )
    
    st.markdown("---")
    # API Key 输入框 (核心设置)
    with st.expander("🔑 AI 大脑配置 (DeepSeek)"):
        deepseek_api_key = st.text_input("输入 API Key", type="password", placeholder="sk-...")
        st.caption("注：未填 Key 将运行在'模拟智能模式'")
        
    st.markdown("---")
    if st.button("🗑️ 清空所有数据"):
        st.session_state.db_projects = []
        st.session_state.db_requests = []
        st.rerun()
    if st.button("🔄 重置演示数据"):
        st.session_state.db_projects = demo_projects.copy()
        st.session_state.db_requests = demo_requests.copy()
        st.rerun()

# ==========================================
# 👵 视角 A：被服务对象 (自由提需求 + AI分析)
# ==========================================
if role == "👵 被服务对象 (AI求助)":
    st.markdown("# 👋 您好，我是小志助理")
    st.write("您可以直接告诉我您遇到了什么困难，AI 会自动帮您安排。")
    
    # 快捷按钮区
    c1, c2 = st.columns(2)
    with c1:
        if st.button("💊 我要买药 (快捷)", use_container_width=True):
            st.session_state.db_requests.append({
                "id": random.randint(100,999), 
                "content": "老人点击快捷按钮求助买药", 
                "category": "💊 医疗陪护",
                "urgency": "高",
                "status": "待审核", 
                "time": "刚刚"
            })
            st.success("已发送买药请求！")
            time.sleep(1)
            st.rerun()
            
    # 自由输入区 (核心升级)
    st.markdown("### 🗣️ 自由表达您的需求")
    user_input = st.text_area("请在这里打字（或语音输入转文字）...", height=100, placeholder="例如：我这两天感觉胸口有点闷，想找人陪我去趟医院...")
    
    if st.button("🚀 发送给智能体", type="primary", use_container_width=True):
        if user_input:
            with st.status("🤖 AI 正在思考中...", expanded=True) as status:
                st.write("正在连接 DeepSeek 大脑...")
                # 调用 AI 函数
                category, urgency, summary = call_deepseek_analysis(user_input, deepseek_api_key)
                time.sleep(1) # 增加一点仪式感
                st.write(f"识别类型: {category}")
                st.write(f"判定紧急度: {urgency}")
                status.update(label="✅ AI 分析完成！", state="complete", expanded=False)
            
            # 存入数据库
            st.session_state.db_requests.append({
                "id": random.randint(1000,9999),
                "content": user_input,      # 原始话语
                "category": category,       # AI 识别的类型
                "urgency": urgency,         # AI 判定的紧急度
                "status": "待审核",
                "time": "刚刚"
            })
            
            # 展示生成的单据
            st.success("需求已提交！系统已自动为您生成工单：")
            with st.container(border=True):
                st.markdown(f"**工单摘要：** {summary}")
                st.markdown(f"**分类：** {category} | **紧急度：** {urgency}")
        else:
            st.warning("请先输入内容哦")

    # 历史记录
    st.markdown("---")
    st.subheader("📋 我的求助记录")
    for req in st.session_state.db_requests:
        color = "red" if req.get('urgency') == "高" else "blue"
        st.markdown(f"- **{req['category']}** : {req['content'][:20]}... (状态: {req['status']})")

# ==========================================
# 🏢 视角 B：组织管理者 (查看 AI 分析结果)
# ==========================================
elif role == "🏢 组织管理者 (智能审核)":
    st.title("🏢 智能审核工作台")
    st.caption("AI 辅助决策系统")
    
    # 筛选待审核
    pending = [r for r in st.session_state.db_requests if r['status'] == "待审核"]
    st.metric("待审核 AI 工单", len(pending))
    
    st.markdown("---")
    
    if not pending:
        st.info("暂无待审核需求，喝杯咖啡吧 ☕")
    
    for req in pending:
        with st.container(border=True):
            # 这里的显示逻辑升级了，显示 AI 的分析标签
            c1, c2 = st.columns([4, 1])
            with c1:
                # 标题栏：显示紧急程度和类型
                urgency_color = "🔴" if req.get('urgency') == "高" else "🟢"
                st.markdown(f"### {urgency_color} [{req.get('category', '未知')}]")
                st.write(f"**用户原话：** {req['content']}")
                st.caption(f"提交时间: {req['time']}")
            
            with c2:
                st.write("")
                if st.button("通过", key=f"pass_{req['id']}", use_container_width=True):
                    req['status'] = "匹配中"
                    st.toast("审核通过！已推送给志愿者")
                    time.sleep(0.8)
                    st.rerun()
                if st.button("驳回", key=f"rej_{req['id']}", use_container_width=True):
                    req['status'] = "已驳回"
                    st.rerun()

# ==========================================
# 🙋 视角 C：志愿者 (简单展示)
# ==========================================
elif role == "🙋 志愿者 (接单端)":
    st.title("🙋 任务大厅")
    st.info("只显示‘匹配中’的任务")
    
    tasks = [r for r in st.session_state.db_requests if r['status'] == "匹配中"]
    
    if not tasks:
        st.caption("暂无新任务")
    
    for task in tasks:
        with st.expander(f"📍 {task.get('category')} (紧急度: {task.get('urgency')})"):
            st.write(task['content'])
            if st.button("抢单", key=f"take_{task['id']}"):
                st.balloons()
                task['status'] = "进行中"
                st.success("接单成功！")
                time.sleep(1)
                st.rerun()