from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader, WebBaseLoader, YoutubeLoader
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import os
import tempfile

def inicializar_llm(modelo="llama-3.3-70b-versatile"):
    return ChatGroq(api_key=os.getenv('GROQ_API_KEY'), model=modelo, temperature=0)

def processar_arquivo(pdf_file):
    # Salva temporariamente para o Loader ler
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(pdf_file.getvalue())
        loader = PyPDFLoader(tmp.name)
        paginas = loader.load()
    return "\n".join([p.page_content for p in paginas])

def processar_url(url):
    if "youtube.com" in url or "youtu.be" in url:
        loader = YoutubeLoader.from_youtube_url(url, add_video_info=False, language=['pt', 'en'])
    else:
        loader = WebBaseLoader(url)
    
    docs = loader.load()
    return "\n".join([d.page_content for d in docs])

def buscar_resposta(llm, historico_mensagens):
    langchain_msgs = []
    for msg in historico_mensagens:
        if msg['role'] == 'user':
            langchain_msgs.append(HumanMessage(content=msg['content']))
        elif msg['role'] == 'assistant':
            langchain_msgs.append(AIMessage(content=msg['content']))
        elif msg['role'] == 'system':
            langchain_msgs.append(SystemMessage(content=msg['content']))
    
    resposta = llm.invoke(langchain_msgs)
    return resposta.content