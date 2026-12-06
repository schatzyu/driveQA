# -*- coding: utf-8 -*-
"""德国 B 类驾照德中双语刷题 App（在线部署版）"""
import json
from pathlib import Path
import streamlit as st

try:
    from streamlit_local_storage import LocalStorage
except Exception:
    LocalStorage = None

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "questions.json"
PROGRESS_KEY = "driving_theory_personal_progress_v1"

st.set_page_config(page_title="德国 B 类驾照刷题", page_icon="🚗", layout="centered", initial_sidebar_state="collapsed")
st.markdown("""
<style>
.block-container {max-width: 860px; padding-top: 1.1rem; padding-bottom: 5rem;}
[data-testid="stMetric"] {background: rgba(120,120,120,.08); padding: .7rem; border-radius: 12px;}
.stButton button {min-height: 2.8rem; border-radius: 12px;}
[data-testid="stImage"] img {border-radius: 12px;}
@media (max-width: 640px) {.block-container {padding-left: .8rem; padding-right: .8rem;} h1 {font-size: 1.55rem !important;} h2 {font-size: 1.25rem !important;}}
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner="正在载入题库…")
def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        d = json.load(f)
    return d["questions"], d["answers"], d.get("matched", 0)

@st.cache_resource
def local_storage():
    if LocalStorage is None:
        return None
    return LocalStorage()

def read_saved_progress():
    ls = local_storage()
    if ls is None:
        return None
    try:
        raw = ls.getItem(PROGRESS_KEY, key="load_driving_progress")
        if isinstance(raw, str) and raw:
            return json.loads(raw)
        if isinstance(raw, dict):
            return raw
    except Exception:
        return None
    return None

def save_progress(payload):
    ls = local_storage()
    if ls is None:
        return False
    try:
        ls.setItem(PROGRESS_KEY, json.dumps(payload, ensure_ascii=False), key="save_driving_progress")
        return True
    except Exception:
        return False

def image_path(rel):
    p = ROOT / rel
    return str(p) if p.exists() else None

def show_bilingual(de, zh, de_label="Deutsch", zh_label="中文"):
    if de:
        st.markdown(f"**{de_label}**")
        st.write(de)
    if zh:
        st.markdown(f"**{zh_label}**")
        st.write(zh)

def render_question(q, answer, selected, reveal=False):
    st.markdown(f"## 第 {q['number']} 题")
    st.caption(q['code'] + (" · 视频题 / Video" if q.get('video') else ""))
    show_bilingual(q.get('de',''), q.get('zh',''), "Frage / Deutsch", "题目 / 中文")
    for p in q.get('images', []):
        path = image_path(p)
        if path:
            st.image(path, use_container_width=True)
    if q.get('options'):
        st.markdown("### 选项 / Antwortmöglichkeiten")
        for opt in q['options']:
            with st.container(border=True):
                st.markdown(f"**{opt['key']}.** {opt.get('de','')}")
                if opt.get('zh'):
                    st.write(opt['zh'])
                for p in opt.get('images', []):
                    path = image_path(p)
                    if path:
                        st.image(path, use_container_width=True)
                if opt['key'] in selected:
                    st.caption("已选择 ✓")
    if reveal and answer:
        letters = answer.get('letters', [])
        if letters:
            st.success("正确答案 / Richtige Antwort：" + ", ".join(letters))
            for opt in q.get('options', []):
                if opt['key'] in letters:
                    st.markdown(f"**正确选项 {opt['key']}**")
                    if opt.get('de'): st.write(opt['de'])
                    if opt.get('zh'): st.write(opt['zh'])
        else:
            st.success("正确答案 / Richtige Antwort：" + (answer.get('raw') or "（原文未提供）"))
        if answer.get('de'):
            st.markdown("### Erklärung · 德语解析")
            st.write(answer['de'])
        if answer.get('zh'):
            st.markdown("### 解析 · 中文")
            st.write(answer['zh'])
    elif reveal:
        st.warning("这道题在答案区没有找到完全一致的题目代码，程序不会猜测答案。")

def main():
    questions, answers, matched = load_data()
    total = len(questions)
    if "progress_loaded" not in st.session_state:
        saved = read_saved_progress()
        if saved:
            # last_seen 为上次离开时看过的题号（从0计）；下次从下一题继续。
            start = int(saved.get("last_seen", 99)) + 1
            st.session_state.current = min(max(start, 0), total - 1)
            st.session_state.selected = saved.get("selected", {})
            st.session_state.revealed = saved.get("revealed", [])
            st.session_state.wrong = saved.get("wrong", [])
        else:
            st.session_state.current = min(100, total - 1)  # 默认第101题
            st.session_state.selected = {}
            st.session_state.revealed = []
            st.session_state.wrong = []
        st.session_state.progress_loaded = True

    st.title("🚗 德国 B 类驾照理论考试")
    st.caption("德语原题 + 中文翻译｜题目图片｜正确答案与双语解析")
    current = max(0, min(int(st.session_state.current), total - 1))
    q = questions[current]
    code = q['code']
    selected_map = st.session_state.selected
    selected = set(selected_map.get(code, []))
    revealed = set(st.session_state.revealed)
    wrong = set(st.session_state.wrong)
    answer = answers.get(code)

    st.progress((current + 1) / total, text=f"学习位置：第 {current+1} / {total} 题")
    m1, m2 = st.columns(2)
    m1.metric("题库题目", f"{total:,}")
    m2.metric("错题记录", f"{len(wrong):,}")

    with st.expander("学习设置 / 跳转题号", expanded=False):
        chosen = st.number_input("选择开始题号", min_value=1, max_value=total, value=current+1, step=1)
        if st.button("跳转到这道题", use_container_width=True):
            st.session_state.current = int(chosen) - 1
            st.rerun()
        if st.button("从第101题重新开始", use_container_width=True):
            st.session_state.current = min(100, total-1)
            st.session_state.selected = {}
            st.session_state.revealed = []
            st.session_state.wrong = []
            st.rerun()
        st.caption("下次打开时，会从上次看过题目的下一题继续。学习记录保存在当前手机浏览器中。")

    if st.button("📕 只复习错题" if wrong else "错题本（目前没有错题）", disabled=not wrong, use_container_width=True):
        first_wrong = next((i for i,x in enumerate(questions) if x['code'] in wrong), None)
        if first_wrong is not None:
            st.session_state.current = first_wrong
            st.rerun()

    render_question(q, answer, selected, reveal=(code in revealed))
    if q.get('options'):
        st.markdown("### 选择答案")
        cols = st.columns(min(3, max(1, len(q['options']))))
        for i, opt in enumerate(q['options']):
            with cols[i % len(cols)]:
                label = ("✓ " if opt['key'] in selected else "") + opt['key']
                if st.button(label, key=f"pick_{code}_{opt['key']}", use_container_width=True):
                    if opt['key'] in selected: selected.remove(opt['key'])
                    else: selected.add(opt['key'])
                    selected_map[code] = sorted(selected)
                    st.session_state.selected = selected_map
                    revealed.add(code)
                    st.session_state.revealed = sorted(revealed)
                    if answer and answer.get('letters'):
                        if selected == set(answer['letters']): wrong.discard(code)
                        elif selected: wrong.add(code)
                    st.session_state.wrong = sorted(wrong)
                    st.rerun()
        if st.button("清除本题选择", key=f"clear_{code}", use_container_width=True):
            selected_map.pop(code, None)
            revealed.discard(code)
            wrong.discard(code)
            st.session_state.selected = selected_map
            st.session_state.revealed = sorted(revealed)
            st.session_state.wrong = sorted(wrong)
            st.rerun()
    else:
        if st.button("显示正确答案与解析", key=f"show_{code}", use_container_width=True):
            revealed.add(code)
            st.session_state.revealed = sorted(revealed)
            st.rerun()

    st.divider()
    nav1, nav2 = st.columns(2)
    with nav1:
        if st.button("⬅ 上一题", disabled=current == 0, use_container_width=True):
            st.session_state.current = current - 1
            st.rerun()
    with nav2:
        if st.button("下一题 ➡", disabled=current >= total-1, use_container_width=True):
            st.session_state.current = current + 1
            st.rerun()
    st.caption(f"当前：第 {current+1} 题 / 共 {total} 题")

    payload = {"last_seen": current, "selected": st.session_state.get("selected", {}),
               "revealed": st.session_state.get("revealed", []), "wrong": st.session_state.get("wrong", [])}
    if LocalStorage is not None:
        save_progress(payload)
    else:
        st.warning("浏览器本地存储组件未加载；当前会话仍可学习，但请勿关闭页面。")

if __name__ == "__main__":
    main()
