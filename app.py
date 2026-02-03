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
    page_title="志愿智能体 V3.1 (全功能版)",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 🎨 样式优化 (已修复：删除背景色强制设置，解决文字隐身问题)
st.markdown("""
    <style>
    /* 增大输入框文字，方便老人阅读 */
    .big-input .stTextArea textarea {font-size: 18px !important;}
    /* 调整按钮样式 */
    div.stButton > button:first-child {
        border-radius: 8px;
    }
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
        # 如果没有 Key，进入【模拟智能模式】（比赛演示兜底用）
        time.sleep(1.5)
        if "药" in user_text or "病" in user_text or "疼" in user_text:
            return "💊 医疗陪护", "高", "检测到医疗关键词，已标记为高优需求"
        elif "吃" in user_text or "菜" in user_text or "米" in user_text:
            return "🥦 生活物资", "中", "识别为生活物资代买需求"
        elif "聊" in user_text or "闷" in user_text:
            return "💬 心理慰藉", "低", "识别为老年陪伴需求"
        elif "扫" in user_text or "洁" in user_text:
            return "🧹 家政清洁", "低", "识别为上门清洁需求"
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
    {"id": 101, "title": "社区长者智能手机培训", "status": "招募中", "type": "助老", "applicants": 5, "desc": "教老人使用微信、支付等功能"},
    {"id": 102, "title": "周末公园环境维护", "status": "进行中", "type": "环保", "applicants": 12, "desc": "清理公园步道垃圾"},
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
    st.title("🧠 志愿智能体 V3.1")
    st.caption("DeepSeek 驱动 | 全场景覆盖")
    st.markdown("---")
    
    role = st.selectbox(
        "🎭 当前视角",
        ["👵 被服务对象 (AI求助)", "🏢 组织管理者 (智能办公)", "🙋 志愿者 (接单端)"]
    )
    
    st.markdown("---")
    # API Key 输入框
    with st.expander("🔑 AI 大脑配置 (DeepSeek)"):
        deepseek_api_key = st.text_input("输入 API Key", type="password", placeholder="sk-...")
        st.caption("注：未填 Key 将运行在'模拟智能模式'")
        
    st.markdown("---")
    # 演示控制台
    st.caption("⚙️ 演示控制台")
    if st.button("🗑️ 清空所有数据"):
        st.session_state.db_projects = []
        st.session_state.db_requests = []
        st.session_state.user_score = 0
        st.rerun()
    if st.button("🔄 重置演示数据"):
        st.session_state.db_projects = demo_projects.copy()
        st.session_state.db_requests = demo_requests.copy()
        st.session_state.user_score = 120
        st.rerun()

# ==========================================
# 👵 视角 A：被服务对象 (AI 语音求助)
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
    with c2:
        if st.button("🧹 我要打扫 (快捷)", use_container_width=True):
            st.session_state.db_requests.append({
                "id": random.randint(100,999), 
                "content": "老人点击快捷按钮求助打扫卫生", 
                "category": "🧹 家政清洁",
                "urgency": "低",
                "status": "待审核", 
                "time": "刚刚"
            })
            st.success("已发送清洁请求！")
            time.sleep(1)
            st.rerun()
            
    # 自由输入区
    st.markdown("### 🗣️ 自由表达您的需求")
    st.caption("支持模糊语音语义识别")
    user_input = st.text_area("请在这里打字...", height=100, placeholder="例如：我这两天感觉胸口有点闷，想找人陪我去趟医院...")
    
    if st.button("🚀 发送给智能体", type="primary", use_container_width=True):
        if user_input:
            with st.status("🤖 AI 正在思考中...", expanded=True) as status:
                st.write("正在连接 DeepSeek 大脑...")
                # 调用 AI 函数
                category, urgency, summary = call_deepseek_analysis(user_input, deepseek_api_key)
                time.sleep(1) 
                st.write(f"识别类型: {category}")
                st.write(f"判定紧急度: {urgency}")
                status.update(label="✅ AI 分析完成！", state="complete", expanded=False)
            
            # 存入数据库
            st.session_state.db_requests.append({
                "id": random.randint(1000,9999),
                "content": user_input,      
                "category": category,       
                "urgency": urgency,         
                "status": "待审核",
                "time": "刚刚"
            })
            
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
        st.markdown(f"- **{req.get('category','其他')}** : {req['content'][:20]}... (状态: {req['status']})")

# ==========================================
# 🏢 视角 B：组织管理者 (智能表单 + 审核)
# ==========================================
elif role == "🏢 组织管理者 (智能办公)":
    st.title("🏢 志愿服务管理驾驶舱")
    st.caption("DeepSeek 驱动 | 表单自动生成 | 智能审核")
    
    # 顶部数据栏
    pending_count = len([r for r in st.session_state.db_requests if r['status'] == "待审核"])
    active_projects = len([p for p in st.session_state.db_projects if p['status'] == "招募中"])
    
    col1, col2, col3 = st.columns(3)
    col1.metric("待审核需求", pending_count, "Urgent", delta_color="inverse")
    col2.metric("进行中活动", active_projects, "Active")
    col3.metric("本月服务工时", "1,245 小时")
    
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["⚡ 智能生成志愿表单", "📋 审核群众需求"])
    
    # --- 功能 1：AI 生成表单 ---
    with tab1:
        st.write("#### 📝 一句话生成志愿活动表单")
        st.caption("无需手动填写复杂表格，输入要求，AI 自动规划内容。")
        
        # 输入区
        org_input = st.text_area("请输入活动要求", height=100, placeholder="例如：这周末需要5名志愿者去滨河公园捡垃圾，要求体力好，自带手套，活动时间是周六上午9点。")
        
        if st.button("✨ 立即生成表单", type="primary", use_container_width=True):
            if not org_input:
                st.warning("请先输入要求")
            else:
                with st.spinner("🤖 AI 正在设计表单字段..."):
                    time.sleep(1.5) 
                    
                    # 简单规则模拟 AI 提取 (实际可接 DeepSeek)
                    ai_title = "滨河公园环境净化行动" if "公园" in org_input else "社区志愿服务活动"
                    ai_type = "🌿 生态环保" if "垃圾" in org_input else "❤️ 社区便民"
                    ai_req = "体力好 | 自带手套" if "手套" in org_input else "无特殊要求"
                    
                    new_proj = {
                        "id": random.randint(1000, 9999),
                        "title": ai_title,
                        "status": "招募中",
                        "type": ai_type,
                        "applicants": 0,
                        "desc": org_input 
                    }
                    st.session_state.db_projects.append(new_proj)
                    
                st.success("✅ 表单已生成并发布！")
                with st.container(border=True):
                    st.markdown(f"**活动主题：** {new_proj['title']}")
                    st.markdown(f"**活动类型：** {new_proj['type']}")
                    st.markdown(f"**岗位要求：** {ai_req}")
                    st.markdown(f"**当前状态：** :green[{new_proj['status']}]")
                    st.caption("该表单已自动分发至志愿者端")

    # --- 功能 2：审核需求 ---
    with tab2:
        pending = [r for r in st.session_state.db_requests if r['status'] == "待审核"]
        if not pending:
            st.info("暂无待审核需求，喝杯咖啡吧 ☕")
        
        for req in pending:
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                with c1:
                    urgency_color = "🔴" if req.get('urgency') == "高" else "🟢"
                    st.markdown(f"### {urgency_color} [{req.get('category', '未知')}]")
                    st.write(f"**用户原话：** {req['content']}")
                    st.caption(f"提交时间: {req['time']}")
                with c2:
                    st.write("")
                    if st.button("通过", key=f"pass_{req['id']}", use_container_width=True):
                        req['status'] = "匹配中"
                        st.rerun()
                    if st.button("驳回", key=f"rej_{req['id']}", use_container_width=True):
                        req['status'] = "已驳回"
                        st.rerun()

# ==========================================
# 🙋 视角 C：志愿者 (简单展示)
# ==========================================
elif role == "🙋 志愿者 (接单端)":
    st.title("🙋 志愿者任务大厅")
    
    # 积分展示
    with st.container(border=True):
        c1, c2 = st.columns([1, 4])
        with c1:
            st.metric("我的积分", st.session_state.user_score)
        with c2:
            st.progress(st.session_state.user_score % 100, text="距离下一级还差积分...")
    
    st.markdown("### 🔥 推荐活动")
    active_projs = [p for p in st.session_state.db_projects if p['status'] == "招募中"]
    
    if not active_projs:
        st.caption("暂无新活动")
        
    for proj in active_projs:
        with st.expander(f"📌 {proj['title']} ({proj['type']})"):
            st.write(f"**活动详情：** {proj.get('desc', '暂无描述')}")
            st.write(f"**当前报名：** {proj['applicants']} 人")
            if st.button("立即报名 (+5分)", key=f"join_{proj['id']}"):
                st.balloons()
                st.session_state.user_score += 5
                proj['applicants'] += 1
                st.success("报名成功！")
                time.sleep(1)
                st.rerun()
    
    st.markdown("### 🚑 紧急需求接单")
    tasks = [r for r in st.session_state.db_requests if r['status'] == "匹配中"]
    if not tasks:
        st.caption("暂无待接单的紧急需求")
    
    for task in tasks:
        with st.container(border=True):
            st.markdown(f"**{task.get('category')}** (紧急: {task.get('urgency')})")
            st.write(task['content'])
            if st.button("我来帮TA", key=f"take_{task['id']}"):
                task['status'] = "进行中"
                st.success("接单成功！请尽快联系求助者。")
                time.sleep(1)
                st.rerun()
