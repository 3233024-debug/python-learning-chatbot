            except Exception as e:
                error = str(e)

                if "429" in error or "RESOURCE_EXHAUSTED" in error:
                    answer = (
                        "⏳ APIの利用上限に達している可能性があります。\n\n"
                        "少し時間をおいてから、もう一度試してね！"
                    )
                elif "503" in error or "UNAVAILABLE" in error:
                    answer = (
                        "🚦 AI先生が混雑しているみたい。\n\n"
                        "少し待ってから、もう一度試してね！"
                    )
                elif "504" in error or "DEADLINE_EXCEEDED" in error:
                    answer = (
                        "⌛ 回答に時間がかかりすぎました。\n\n"
                        "もう一度試してね！"
                    )
                else:
                    answer = (
                        "💦 通信中にエラーが発生しました。\n\n"
                        "しばらくしてからもう一度試してね。"
                    )
                    print("Gemini API error:", error)

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "is_code": False,
    })

# =========================================
# 💬 過去の会話を表示
# =========================================

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("is_code", False):
            st.code(message["content"], language="python")
        else:
            st.markdown(message["content"])

# =========================================
# 📩 送信された質問があれば先に処理
# =========================================

if st.session_state.pending_question:
    pending = st.session_state.pending_question
    st.session_state.pending_question = None
    process_question(pending)

# =========================================
# 📝 質問入力欄
# =========================================

if mode == "Pythonに質問する":
    placeholder_text = "例：Pythonのif文の使い方を教えて！"
elif mode == "おみくじゲームを作る":
    placeholder_text = "例：次はおみくじの結果を表示したい！"
elif mode == "じゃんけんゲームを作る":
    placeholder_text = "例：コンピューターの手を決める方法を教えて！"
else:
    placeholder_text = "改良したいコードや追加したい機能を入力してね！"

with st.form("chat_form", clear_on_submit=True):
    question = st.text_area(
        "📝 質問・コードを入力",
        placeholder=placeholder_text,
        height=100,
    )

    submitted = st.form_submit_button(
        "🚀 送信する",
        use_container_width=True,
    )

if submitted:
    if question.strip():
        st.session_state.pending_question = question.strip()
        st.rerun()
    else:
        st.warning("質問を入力してね！")

# =========================================
# 🧹 会話リセット
# =========================================

if st.button("🧹 このモードの会話をリセット"):
    st.session_state.messages = []
    st.session_state.pending_question = None
    st.rerun()

# =========================================
# 🌟 フッター
# =========================================

st.markdown("""
<div style="
    text-align: center;
    color: #77718e;
    padding: 20px 8px;
    line-height: 1.9;
">
    🐼 🐸 🐰<br>
    <b>わくわく！Pythonラボ</b><br>
</div>
""", unsafe_allow_html=True)
