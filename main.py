import os
import streamlit as st
from openai import OpenAI, AuthenticationError, RateLimitError, APIError

st.set_page_config(page_title="AI Poet", page_icon="✒️", layout="centered")
st.title("✒️ AI Poet")
st.caption("당신의 생각을 한 편의 시로 만들어 드립니다.")

with st.form("poem_form"):
    topic = st.text_input("시의 주제", placeholder="예: 겨울 바다, 여행, 첫눈", max_chars=200)
    mood = st.selectbox("분위기", ["따뜻한", "감성적인", "잔잔한", "희망적인", "쓸쓸한"])
    length = st.selectbox("길이", ["짧게 (4행)", "보통 (8행)", "길게 (12행)"], index=1)
    submitted = st.form_submit_button("시 생성하기", use_container_width=True)

if submitted:
    if not topic.strip():
        st.warning("시의 주제를 입력해 주세요.")
    else:
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            st.error("관리자가 Streamlit Secrets에 OPENAI_API_KEY를 설정해야 합니다.")
        else:
            try:
                with st.spinner("시를 작성하고 있습니다..."):
                    client = OpenAI(api_key=key, timeout=30.0, max_retries=1)
                    response = client.responses.create(
                        model="gpt-4.1-mini",
                        instructions=("당신은 한국어 시를 창작하는 AI 시인입니다. "
                                      "사용자의 주제, 분위기, 길이에 맞는 독창적인 시를 작성하세요. "
                                      "제목과 시 본문만 출력하고, 해설이나 머리말은 넣지 마세요."),
                        input=f"주제: {topic.strip()}\n분위기: {mood}\n길이: {length}",
                        max_output_tokens=600,
                        store=False,
                    )
                    poem = response.output_text.strip()
                if poem:
                    st.session_state["poem"] = poem
                else:
                    st.warning("시가 생성되지 않았습니다. 다른 주제로 다시 시도해 주세요.")
            except AuthenticationError:
                st.error("API 키 인증에 실패했습니다. 관리자에게 문의해 주세요.")
            except RateLimitError:
                st.error("API 사용량 또는 결제 한도를 확인해 주세요.")
            except APIError:
                st.error("AI 서비스 연결에 문제가 발생했습니다. 다시 시도해 주세요.")

if st.session_state.get("poem"):
    st.subheader("완성된 시")
    st.text(st.session_state["poem"])
    st.download_button("시 저장하기", st.session_state["poem"], file_name="my_poem.txt", mime="text/plain")
