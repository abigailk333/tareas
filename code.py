# app.py
import streamlit as st
import requests
import json

# ====================================================================
# ⚠️ IMPORTANTE: REEMPLAZA ESTA URL con el ENLACE RAW de tu archivo JSON en GitHub
# ====================================================================
GITHUB_RAW_URL = "https://raw.githubusercontent.com/TuUsuario/TuRepositorio/main/preguntas_autoestima_tiktok.json"
# --------------------------------------------------------------------

@st.cache_data
def load_questions(url):
    """Carga las preguntas desde la URL raw de GitHub."""
    try:
        response = requests.get(url)
        response.raise_for_status()  # Lanza un error para códigos de estado HTTP 4xx/5xx
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error al cargar los datos desde GitHub. Revisa la URL y la conexión: {e}")
        return None
    except json.JSONDecodeError:
        st.error("Error al decodificar el archivo JSON. Asegúrate de que el formato es correcto.")
        return None

def initialize_session_state():
    """Inicializa las variables de estado si aún no existen."""
    if 'questions' not in st.session_state:
        st.session_state.questions = load_questions(GITHUB_RAW_URL)
        if st.session_state.questions is None:
            # Si no se cargaron, no inicializamos el quiz
            return
        
    if 'current_index' not in st.session_state:
        st.session_state.current_index = 0
    if 'score' not in st.session_state:
        st.session_state.score = 0
    if 'answered' not in st.session_state:
        st.session_state.answered = False
    if 'user_answer' not in st.session_state:
        st.session_state.user_answer = None

def handle_submit():
    """Maneja la lógica cuando el usuario pulsa 'Responder'."""
    q_data = st.session_state.questions[st.session_state.current_index]
    
    # 1. Verificar si se ha seleccionado una opción
    if st.session_state.user_answer is None:
        st.warning("🚨 Por favor, selecciona una opción antes de responder.")
        return

    # 2. Registrar la respuesta y retroalimentación
    if not st.session_state.answered:
        st.session_state.answered = True
        
        # 3. Comprobar si es correcta
        if st.session_state.user_answer == q_data['correct_index']:
            st.session_state.score += 1
            st.success("✅ ¡Correcto! Has acertado.")
        else:
            st.error("❌ Incorrecto. La respuesta correcta está marcada abajo.")
        
        # 4. Mostrar la justificación (retroalimentación)
        st.info(f"**Justificación:** {q_data['rationale']}")
        
        # 5. Marcar la opción correcta visualmente
        # Esto se maneja en la función principal de renderizado

def next_question():
    """Avanza al siguiente índice de pregunta y resetea el estado."""
    st.session_state.current_index += 1
    st.session_state.answered = False
    st.session_state.user_answer = None

def render_question(q_data, index):
    """Renderiza la pregunta actual con sus opciones."""
    st.markdown(f"## Pregunta {index + 1} de {len(st.session_state.questions)}")
    st.markdown(f"### {q_data['question']}")

    # Radio buttons para las opciones
    user_choice = st.radio(
        "Elige la opción que consideres correcta:",
        q_data['options'],
        index=None,  # No seleccionado por defecto
        key="radio_options"
    )

    # Si el usuario hace una selección (o si ya respondió y volvemos a renderizar)
    if user_choice is not None:
        # Encontramos el índice de la opción seleccionada
        st.session_state.user_answer = q_data['options'].index(user_choice)

    # Contenedor para el botón de Responder/Siguiente
    col1, col2 = st.columns([1, 1])

    with col1:
        if not st.session_state.answered:
            # Botón de Responder
            st.button("Responder", on_click=handle_submit, use_container_width=True)
        else:
            # Botón de Siguiente
            if st.session_state.current_index < len(st.session_state.questions) - 1:
                st.button("Siguiente Pregunta ➡️", on_click=next_question, use_container_width=True)
            else:
                st.button("Ver Resultado Final 🏁", on_click=next_question, use_container_width=True)
                
    # Lógica para resaltar la respuesta correcta después de responder
    if st.session_state.answered:
        correct_option_text = q_data['options'][q_data['correct_index']]
        
        # Resaltar la opción correcta
        st.markdown(f"**Respuesta Correcta:** `{correct_option_text}`")


# ====================================================================
# LÓGICA PRINCIPAL DE LA APLICACIÓN
# ====================================================================

st.set_page_config(
    page_title="Autoestima y Estética en TikTok", 
    layout="centered"
)

initialize_session_state()

st.title("🧠 Quiz: Autoestima y Modelos Estéticos en TikTok")
st.caption("Responde una a una las preguntas para evaluar tu conocimiento sobre este fenómeno social y psicológico en adolescentes (13–17 años).")

st.markdown("---")

if 'questions' not in st.session_state or st.session_state.questions is None:
    # Se mostró un error de carga en la función initialize_session_state
    st.stop()
    
num_questions = len(st.session_state.questions)
current_index = st.session_state.current_index

# --- FASE DE QUIZ ---
if current_index < num_questions:
    q_data = st.session_state.questions[current_index]
    render_question(q_data, current_index)

# --- FASE FINAL DE RESULTADOS ---
else:
    st.header("🏁 ¡Cuestionario Finalizado!")
    st.subheader("Tu Resultado Final")
    
    final_score = st.session_state.score
    percentage = (final_score / num_questions) * 100
    
    st.metric(label="Puntuación Total", value=f"{final_score} / {num_questions}", delta=f"{percentage:.2f}%")
    
    if percentage >= 80:
        st.balloons()
        st.success("¡Excelente trabajo! Demuestras un alto nivel de comprensión del tema.")
    elif percentage >= 50:
        st.warning("Buen intento. Repasa los conceptos clave para mejorar tu puntuación.")
    else:
        st.error("Es un buen momento para repasar la influencia de TikTok y sus efectos psicológicos en la autoestima adolescente.")
    
    # Opción para reiniciar el quiz
    if st.button("Reiniciar Cuestionario"):
        for key in ['current_index', 'score', 'answered', 'user_answer']:
            del st.session_state[key]
        st.rerun()
