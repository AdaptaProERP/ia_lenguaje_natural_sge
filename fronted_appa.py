import streamlit as st
from backend_appa import chat

def main():
    st.title("Bienvenido")

    #crea la variable de session del historial del chat
    if "messages" not in st.session_state:
        st.session_state.messages = []

    #muestra el historial 
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    #chat input
    if promt := st.chat_input("Escribe tu mensaje aqui..."):
        with st.chat_message("user"):
            st.markdown(promt)

        #se guarda en el historial
        st.session_state.messages.append({"role": "user", "content": promt})

        with st.chat_message("assistant"):
            try:
                respuesta = chat(promt)
                st.markdown(respuesta)
                st.session_state.messages.append({"role": "assistant", "content": respuesta})
            except Exception as e:
                st.error(f"Error: {str(e)}")

if __name__ == '__main__':
    main()