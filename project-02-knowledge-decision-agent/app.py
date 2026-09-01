
import streamlit as st
from agent import execute
st.set_page_config(page_title='Scholarship Decision Agent', page_icon="🤖", layout="wide")
st.markdown("<style>.block-container{max-width:1000px;padding-top:2rem}.hero{background:linear-gradient(135deg,#172554,#0f766e);color:white;padding:2rem;border-radius:20px;margin-bottom:1rem}</style>", unsafe_allow_html=True)
st.markdown("<div class='hero'><h1>Scholarship Decision Agent</h1><p>University scholarship guidance · Agentic RAG, Chroma-ready knowledge retrieval, LangGraph design</p></div>", unsafe_allow_html=True)
st.info('Ask a scholarship question. The agent retrieves policy facts and explains a cautious recommendation.')
if "history" not in st.session_state: st.session_state.history = []
with st.sidebar:
    st.subheader("Agent controls")
    st.caption("Groq is optional in demo mode; add GROQ_API_KEY to .env for live generation.")
    if st.button("Clear history", use_container_width=True): st.session_state.history = []
for item in st.session_state.history:
    with st.chat_message("user"): st.markdown(item["goal"])
    with st.chat_message("assistant"): st.markdown(item["answer"])
goal = st.chat_input("Describe the request...")
if goal:
    with st.chat_message("user"): st.markdown(goal)
    with st.chat_message("assistant"):
        with st.spinner("Planning with the agent workflow..."): answer = execute(goal)
        st.markdown(answer)
    st.session_state.history.append({"goal": goal, "answer": answer})
