import os
import streamlit as st
import streamlit.components.v1 as components
import requests
from spacy import displacy

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

# ------------------------
# Session state
# ------------------------
if "access_token" not in st.session_state:
    st.session_state.access_token = None
if "username" not in st.session_state:
    st.session_state.username = None
if "page" not in st.session_state:
    st.session_state.page = "Login"

# Flash messages
if "flash_message" not in st.session_state:
    st.session_state.flash_message = None
if "flash_type" not in st.session_state:
    st.session_state.flash_type = None


# ------------------------
# Helpers
# ------------------------
def is_logged_in():
    return st.session_state.access_token is not None


def auth_headers():
    return {"Authorization": f"Bearer {st.session_state.access_token}"}


# ------------------------
# Sidebar
# ------------------------
def show_sidebar():
    if is_logged_in():
        return st.sidebar.radio(
            "Navigation", ["Upload Document", "Ask Question", "Logout"], index=0
        )
    else:
        return st.sidebar.radio(
            "Navigation", ["Register", "Login"], index=1
        )


# -------------------------------
# Helper to render entities
# -------------------------------
def render_entities(answer_text, entities):
    if not entities:
        return answer_text

    doc_dict = {"text": answer_text, "ents": [], "title": None}
    for ent in entities:
        doc_dict["ents"].append({
            "start": ent["start"],
            "end": ent["end"],
            "label": ent["label"]
        })

    html = displacy.render(doc_dict, style="ent", manual=True)
    return f'<div style="overflow-x:auto; padding:5px">{html}</div>'


# ------------------------
# Navigation
# ------------------------
st.session_state.page = show_sidebar()
page = st.session_state.page

# ------------------------
# Flash message display
# ------------------------
if st.session_state.flash_message:
    if st.session_state.flash_type == "success":
        st.success(st.session_state.flash_message)
    elif st.session_state.flash_type == "error":
        st.error(st.session_state.flash_message)

    st.session_state.flash_message = None
    st.session_state.flash_type = None


# ------------------------
# Pages
# ------------------------

# ----- Register -----
if page == "Register":
    st.title("📝 Register")
    username = st.text_input("Username", key="reg_username")
    password = st.text_input("Password", type="password", key="reg_password")

    if st.button("Register"):
        try:
            response = requests.post(
                f"{API_BASE_URL}/register",
                json={"username": username, "password": password}
            )

            if response.status_code == 201:
                st.session_state.flash_message = "User registered successfully. Please log in."
                st.session_state.flash_type = "success"
                st.session_state.page = "Login"
                st.experimental_rerun()
            else:
                st.session_state.flash_message = response.text
                st.session_state.flash_type = "error"
                st.experimental_rerun()

        except requests.exceptions.ConnectionError:
            st.session_state.flash_message = "Cannot connect to FastAPI backend."
            st.session_state.flash_type = "error"
            st.experimental_rerun()


# ----- Login -----
elif page == "Login":
    st.title("🔐 Login")
    username = st.text_input("Username", key="login_username")
    password = st.text_input("Password", type="password", key="login_password")

    if st.button("Login"):
        try:
            response = requests.post(
                f"{API_BASE_URL}/token",
                data={"username": username, "password": password},
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

            if response.status_code == 200:
                data = response.json()
                st.session_state.access_token = data["access_token"]
                st.session_state.username = username

                st.session_state.flash_message = f"Logged in as {username}"
                st.session_state.flash_type = "success"
                st.experimental_rerun()
            else:
                st.error("Invalid credentials")

        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to FastAPI backend.")


# ----- Upload Document -----
elif page == "Upload Document":
    st.title("📄 Upload PDF Document")
    st.markdown(f"Logged in as: **{st.session_state.username}**")

    uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])
    if uploaded_file and st.button("Upload"):
        try:
            files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
            response = requests.post(
                f"{API_BASE_URL}/documents/upload",
                headers=auth_headers(),
                files=files
            )
            if response.status_code == 200:
                st.success("Document uploaded successfully!")
                st.json(response.json())
            else:
                st.error(response.text)
        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to FastAPI backend.")


# ----- Ask Question -----
elif page == "Ask Question":
    st.title("❓ Ask a Question")
    st.markdown(f"Logged in as: **{st.session_state.username}**")

    question = st.text_area("Question", max_chars=1000)
    top_k = st.slider("Top K Chunks", 1, 10, 5)

    if st.button("Ask"):
        try:
            response = requests.post(
                f"{API_BASE_URL}/ask",
                headers={**auth_headers(), "Content-Type": "application/json"},
                json={"question": question, "top_k": top_k}
            )

            if response.status_code == 200:
                data = response.json()
                st.subheader("✅ Answer")

                answer = data["answer"]
                entities = data.get("entities", [])

                if entities:
                    doc_dict = {
                        "text": answer,
                        "ents": [
                            {
                                "start": e["start"],
                                "end": e["end"],
                                "label": e["label"]
                            } for e in entities
                        ],
                        "title": None
                    }
                    ent_html = displacy.render(doc_dict, style="ent", manual=True)
                    components.html(ent_html, height=200, scrolling=True)
                else:
                    st.text(answer)
            else:
                st.error(response.text)

        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to FastAPI backend.")


# ----- Logout -----
elif page == "Logout":
    if st.button("Logout"):
        st.session_state.access_token = None
        st.session_state.username = None

        st.session_state.flash_message = "Logged out successfully"
        st.session_state.flash_type = "success"
        st.experimental_rerun()