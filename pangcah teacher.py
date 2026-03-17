import streamlit as st
import pandas as pd
import altair as alt
import time
import random
from datetime import datetime

# ==========================================
# [系統核心] 初始化與資料結構
# ==========================================

st.set_page_config(page_title="Amis Pro | 備考戰術終端", page_icon="🛡️", layout="wide")

# 1. 初始化 Session State
if 'logs' not in st.session_state:
    st.session_state['logs'] = pd.DataFrame({
        "時間": pd.Series(dtype='str'),
        "類型": pd.Series(dtype='str'),
        "內容": pd.Series(dtype='str'),
        "獲得XP": pd.Series(dtype='int')
    })

if 'current_task' not in st.session_state:
    st.session_state['current_task'] = None

# 2. 任務資料庫
TASK_DB = {
    "QUICK": [
        {"tag": "🔥 熱身", "title": "廣播詞彙升維", "xp": 10, "desc": "回想最近說過的一句話，改用 3 個『優級詞彙』重新表達。"},
        {"tag": "🧠 邏輯", "title": "反面論述", "xp": 15, "desc": "針對『豐年祭觀光化』議題，用阿美語說出 3 個反對理由 (限時1分鐘)。"},
        {"tag": "📖 詞彙", "title": "聖經/古語造句", "xp": 10, "desc": "翻開阿美語聖經或字典，找一個生僻詞，造一個現代生活句子。"},
        {"tag": "👂 聽力", "title": "連接詞抓取", "xp": 15, "desc": "聽 3 分鐘新聞，記錄所有出現的『轉折語氣詞』(如：aka ca'ay, nikawrira)。"}
    ],
    "DEEP": [
        {"tag": "✍️ 寫作", "title": "600字評論寫作", "xp": 50, "desc": "題目：『原住民保留地開發與環境保護的衝突』。要求：正反並陳，結論明確。限時 40 分鐘。"},
        {"tag": "🎤 演說", "title": "即席演說模擬", "xp": 40, "desc": "抽題 -> 構思 3 分鐘 -> 錄音 3 分鐘。重點檢查：結構是否完整？有無贅字？"},
        {"tag": "📚 閱讀", "title": "試題深度分析", "xp": 30, "desc": "做一回閱讀測驗，並寫下每一個錯誤選項的『誘答邏輯』分析。"},
        {"tag": "⚔️ 實戰", "title": "半套模考", "xp": 60, "desc": "連續執行：聽力 (20min) + 口說 (10min)，中間不可休息。"}
    ]
}

# 3. 動態計算 XP 和 等級
def get_total_xp():
    if st.session_state['logs'].empty:
        return 0
    return int(st.session_state['logs']['獲得XP'].sum())

def get_level_info(xp):
    # 回傳 (稱號, 等級顏色, 下一級所需XP)
    if xp < 50: return "部落青年 (Lv.1)", "#4CAF50", 50
    elif xp < 150: return "文化戰士 (Lv.2)", "#2196F3", 150
    elif xp < 300: return "語言獵人 (Lv.3)", "#9C27B0", 300
    else: return "阿美語智者 (Lv.Max)", "#FFD700", 9999

current_xp = get_total_xp()
level_name, level_color, next_level_goal = get_level_info(current_xp)

# 計算進度條百分比
if next_level_goal == 9999:
    progress_pct = 100
    xp_gap = 0
else:
    # 簡單計算：取餘數作為當前進度
    base_xp = 0
    if current_xp >= 50: base_xp = 50
    if current_xp >= 150: base_xp = 150
    if current_xp >= 300: base_xp = 300
    
    range_span = next_level_goal - base_xp
    current_progress = current_xp - base_xp
    # 避免除以零
    if range_span == 0: range_span = 1
    progress_pct = min(int((current_progress / range_span) * 100), 100)
    xp_gap = next_level_goal - current_xp

# ==========================================
# [UI 設計] 頁面佈局
# ==========================================

# --- 側邊欄：戰術控制台 (UI 修復版) ---
with st.sidebar:
    st.title("🛡️ 戰術控制台")
    
    # 修正：移除 HTML 字串的縮排，避免被誤判為程式碼區塊
    card_html = f"""
<div style="background: linear-gradient(135deg, #2b5876 0%, #4e4376 100%); padding: 20px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.3); color: white; margin-bottom: 20px; border: 1px solid rgba(255,255,255,0.1);">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
        <span style="font-size: 0.9rem; opacity:0.8; text-transform:uppercase; letter-spacing:1px;">Current Rank</span>
        <span style="background:rgba(255,255,255,0.2); padding:2px 8px; border-radius:10px; font-size:0.75rem;">Active</span>
    </div>
    <h2 style="margin:0; font-size: 1.5rem; font-weight:bold; color:white;">{level_name}</h2>
    <div style="display:flex; align-items:baseline; margin-top:5px;">
        <span style="font-size: 2.2rem; font-weight:bold; color:#FFD700;">{current_xp}</span>
        <span style="font-size: 1rem; margin-left:5px; opacity:0.8;">XP</span>
    </div>
    <div style="margin-top: 15px;">
        <div style="display:flex; justify-content:space-between; font-size:0.8rem; margin-bottom:5px; opacity:0.9;">
            <span>Progress</span>
            <span>{progress_pct}%</span>
        </div>
        <div style="height:8px; background:rgba(0,0,0,0.3); border-radius:5px; overflow:hidden;">
            <div style="width:{progress_pct}%; height:100%; background: linear-gradient(90deg, #00d2ff 0%, #3a7bd5 100%);"></div>
        </div>
        <div style="text-align:right; font-size:0.75rem; margin-top:5px; opacity:0.6;">
            距離升級還差 {xp_gap} XP
        </div>
    </div>
</div>
    """
    st.markdown(card_html, unsafe_allow_html=True)
    
    # XP 機制說明
    with st.expander("ℹ️  XP 獲取指南"):
        st.markdown("""
        <small>
        **💎 5 XP** : 生活應用 (微累積)<br>
        **⚡ 15 XP** : 腦力熱身 (維持期)<br>
        **🔥 50 XP** : 深度實戰 (突破期)
        </small>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("### ⚙️ 狀態校準")
    st.caption("調整參數以獲得最佳任務建議")
    
    energy = st.select_slider(
        "🔋 精神狀態", 
        options=["低 (疲勞)", "中 (穩定)", "高 (巔峰)"], 
        value="中 (穩定)"
    )
    
    time_slot = st.slider(
        "⏳ 可用時間 (min)", 
        min_value=10, 
        max_value=180, 
        value=30, 
        step=10
    )
    
    st.markdown("---")
    if st.button("🗑️ 重置系統 (Reset)", type="secondary", use_container_width=True):
        st.session_state['logs'] = pd.DataFrame({
            "時間": pd.Series(dtype='str'),
            "類型": pd.Series(dtype='str'),
            "內容": pd.Series(dtype='str'),
            "獲得XP": pd.Series(dtype='int')
        })
        st.rerun()

# --- 主畫面：分頁設計 ---
st.title("Amis Superior Protocol 🚀")
st.caption("阿美語優級認證・全方位備考系統")

tab1, tab2, tab3, tab4 = st.tabs(["🏠 戰情首頁", "⚔️ 實戰訓練", "📝 學習日誌 (可編輯)", "📊 數據分析"])

# ==========================================
# [Tab 1] 戰情首頁 (Dashboard)
# ==========================================
with tab1:
    # 根據狀態給出策略建議
    if time_slot < 30 or energy == "低 (疲勞)":
        mode, color, strategy = "生存模式 (Survival)", "orange", "只做微任務，保持語感，不要斷掉習慣。"
        pool = TASK_DB["QUICK"]
    elif time_slot < 60:
        mode, color, strategy = "日常模式 (Routine)", "blue", "混合訓練，嘗試挑戰一個深度任務。"
        pool = TASK_DB["QUICK"] + TASK_DB["DEEP"]
    else:
        mode, color, strategy = "心流模式 (Deep Work)", "green", "火力全開，攻克最弱的寫作或演說。"
        pool = TASK_DB["DEEP"]

    st.markdown(f"""
    <div style="padding:20px; background-color:rgba(255, 75, 75, 0.1); border-radius:10px; border-left: 5px solid {color};">
        <h4>當前策略：{mode}</h4>
        <p>{strategy}</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    col1.metric("今日可用時間", f"{time_slot} min")
    col2.metric("本週累積練習", f"{len(st.session_state['logs'])} 筆")
    col3.metric("距離下一級", f"{xp_gap} XP")

# ==========================================
# [Tab 2] 實戰訓練 (Core Features)
# ==========================================
with tab2:
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("🎯 任務生成器")
        if st.button("🎲 生成新任務", type="primary", use_container_width=True):
            st.session_state['current_task'] = random.choice(pool)
        
        task = st.session_state['current_task']
        
        if task:
            st.info(f"**[{task['tag']}] {task['title']}** (+{task['xp']} XP)")
            st.markdown(f"> **指令**：{task['desc']}")
            
            # 任務完成按鈕
            if st.button("✅ 完成任務 (領取 XP)"):
                new_log = pd.DataFrame([{
                    "時間": datetime.now().strftime("%m/%d %H:%M"),
                    "類型": "實戰訓練",
                    "內容": task['title'],
                    "獲得XP": int(task['xp'])
                }])
                st.session_state['logs'] = pd.concat([new_log, st.session_state['logs']], ignore_index=True)
                st.balloons()
                st.success(f"太棒了！獲得 {task['xp']} XP！")
                time.sleep(1)
                st.rerun()
        else:
            st.write("👈 請點擊按鈕生成任務")

    with c2:
        st.subheader("⏱️ 演說計時器")
        
        tab_idea, tab_rec = st.tabs(["構思 (3min)", "錄音 (3min)"])
        
        with tab_idea:
            if st.button("開始構思", key="btn_idea"):
                stop_ph = st.empty()
                stop_ph.button("⏹️ 停止", key="stop_idea")
                
                with st.spinner("構思架構中..."):
                    bar = st.progress(0)
                    for i in range(100):
                        for _ in range(18): # 0.1 * 18 = 1.8s
                            time.sleep(0.1)
                        bar.progress(i+1)
                st.warning("時間到！")
                stop_ph.empty()

        with tab_rec:
            # 錄音警示語
            st.warning("⚠️ **請注意：** 本系統僅提供計時功能，請先開啟您的**手機錄音機**或**錄音筆**！")
            
            if st.button("開始 3 分鐘錄音", key="btn_rec"):
                stop_ph_rec = st.empty()
                stop_ph_rec.button("⏹️ 停止", key="stop_rec")
                
                st.write("🎙️ 計時開始！請對著錄音設備說話...")
                bar_rec = st.progress(0)
                # 高頻刷新機制
                for i in range(100):
                    for _ in range(18): # 0.1 * 18 = 1.8s
                        time.sleep(0.1)
                    bar_rec.progress(i+1)
                
                st.success("時間到！請停止錄音設備。")
                stop_ph_rec.empty()

# ==========================================
# [Tab 3] 寄生學習日誌 (可編輯版)
# ==========================================
with tab3:
    st.subheader("🧬 碎片化學習記錄")
    st.caption("工作就是練習，把廣播、教學中的產出記錄下來。")
    
    # 新增資料的表單
    with st.expander("➕ 新增一筆記錄"):
        with st.form("parasitic_log"):
            c1, c2 = st.columns([1, 3])
            with c1:
                l_type = st.selectbox("情境", ["廣播節目", "教學現場", "通勤", "會議/其他"])
            with c2:
                l_content = st.text_input("內容摘要", placeholder="例如：今天用了 'macodah' 這個詞")
            
            if st.form_submit_button("💾 存入資料庫 (+5 XP)"):
                new_log = pd.DataFrame([{
                    "時間": datetime.now().strftime("%m/%d %H:%M"),
                    "類型": l_type,
                    "內容": l_content,
                    "獲得XP": 5
                }])
                st.session_state['logs'] = pd.concat([new_log, st.session_state['logs']], ignore_index=True)
                st.rerun()

    st.markdown("### 📜 歷史記錄編輯器")
    st.info("💡 提示：點擊表格可直接修改內容。選取左側方框按 Delete 可刪除行。")
    
    if not st.session_state['logs'].empty:
        # 使用 data_editor 讓表格變成可編輯狀態
        edited_df = st.data_editor(
            st.session_state['logs'],
            num_rows="dynamic", # 允許新增和刪除行
            use_container_width=True,
            key="log_editor"
        )
        
        # 如果編輯後的表格跟原本不一樣，就更新 session_state
        if not edited_df.equals(st.session_state['logs']):
            st.session_state['logs'] = edited_df
            st.rerun() # 立即重整以更新總 XP
    else:
        st.info("目前還沒有記錄，快去創造一點進度吧！")

# ==========================================
# [Tab 4] 數據分析 (Stats) - 視覺優化版
# ==========================================
with tab4:
    st.subheader("📊 戰力分析儀表板")
    
    if not st.session_state['logs'].empty:
        # --- 1. 關鍵指標卡片 ---
        total_tasks = len(st.session_state['logs'])
        
        # 計算今日獲得的 XP
        today_str = datetime.now().strftime("%m/%d")
        today_xp = st.session_state['logs'][
            st.session_state['logs']['時間'].str.contains(today_str, na=False)
        ]['獲得XP'].sum()

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("總任務完成數", f"{total_tasks} 筆")
        with col2:
            st.metric("今日獲得 XP", f"{today_xp} XP", delta="今日戰果")
        with col3:
            st.metric("當前等級", level_name)
            
        st.markdown("---")

        # --- 2. 練習類型分佈 (圓環圖優化版) ---
        c1, c2 = st.columns([1, 2])
        
        with c1:
            st.markdown("#### 🎯 練習偏好分佈")
            st.caption("監測是否有「偏科」問題") 
            
            # 整理數據
            type_counts = st.session_state['logs']['類型'].value_counts().reset_index()
            type_counts.columns = ['類型', '次數']
            
            # 製作圓環圖 (Donut Chart)
            base = alt.Chart(type_counts).encode(
                theta=alt.Theta("次數", stack=True)
            )
            
            # 調整半徑
            pie = base.mark_arc(outerRadius=80, innerRadius=50).encode(
                color=alt.Color("類型"),
                order=alt.Order("次數", sort="descending"),
                tooltip=["類型", "次數", alt.Tooltip("次數", format=".0f")]
            )
            
            text = base.mark_text(radius=95).encode(
                text=alt.Text("次數", format=".0f"),
                order=alt.Order("次數", sort="descending"),
                color=alt.value("white")  # 文字顏色
            )
            
            st.altair_chart(pie + text, use_container_width=True)

        # --- 3. 近期 XP 成長趨勢 (折線圖) ---
        with c2:
            st.markdown("#### 📈 成長軌跡")
            # 為了畫圖，我們需要一個累加的 XP 曲線
            chart_df = st.session_state['logs'].copy()
            # 確保有資料才畫
            if not chart_df.empty:
                chart_df['累積XP'] = chart_df['獲得XP'].cumsum()
                chart_df['任務序號'] = range(1, len(chart_df) + 1)
                
                line_chart = alt.Chart(chart_df).mark_area(
                    line={'color':'#FF4B4B'},
                    color=alt.Gradient(
                        gradient='linear',
                        stops=[alt.GradientStop(color='#FF4B4B', offset=0),
                               alt.GradientStop(color='rgba(255, 75, 75, 0)', offset=1)],
                        x1=1, x2=1, y1=1, y2=0
                    )
                ).encode(
                    x=alt.X('任務序號', title='練習次數'),
                    y=alt.Y('累積XP', title='總經驗值'),
                    tooltip=['時間', '類型', '內容', '獲得XP']
                )
                
                st.altair_chart(line_chart, use_container_width=True)

    else:
        st.info("📊 目前還沒有數據。完成第一個任務後，這裡會顯示您的戰力分析圖表！")