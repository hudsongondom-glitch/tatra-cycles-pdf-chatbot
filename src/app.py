import streamlit as st                          # [streamlit, pip] Builds a web page from Python. 'as st' = a short nickname
from ask import answer                          # [ours] Borrow your answer() function

st.title("🚲 Tatra Cycles Help Assistant")      # [streamlit] Big heading
st.caption("Answers only from Tatra Cycles documents")   # [streamlit] Small grey text under the heading

if "messages" not in st.session_state:          # [streamlit] session_state = the notebook that survives each rerun. 'not in' = "doesn't exist yet"
    st.session_state.messages = []              # First visit: start an empty chat history

for msg in st.session_state.messages:           # Redraw every earlier message after each wipe
    with st.chat_message(msg["role"]):          # [streamlit] A chat bubble. 'with' = everything indented below goes inside the bubble
        st.markdown(msg["content"])             # [streamlit] Show text, with formatting

question = st.chat_input("Ask about returns, warranty, servicing...")   # [streamlit] The typing box at the bottom
if question:                                    # Only runs after you've typed something
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Searching the documents..."):   # [streamlit] A loading animation while we wait
            reply = answer(question)
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})   # Save the reply in the notebook