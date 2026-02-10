import streamlit as st
from dotenv import load_dotenv
from chatbot_logic import inicializar_llm, buscar_resposta, processar_arquivo, processar_url

load_dotenv()

st.set_page_config(page_title='ChatBot', layout="wide")

def main():
    st.title('🤖 Chatbot Inteligente')

    # Sidebar para ferramentas
    with st.sidebar:
        st.header("Configurações")
        
        # Botão Limpar Chat
        if st.button("Limpar Histórico de Conversa"):
            st.session_state.mensagens = []
            st.rerun()

        st.divider()
        
        # Upload de PDF
        arquivo_pdf = st.file_uploader("Faça upload de um PDF", type=["pdf"])
        
        # Input de URL (Site ou YouTube)
        url_input = st.text_input("Cole uma URL (Site ou YouTube)")
        
        if st.button("Processar Conteúdo"):
            conteudo = ""
            if arquivo_pdf:
                conteudo = processar_arquivo(arquivo_pdf)
            elif url_input:
                conteudo = processar_url(url_input)
            
            if conteudo:
                # Adiciona o conteúdo extraído como contexto invisível para a IA
                st.session_state.mensagens.append({
                    "role": "system", 
                    "content": f"Contexto adicional extraído: {conteudo[:5000]}" # Limitando para não estourar tokens
                })
                st.success("Conteúdo processado com sucesso!")

    # Inicializa o histórico
    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []

    llm = inicializar_llm()

    # Exibe histórico (filtrando mensagens de sistema)
    for msg in st.session_state.mensagens:
        if msg['role'] != 'system':
            with st.chat_message(msg['role']):
                st.write(msg['content'])

    if pergunta := st.chat_input('Como posso ajudar com esse conteúdo?'):
        st.chat_message('user').write(pergunta)
        st.session_state.mensagens.append({'role': 'user', 'content': pergunta})

        with st.chat_message('assistant'):
            conteudo_resposta = buscar_resposta(llm, st.session_state.mensagens)
            st.write(conteudo_resposta)
            
        st.session_state.mensagens.append({'role': 'assistant', 'content': conteudo_resposta})

if __name__ == "__main__":
    main()