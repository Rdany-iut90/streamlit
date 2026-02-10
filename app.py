import os
import requests
import streamlit as st
from PIL import Image


PREDICT_PATH = "/computer_vision" 
DEFAULT_API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


REQUEST_TIMEOUT_SECONDS = 120 

st.set_page_config(
    page_title="Cat vs Dog Classifier", 
    page_icon="🐶", 
    layout="centered"
)

st.title("🐱 Chat ou Chien ? 🐶")
st.caption("Uploade une image pour que le modèle CNN l'analyse via l'API.")


with st.sidebar:
    st.header("⚙️ Configuration")
    api_base_url = st.text_input(
        "URL de base de l'API",
        value=DEFAULT_API_BASE_URL,
        help="http://localhost:8000",
    ).strip()
    
    if st.button("Tester la connexion", use_container_width=True):
        if not api_base_url:
            st.error("L'URL est vide.")
        else:
            try:
                
                response = requests.get(f"{api_base_url.rstrip('/')}/", timeout=5)
                if response.status_code == 200:
                    st.success(f"Connecté ! (Status: {response.status_code})")
                else:
                    st.warning(f"Réponse inattendue : {response.status_code}")
            except Exception as e:
                st.error(f"Erreur de connexion : {e}")


uploaded_file = st.file_uploader("Choisis une image (JPG, PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # 2. Affichage de l'image uploadée
    col1, col2 = st.columns([1, 1])
    
    with col1:
        image = Image.open(uploaded_file)
        st.image(image, caption="Image envoyée", use_container_width=True)

    with col2:
        st.write("### Analyse")
        if st.button("Lancer la prédiction", type="primary", use_container_width=True):
            
            if not api_base_url:
                st.error("Configure l'URL de l'API dans la barre latérale.")
            else:
                predict_url = f"{api_base_url.rstrip('/')}{PREDICT_PATH}"
                
                
                uploaded_file.seek(0)
                
                
                files = {
                    "file": (uploaded_file.name, uploaded_file, uploaded_file.type)
                }

                with st.spinner("Le modèle analyse l'image (cela peut prendre du temps)..."):
                    try:
                        response = requests.post(
                            predict_url, 
                            files=files, 
                            timeout=REQUEST_TIMEOUT_SECONDS
                        )
                        response.raise_for_status()
                        data = response.json()
                        

                        raw_pred = data.get("predictions")
                        
                        if raw_pred:
                            score = float(raw_pred)
                            
                          
                            is_dog = score > 0.5
                            confidence = score if is_dog else (1 - score)
                            
                            st.divider()
                            if is_dog:
                                st.success(f"🐶 C'est un **CHIEN** !")
                            else:
                                st.info(f"🐱 C'est un **CHAT** !")
                                
                            st.progress(score, text=f"Score brut du modèle : {score:.4f}")
                            st.caption("0 = Chat | 1 = Chien")
                            
                        else:
                            st.error("Pas de prédiction trouvée dans la réponse API.")
                            st.json(data)

                    except requests.exceptions.Timeout:
                        st.error("L'API a mis trop de temps à répondre. Le chargement du modèle est peut-être trop lourd.")
                    except requests.exceptions.ConnectionError:
                        st.error("Impossible de joindre l'API. Vérifie qu'elle tourne bien.")
                    except Exception as e:
                        st.error(f"Erreur : {e}")