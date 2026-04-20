import streamlit as st
import time
from datetime import datetime
from supabase import create_client, Client
import hashlib
import streamlit.components.v1 as components

# ==========================================
# 0. STREAMLIT PAGE CONFIGURATION
# ==========================================
st.set_page_config(page_title="Aura Tutor - Learner", page_icon="🎓", layout="wide")
# --- 🔒 SECURITY LOCK ---
if 'user' not in st.session_state or st.session_state.user is None:
    st.warning("⚠️ Please log in to play.")
    st.switch_page("app.py")

if st.session_state.user.user_metadata.get('role') != 'learner':
    st.error("⛔ Unauthorized. This area is for learners only.")
    st.stop()

# Récupérer le pseudo automatiquement depuis Supabase
if 'user_name' not in st.session_state or not st.session_state.user_name:
    st.session_state.user_name = st.session_state.user.user_metadata.get('gamer_tag', 'Player')
# ------------------------
# ==========================================
# ÉCRAN DE CHARGEMENT (PRELOADER)
# ==========================================
st.markdown("""
    <style>
    #custom-loader {
        position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
        background: linear-gradient(135deg, #141E30, #243B55);
        z-index: 99999; display: flex; flex-direction: column;
        justify-content: center; align-items: center;
        animation: fadeOut 0.8s ease-in-out 2.5s forwards; 
    }
    .loader-text {
        color: white; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        font-size: 24px; font-weight: bold; margin-top: 20px;
        letter-spacing: 2px; animation: pulse 1.5s infinite;
    }
    @keyframes pulse { 0% { opacity: 0.6; } 50% { opacity: 1; } 100% { opacity: 0.6; } }
    @keyframes fadeOut { to { opacity: 0; visibility: hidden; z-index: -1; } }
    </style>
    <div id="custom-loader">
        <img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Travel%20and%20places/Rocket.png" width="200" style="border-radius: 20px; filter: drop-shadow(0 0 30px rgba(0,0,0,0.5));">
        <div class="loader-text">INITIALIZING AURA TUTOR...</div>
    </div>
""", unsafe_allow_html=True)

# Injection de CSS personnalisé (Playful UI, Gamification & Login)
st.markdown("""
    <style>
    body { font-family: 'Nunito', 'Segoe UI', sans-serif; }
    .main-title { text-align: center; color: #2c3e50; font-weight: 900; letter-spacing: -1px;}
    .sub-title { text-align: center; color: #7f8c8d; font-size: 16px; margin-bottom: 30px; letter-spacing: 1px; }
    
    /* --- HERO SECTION PLAYFUL --- */
    .hero-container { position: relative; }
    .hero-title { font-size: 4rem; font-weight: 900; line-height: 1.1; color: #1a2b3c; margin-bottom: 20px; }
    .hero-highlight { color: #f39c12; text-decoration: underline; text-decoration-color: #ffeaa7; text-decoration-thickness: 8px;}
    .hero-text { font-size: 1.2rem; color: #555; line-height: 1.6; margin-bottom: 30px; font-weight: 600; }
    .hero-image { width: 100%; max-width: 600px; animation: float3d 6s ease-in-out infinite; filter: drop-shadow(0px 20px 20px rgba(0,0,0,0.15)); z-index: 10; position: relative;}
    
    /* ÉLÉMENTS FLOTTANTS EN ARRIÈRE-PLAN */
    .floating-shape { position: absolute; pointer-events: none; z-index: 0; opacity: 0.8; animation: float-random 8s ease-in-out infinite alternate; font-size: 30px; }
    .shape1 { top: 10%; left: 5%; font-size: 40px; animation-delay: 0s; }
    .shape2 { top: 40%; left: 45%; font-size: 30px; animation-delay: 1s; }
    .shape3 { bottom: 10%; left: 20%; font-size: 50px; animation-delay: 2s; transform: rotate(15deg); }
    .shape4 { top: 20%; right: 10%; font-size: 35px; animation-delay: 3s; }
    .shape5 { top: 10%; right: 20%; font-size: 50px; animation-delay: 3s; }
    @keyframes float-random { 0% { transform: translate(0,0) rotate(0deg); } 100% { transform: translate(20px, -20px) rotate(20deg); } }

    /* --- CARTES IMPACT INCLINÉES --- */
    .impact-container { display: flex; justify-content: center; gap: 40px; margin: 60px 0; flex-wrap: wrap; }
    .impact-card { 
        background: #e0f7fa; border-radius: 20px; padding: 30px 20px; text-align: center; width: 250px;
        box-shadow: 0 10px 20px rgba(0,0,0,0.05); transition: all 0.3s ease; border: 3px solid #b2ebf2;
    }
    .impact-card:nth-child(1) { transform: rotate(-3deg); background: #fff3e0; border-color: #ffe0b2; }
    .impact-card:nth-child(2) { transform: translateY(-10px); background: #f3e5f5; border-color: #e1bee7; }
    .impact-card:nth-child(3) { transform: rotate(3deg); background: #e8f5e9; border-color: #c8e6c9; }
    .impact-card:hover { transform: translateY(-15px) rotate(0deg) scale(1.05); box-shadow: 0 15px 25px rgba(0,0,0,0.1); z-index: 10; }
    .impact-number { font-size: 3.5rem; font-weight: 900; color: #2c3e50; margin: 10px 0 0 0; line-height: 1; }
    .impact-number span { color: #f39c12; }
    .impact-label { font-size: 14px; color: #7f8c8d; font-weight: 700; margin-top: 5px; }
    .impact-icon { font-size: 60px; margin-top: -50px; }

    /* --- NOUVEAU DESIGN : CARTES DE MISSIONS AUDEMY-STYLE --- */
    .mission-card {
        border: 3px solid #2c3e50;
        border-radius: 12px;
        overflow: hidden;
        margin-bottom: 10px;
        box-shadow: 4px 6px 0px rgba(44,62,80,0.15);
        background-color: white;
        background-image: linear-gradient(to right, #f1f2f6 1px, transparent 1px), linear-gradient(to bottom, #f1f2f6 1px, transparent 1px);
        background-size: 20px 20px;
        position: relative;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .mission-card:hover {
        transform: translateY(-5px);
        box-shadow: 4px 12px 0px rgba(44,62,80,0.2);
    }
    .mission-top { height: 65px; border-bottom: 3px solid #2c3e50; width: 100%; }
    .mission-icon { position: absolute; right: 20px; top: 40px; font-size: 40px; z-index: 5; filter: drop-shadow(2px 4px 0px rgba(0,0,0,0.1)); }
    .mission-content { padding: 20px; }
    .mission-header { display: flex; align-items: center; gap: 12px; margin-bottom: 10px; }
    .mission-count {
        font-size: 24px; font-weight: 900; background: white; padding: 5px 12px;
        border: 2px solid #2c3e50; box-shadow: 2px 2px 0px rgba(44,62,80,0.1); color: #2c3e50; border-radius: 8px;
    }
    .mission-title { font-size: 20px; font-weight: 800; color: #2c3e50; line-height: 1.1; }
    .mission-desc { font-size: 13px; color: #555; background: rgba(255,255,255,0.85); padding: 5px; border-radius: 5px; line-height: 1.4; margin-top:5px; font-weight:600;}

    .avatar-container { text-align: center; margin-bottom: 10px; animation: float3d 4s ease-in-out infinite; }
    
    /* --- BARRE DE SCORE GAMIFIÉE --- */
    .score-card { background: linear-gradient(135deg, #141E30, #243B55); color: white; padding: 20px; border-radius: 25px; text-align: center; box-shadow: 0 10px 30px rgba(0,0,0,0.3); border: 4px solid #34495e;}
    .streak-badge { background: #ff9f43; color: white; padding: 5px 12px; border-radius: 20px; font-weight: 900; font-size: 14px; display: inline-block; margin-top: 10px; animation: pulse-glow 2s infinite; }
    @keyframes pulse-glow { 0% { box-shadow: 0 0 0 0 rgba(255, 159, 67, 0.7); } 70% { box-shadow: 0 0 0 10px rgba(255, 159, 67, 0); } 100% { box-shadow: 0 0 0 0 rgba(255, 159, 67, 0); } }
    
    .level-bar-bg { background: rgba(255,255,255,0.2); height: 12px; border-radius: 10px; margin-top: 15px; overflow: hidden; position: relative;}
    .level-bar-fill { background: #2ecc71; height: 100%; border-radius: 10px; transition: width 0.5s ease; }
    .level-text { font-size: 12px; font-weight: bold; margin-top: 5px; color: #bdc3c7; display: flex; justify-content: space-between;}
    
    .stButton>button { border-radius: 30px; font-weight: 800; transition: all 0.3s ease; box-shadow: 0 6px 12px rgba(0,0,0,0.1); border: none; padding: 10px 20px;}
    .stButton>button:hover { transform: translateY(-3px); box-shadow: 0 10px 20px rgba(0,0,0,0.15); }
    
    /* Sponsors animés */
    .sponsor-section { margin-top: 60px; padding: 40px 0; text-align: center; overflow: hidden; }
    .sponsor-title { font-size: 14px; color: #95a5a6; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 30px; font-weight: 800; }
    .marquee-wrapper { width: 100%; overflow: hidden; position: relative; }
    .marquee-wrapper::before, .marquee-wrapper::after { content: ""; position: absolute; top: 0; width: 100px; height: 100%; z-index: 2; }
    .marquee-wrapper::before { left: 0; background: linear-gradient(to right, white 0%, rgba(255,255,255,0) 100%); }
    .marquee-wrapper::after { right: 0; background: linear-gradient(to left, white 0%, rgba(255,255,255,0) 100%); }
    .marquee-container { display: flex; width: 200%; animation: scroll 20s linear infinite; align-items: center; }
    .sponsor-logo { height: 35px; margin: 0 40px; filter: grayscale(100%) opacity(0.5); transition: all 0.3s ease; object-fit: contain; }
    .sponsor-text-logo { font-size: 26px; font-weight: 900; color: #2c3e50; margin: 0 40px; filter: grayscale(100%) opacity(0.5); transition: all 0.3s ease; font-family: 'Arial Black', sans-serif; letter-spacing: -1px; }
    .sponsor-logo:hover, .sponsor-text-logo:hover { filter: grayscale(0%) opacity(1); transform: scale(1.1); color: #f39c12; }
    @keyframes scroll { 0% { transform: translateX(0); } 100% { transform: translateX(-50%); } }

    /* --- LOGIN FORM STYLES --- */
    .login-container {
        background: white;
        padding: 40px;
        border-radius: 20px;
        box-shadow: 0 15px 35px rgba(0,0,0,0.1);
        border: 3px solid #f1f2f6;
        text-align: center;
        max-width: 400px;
        margin: 0 auto;
    }
    .auth-input>div>div>input {
        border-radius: 10px;
        border: 2px solid #e2e8f0;
        padding: 10px 15px;
    }
    .auth-input>div>div>input:focus { border-color: #f39c12; box-shadow: none;}
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 1. CONFIGURATION SUPABASE
# ==========================================
SUPABASE_URL = "https://pakatfbkofdrmhkoarpe.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBha2F0ZmJrb2Zkcm1oa29hcnBlIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzU5ODc3MTcsImV4cCI6MjA5MTU2MzcxN30.RpB6Mua6lnhwec9qGo0pPdxoi4zb3KwkAV3B9h1Ifxw"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ==========================================
# 2. BASE DE DONNÉES DES EXERCICES
# ==========================================
exercises_pool = {
    "Linear Equations": [
        {"problem_id": 3001, "type": "choose_1", "question": "Find x in: x + 7 = 15", "choices": ["5", "8", "-8", "22"], "expected_answer": "8", "item_difficulty": 0.2, "hints": ["💡 Hint: Subtract 7 from both sides."]},
        {"problem_id": 3002, "type": "fill_in_1", "question": "Solve: 3x - 4 = 11", "expected_answer": "5", "item_difficulty": 0.5, "hints": ["💡 Hint: Add 4 to both sides."]}
    ],
    "Algebra": [
        {"problem_id": 4001, "type": "fill_in_1", "question": "Solve: 2(x + 3) = 5x - 9", "expected_answer": "5", "item_difficulty": 0.85, "hints": ["💡 Hint: Expand the left side first."]}
    ],
    "Mean;Table": [
        {"problem_id": 5001, "type": "fill_in_1", "question": "Find the mean of the values in the table: 2, 4, 6, 8.", "expected_answer": "5", "item_difficulty": 0.3, "hints": ["💡 Hint: Sum / Count."]}
    ],
    "Probability Compound": [
         {"problem_id": 6001, "type": "fill_in_1", "question": "P(Heads) and P(4) on a die? (Format: a/b)", "expected_answer": "1/12", "item_difficulty": 0.7, "hints": ["💡 Hint: Multiply 1/2 and 1/6."]}
    ],
    "Venn Diagram": [
        {"problem_id": 7001, "type": "choose_1", "question": "What does the middle section represent?", "choices": ["Union", "Intersection", "Difference"], "expected_answer": "Intersection", "item_difficulty": 0.4, "hints": ["💡 Hint: Elements in BOTH."]}
    ],
    "Scatter Plot": [
        {"problem_id": 8001, "type": "choose_1", "question": "Type of correlation for upward points?", "choices": ["Positive", "Negative", "None"], "expected_answer": "Positive", "item_difficulty": 0.3, "hints": ["💡 Hint: Points go up left to right."]}
    ]
}

skill_mapping = { "Linear Equations": 101, "Algebra": 102, "Mean;Table": 103, "Probability Compound": 104, "Venn Diagram": 105, "Scatter Plot": 106 }

# On garde cette fonction comme solution de secours ou pour un affichage simplifié, 
# mais l'UUID de Supabase sera la vraie référence d'identification.
def name_to_id(avatar_name):
    clean_name = str(avatar_name).strip().lower()
    return int(hashlib.md5(clean_name.encode('utf-8')).hexdigest(), 16) % 1000000

# ==========================================
# 3. GESTION DE L'ÉTAT (SESSION STATE)
# ==========================================
if 'step' not in st.session_state:
    st.session_state.update({
        'step': 'setup', 'show_form': False, 
        'user': None, # <-- NOUVEAU: Stockera les infos de l'utilisateur connecté
        'user_name': "", 'subject': "", 'exercises': [],
        'current_index': 0, 'score': 0, 'streak': 0,
        'past_attempts': 0, 'past_successes': 0,
        'attempt_count': 1, 'magic_hint_count': 0, 'start_time': 0.0, 'feedback': "",
        'tutor_mode': 'tutor', 'response_type': 'all', 'item_history': {}
    })

# Vérifier s'il y a une session active (simple check)
if 'user' in st.session_state and st.session_state.user is not None:
    pass # L'utilisateur est déjà connecté

# ==========================================
# 4. INTERFACE UTILISATEUR (UI)
# ==========================================

# Afficher un bouton de déconnexion si l'utilisateur est connecté
col_header_1, col_header_2 = st.columns([4, 1])
with col_header_1:
    st.markdown("<h2 style='color: #2c3e50; font-weight: 900;'>🎓 Aura Tutor <span style='font-size: 14px; font-weight:bold; color:#f39c12;'>xGATES Engine</span></h2>", unsafe_allow_html=True)
with col_header_2:
    if st.session_state.user is not None:
        st.write("") # Espacement
        if st.button("🚪 Logout", key="logout_btn", use_container_width=True):
            try:
                supabase.auth.sign_out()
            except:
                pass
            st.session_state.clear() # Réinitialiser tout l'état
            st.rerun()

# --- ÉCRAN 1 : SETUP & LANDING PAGE ---
if st.session_state.step == 'setup':
    
    if not st.session_state.show_form:
        
        st.markdown("""
            <div class="floating-shape shape1"><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Activities/Sparkles.png" width="45"></div>
            <div class="floating-shape shape2"><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Activities/Puzzle%20Piece.png" width="45"></div>
            <div class="floating-shape shape3"><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Objects/Open%20Book.png" width="55"></div>
            <div class="floating-shape shape5"><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Activities/Trophy.png" width="55"></div>
            <div class="floating-shape shape4"><img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Objects/Light%20Bulb.png" width="45"></div>
        """, unsafe_allow_html=True)

        col_text, col_img = st.columns([1.2, 1], gap="large")
        with col_text:
            st.markdown("""
            <div style="padding-top: 40px;">
                <h1 class='hero-title'>Powering the <span class='hero-highlight'>Future</span> of Adaptive Learning</h1>
                <p class='hero-text'>
                    Our Intelligent Tutoring System transforms access to education. 
                    Trained on real learner interactions to combat concept drift and provide <b>Explainable AI (XAI)</b> feedback.
                </p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Play & Learn Now! 🎮", type="primary"):
                st.session_state.show_form = True
                st.rerun()
        with col_img:
            # Avatar 3D mignon style mascotte
            st.markdown("<div style='text-align: center;'><img src='https://cdn3d.iconscout.com/3d/premium/thumb/student-graduating-from-online-course-5353685-4468641.png' class='hero-image'></div>", unsafe_allow_html=True)

        # --- SECTION IMPACT INCLINÉE ---
        st.markdown("""
            <div style="text-align: center; margin-top: 50px;">
                <h2 style="font-weight: 900; color: #2c3e50;">What We Do</h2>
            </div>
            <div class="impact-container">
                <div class="impact-card">
                    <div class="impact-icon">📚</div>
                    <p class="impact-number">500<span>k+</span></p>
                    <p class="impact-label">Interactions in the ASSISTments dataset</p>
                </div>
                <div class="impact-card">
                    <div class="impact-icon">🧠</div>
                    <p class="impact-number">100<span>%</span></p>
                    <p class="impact-label">Adaptive Engine using xLSTM & LoRA</p>
                </div>
                <div class="impact-card">
                    <div class="impact-icon">🌍</div>
                    <p class="impact-number">1 <span>IN</span> 1</p>
                    <p class="impact-label">Personalized learning path for every student</p>
                </div>
            </div>
        """, unsafe_allow_html=True)

    else:
        # L'utilisateur a cliqué sur "Play & Learn Now!"
        
        # SI NON CONNECTÉ -> AFFICHER LE FORMULAIRE DE LOGIN/SIGNUP
        if st.session_state.user is None:
            _, col_login, _ = st.columns([1, 1.5, 1])
            with col_login:
                st.markdown("<div class='login-container'>", unsafe_allow_html=True)
                st.markdown("<div class='avatar-container'><img src='https://api.dicebear.com/8.x/bottts/svg?seed=Login&baseColor=f39c12' width='100' height='100'></div>", unsafe_allow_html=True)
                st.markdown("<h2 style='color:#2c3e50; font-weight:900;'>Enter the Arena</h2>", unsafe_allow_html=True)
                
                auth_mode = st.radio("Choose Action", ["Sign In", "Sign Up"], horizontal=True, label_visibility="collapsed")
                
                email = st.text_input("Email", placeholder="player@school.edu", key="email_input").strip()
                password = st.text_input("Password", type="password", placeholder="••••••••", key="pwd_input")
                
                # Optionnel : Demander un Gamer Tag uniquement lors de l'inscription
                gamer_tag = ""
                if auth_mode == "Sign Up":
                    gamer_tag = st.text_input("Gamer Tag (Public Name)", placeholder="E.g.: WissalPro", key="tag_input")
                
                st.write("")
                if st.button(f"{auth_mode} 🚀", use_container_width=True, type="primary"):
                    if not email or not password:
                        st.error("⚠️ Email and password are required.")
                    else:
                        with st.spinner("Connecting to servers..."):
                            try:
                                if auth_mode == "Sign Up":
                                    if not gamer_tag:
                                        st.error("⚠️ Gamer Tag is required for sign up.")
                                        st.stop()
                                    
                                    # Créer le compte
                                    res = supabase.auth.sign_up({
                                        "email": email, 
                                        "password": password,
                                        "options": {
                                            "data": {"gamer_tag": gamer_tag} # Stocker le pseudo dans les métadonnées
                                        }
                                    })
                                    if res.user:
                                        st.success("✅ Account created! Signing in...")
                                        # Selon votre config Supabase, vous devrez peut-être re-sélectionner l'utilisateur
                                        # Si "Confirm Email" est désactivé, l'utilisateur est directement loggé
                                        st.session_state.user = res.user
                                        # On récupère le tag depuis les metadata ou l'email par défaut
                                        st.session_state.user_name = res.user.user_metadata.get("gamer_tag", email.split("@")[0])
                                        st.rerun()
                                    else:
                                         st.error("Could not create account.")
                                        
                                else: # Sign In
                                    res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                                    if res.user:
                                        st.session_state.user = res.user
                                        # On récupère le tag depuis les metadata ou l'email par défaut
                                        st.session_state.user_name = res.user.user_metadata.get("gamer_tag", email.split("@")[0])
                                        st.rerun()
                                    else:
                                        st.error("❌ Invalid credentials.")
                            except Exception as e:
                                st.error(f"❌ Authentication error: {str(e)}")
                
                st.markdown("</div>", unsafe_allow_html=True)
                
        # SI CONNECTÉ -> AFFICHER LA GRILLE DE SÉLECTION DES MISSIONS
        else:
            st.markdown(f"""
                <div style='background-color:#e8f5e9; padding:20px; border-radius:15px; border:2px solid #c8e6c9; margin-bottom:40px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); display: flex; align-items: center; justify-content: space-between;'>
                    <h3 style='color: #2e7d32; font-weight:900; margin:0;'>Welcome back, {st.session_state.user_name}! 🎮</h3>
                    <span style='font-size: 14px; color: #555;'>Prepare Your Loadout</span>
                </div>
            """, unsafe_allow_html=True)
            
            c_diff, c_type = st.columns(2)
            with c_diff:
                mode_input = st.radio("Difficulty:", ["tutor", "test"], format_func=lambda x: "🟢 Practice (Hints)" if x == "tutor" else "🔴 Hardcore (No Hints)")
            with c_type:
                type_input = st.selectbox("Quest Type:", ["all", "choose_1", "fill_in_1"], format_func=lambda x: "🔀 All" if x == "all" else ("🔘 Multiple Choice" if x == "choose_1" else "⌨️ Boss Fights (Input)"))

            st.divider()
            st.markdown("<h2 style='text-align: center; color: #2c3e50; font-weight:900; margin-bottom:30px;'>2. Explore our Games</h2>", unsafe_allow_html=True)

            subject_meta = {
                "Linear Equations": {"color": "#b2f5ea", "icon": "📏", "desc": "Includes finding x, variables, and balancing."},
                "Algebra":          {"color": "#e1bee7", "icon": "🧮", "desc": "Includes expanding, factorizing, and solving."},
                "Mean;Table":       {"color": "#ffecb3", "icon": "📊", "desc": "Includes averages, data tables, and frequencies."},
                "Probability Compound": {"color": "#c8e6c9", "icon": "🎲", "desc": "Includes coin tosses, dice rolls, and events."},
                "Venn Diagram":     {"color": "#f8bbd0", "icon": "⭕", "desc": "Includes intersections, unions, and visual sets."},
                "Scatter Plot":     {"color": "#bbdefb", "icon": "📈", "desc": "Includes correlations, trends, and data points."}
            }

            cols = st.columns(3)
            for i, (subj, exercises) in enumerate(exercises_pool.items()):
                meta = subject_meta.get(subj, {"color": "#eee", "icon": "📝", "desc": "Practice exercises."})
                
                with cols[i % 3]:
                    st.markdown(f"""
                    <div class="mission-card">
                        <div class="mission-top" style="background-color: {meta['color']};"></div>
                        <div class="mission-icon">{meta['icon']}</div>
                        <div class="mission-content">
                            <div class="mission-header">
                                <div class="mission-count">{len(exercises)}</div>
                                <div class="mission-title">{subj}</div>
                            </div>
                            <div class="mission-desc">{meta['desc']}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button(f"🎮 Play {subj}", key=f"btn_{subj}", use_container_width=True):
                        # Logique de lancement de session
                        raw_exercises = exercises_pool[subj]
                        filtered_exercises = [exo for exo in raw_exercises if exo['type'] == type_input] if type_input != "all" else raw_exercises
                        if not filtered_exercises: filtered_exercises = raw_exercises
                   
                        st.session_state.update({
                            'subject': subj, 'tutor_mode': mode_input, 'response_type': type_input,
                            'exercises': sorted(filtered_exercises, key=lambda x: x['item_difficulty']), 'start_time': time.time(), 'step': 'exercise'
                        })
                        try:
                            # IMPORTANT : On utilise le VRAI ID utilisateur fourni par Supabase Auth (UUID)
                            # Si c'est un UUID string, assurez-vous que la colonne 'user_id' dans votre BDD accepte du texte,
                            # OU hachez l'UUID si la colonne doit absolument rester un entier (int8).
                            # Ici on utilise le hash de l'email pour s'assurer que c'est un entier (temporaire si besoin).
                            real_user_id = name_to_id(st.session_state.user.email) 
                            
                            supabase.table("xGATES").insert({
                                "interaction_id": int(time.time()*1000), 
                                "user_id": real_user_id, 
                                "skill_id": skill_mapping.get(subj, 999),
                                "problem_id": 0, "tutor_mode": mode_input, "answer_type": type_input, "created_at": datetime.now().isoformat()
                            }).execute()
                        except Exception as e: 
                            print("Erreur initialisation session:", e)
                        st.rerun()

    # --- FOOTER SPONSORS ANIMÉ ---
    st.markdown("""
<div class="sponsor-section">
<div class="sponsor-title">Exercises & Knowledge Base Created In Collaboration With</div>
<div class="marquee-wrapper">
<div class="marquee-container">
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/2/2f/Google_2015_logo.svg" alt="Google">
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/0/01/LinkedIn_Logo.svg" alt="LinkedIn">
<span class="sponsor-text-logo">ASSISTments</span>
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/9/96/Microsoft_logo_%282012%29.svg" alt="Microsoft">
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/7/7b/Meta_Platforms_Inc._logo.svg" alt="Meta">
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/5/51/IBM_logo.svg" alt="IBM">
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/2/2f/Google_2015_logo.svg" alt="Google">
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/0/01/LinkedIn_Logo.svg" alt="LinkedIn">
<span class="sponsor-text-logo">ASSISTments</span>
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/9/96/Microsoft_logo_%282012%29.svg" alt="Microsoft">
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/7/7b/Meta_Platforms_Inc._logo.svg" alt="Meta">
<img class="sponsor-logo" src="https://upload.wikimedia.org/wikipedia/commons/5/51/IBM_logo.svg" alt="IBM">
</div></div></div>
""", unsafe_allow_html=True)

# --- ÉCRAN 2 : EXERCICE ---
elif st.session_state.step == 'exercise':
    exo = st.session_state.exercises[st.session_state.current_index]
    col_main, col_sidebar = st.columns([2.5, 1])
   
    with col_sidebar:
        # LOGIQUE DE NIVEAU GAMIFIÉE
        level = (st.session_state.score // 50) + 1
        xp_in_current_level = st.session_state.score % 50
        progress_pct = min(100, max(0, (xp_in_current_level / 50) * 100))
        
        streak_display = f"<div class='streak-badge'>🔥 {st.session_state.streak} Streak!</div>" if st.session_state.streak >= 2 else ""

        st.markdown(f"""
<div class="score-card">
<div class="avatar-container" style="margin-bottom: 5px;">
<img src="https://api.dicebear.com/8.x/bottts/svg?seed={st.session_state.user_name}&baseColor=f39c12" width="90" height="90" style="filter: drop-shadow(0 5px 10px rgba(0,0,0,0.3));">
</div>
<h3 style="margin-bottom: 0;">{st.session_state.user_name}</h3>
<span style="font-size:12px; color:#f1c40f; font-weight:bold;">LVL {level} Scholar</span><br>
{streak_display}
<div class="level-bar-bg">
<div class="level-bar-fill" style="width: {progress_pct}%;"></div>
</div>
<div class="level-text">
<span>{st.session_state.score} Total XP</span> 
<span>{50 - xp_in_current_level} to LVL {level+1}</span>
</div>
<hr style="margin: 15px 0; border-color: rgba(255,255,255,0.2);">
<div style="font-size: 12px; font-weight:bold; color:#bdc3c7;">{st.session_state.tutor_mode.upper()} MODE</div>
</div>
""", unsafe_allow_html=True)
   
    with col_main:
        elapsed_so_far = time.time() - st.session_state.start_time
        
        components.html(f"""
            <!DOCTYPE html><html><head><style>
            body {{ margin: 0; padding: 0; display: flex; justify-content: center; align-items: center; font-family: 'Segoe UI', sans-serif; overflow: hidden; height: 180px; }}
            .chrono-container {{ display: flex; flex-direction: column; align-items: center; }}
            .chrono-body {{ position: relative; width: 80px; height: 80px; background: #f8fafc; border: 8px solid #f39c12; border-radius: 50%; box-shadow: 0 10px 20px rgba(243, 156, 18, 0.3); }}
            .chrono-dot {{ position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 12px; height: 12px; background: #d35400; border-radius: 50%; z-index: 10; }}
            .chrono-needle {{ position: absolute; bottom: 50%; left: calc(50% - 2.5px); width: 5px; height: 35px; background: #e67e22; border-radius: 3px; transform-origin: bottom center; z-index: 5; }}
            .chrono-time {{ margin-top: 15px; font-size: 20px; font-weight: 900; color: #d35400; background: white; padding: 4px 15px; border-radius: 20px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); border: 2px solid #fdebd0; }}
            </style></head><body>
            <div class="chrono-container"><div class="chrono-body"><div class="chrono-dot"></div><div class="chrono-needle" id="needle"></div></div>
            <div class="chrono-time" id="time-display">{elapsed_so_far:.1f} s</div></div>
            <script>
            let startTime = Date.now() - ({elapsed_so_far} * 1000);
            function update() {{
                let elapsed = (Date.now() - startTime) / 1000;
                document.getElementById('time-display').innerText = elapsed.toFixed(1) + ' s';
                document.getElementById('needle').style.transform = `rotate(${{(elapsed % 60) * 6}}deg)`;
                requestAnimationFrame(update);
            }}
            requestAnimationFrame(update);
            </script></body></html>
        """, height=180)

        st.subheader(f"🧩 Mission {st.session_state.current_index + 1} / {len(st.session_state.exercises)}")
        st.info(f"**{exo['question']}**")
       
        if exo['type'] == "choose_1": reponse = st.radio("Your choice:", exo['choices'], index=None)
        else: reponse = st.text_input("Input your answer:")
       
        if st.session_state.feedback: st.markdown(st.session_state.feedback, unsafe_allow_html=True)
       
        st.write("")
        c1, c2 = st.columns(2)
        with c1:
            if st.session_state.tutor_mode == 'tutor':
                if st.button("💡 Use Hint", use_container_width=True):
                    if st.session_state.magic_hint_count < len(exo.get('hints', [])):
                        st.session_state.feedback = f"<div style='background-color:#fff3cd; color:#856404; padding:10px; border-radius:10px; font-weight:bold;'>{exo['hints'][st.session_state.magic_hint_count]}</div>"
                        st.session_state.magic_hint_count += 1
                        st.session_state.streak = 0
                        st.rerun()
            else: st.markdown("<p style='color:#bdc3c7; text-align:center; font-weight:bold;'><i>Hints Locked (Test Mode)</i></p>", unsafe_allow_html=True)
       
        with c2:
            if st.button("✅ Submit", use_container_width=True, type="primary"):
                if not reponse: st.warning("Answer required!")
                else:
                    prob_id = exo['problem_id']
                    ms_time = (time.time() - st.session_state.start_time) * 1000
                    is_correct = 1 if str(reponse).strip().lower() == str(exo['expected_answer']).strip().lower() else 0
                   
                    points = 10 if is_correct else -5
                    if is_correct and st.session_state.streak >= 2: points += 2
                    st.session_state.score = max(0, st.session_state.score + points)
                    
                    if is_correct: st.session_state.streak += 1
                    else: st.session_state.streak = 0
                   
                    if prob_id not in st.session_state.item_history: dynamic_difficulty = exo['item_difficulty']
                    else: stats = st.session_state.item_history[prob_id]; dynamic_difficulty = 1.0 - (stats['successes'] / stats['attempts']) if stats['attempts'] > 0 else exo['item_difficulty']
                   
                    historical_acc = (st.session_state.past_successes / st.session_state.past_attempts) if st.session_state.past_attempts > 0 else 0.0
                    proba_prediction = historical_acc if st.session_state.past_attempts > 0 else 0.50
                    residu = abs(is_correct - proba_prediction)
                   
                    try:
                        # Utilisation du hash de l'email pour garantir un identifiant unique mais anonymisé en int8
                        real_user_id = name_to_id(st.session_state.user.email)
                        
                        supabase.table("xGATES").insert({
                            "interaction_id": int(time.time()*1000), "user_id": real_user_id, "skill_id": skill_mapping.get(st.session_state.subject, 999),
                            "problem_id": prob_id, "correct": is_correct, "attempt_count": st.session_state.attempt_count, "ms_first_response_time": round(ms_time, 2),
                            "magic_hint_count": st.session_state.magic_hint_count, "position": st.session_state.current_index + 1,
                            "past_successes": st.session_state.past_successes, "past_attempts": st.session_state.past_attempts, "historical_accuracy": round(historical_acc, 2),
                            "gamification_score": st.session_state.score, "item_difficulty": round(dynamic_difficulty, 2),
                            "tutor_mode": st.session_state.tutor_mode, "answer_type": exo['type'], "xlstm_prediction": round(proba_prediction, 4),
                            "residual_error": round(residu, 4), "created_at": datetime.now().isoformat()
                        }).execute()
                    except Exception as e:
                        print("Erreur Supabase lors de la soumission:", e)
                   
                    if prob_id not in st.session_state.item_history: st.session_state.item_history[prob_id] = {'attempts': 0, 'successes': 0}
                    st.session_state.item_history[prob_id]['attempts'] += 1
                    if is_correct: st.session_state.item_history[prob_id]['successes'] += 1

                    st.session_state.past_attempts += 1
                    if is_correct:
                        st.session_state.past_successes += 1
                        st.session_state.feedback = f"<div style='background-color:#d4edda; color:#155724; padding:10px; border-radius:10px;'><b>✅ Epic Success! (+{points} XP)</b></div>"
                        st.session_state.step = 'next_exo'
                    else:
                        st.session_state.attempt_count += 1
                        st.session_state.feedback = f"<div style='background-color:#f8d7da; color:#721c24; padding:10px; border-radius:10px;'><b>❌ Ouch. (-5 XP)</b> Try again!</div>"
                    st.rerun()

# --- ÉCRAN 3 : TRANSITION ---
elif st.session_state.step == 'next_exo':
    st.markdown(st.session_state.feedback, unsafe_allow_html=True)
    if st.button("➡️ Next Mission", use_container_width=True):
        st.session_state.current_index += 1
        st.session_state.attempt_count = 1
        st.session_state.magic_hint_count = 0
        st.session_state.feedback = ""
        if st.session_state.current_index < len(st.session_state.exercises): st.session_state.start_time = time.time(); st.session_state.step = 'exercise'
        else: st.session_state.step = 'finished'
        st.rerun()

# --- ÉCRAN 4 : FIN ---
elif st.session_state.step == 'finished':
    st.balloons()
    st.markdown(f"""
    <div style='text-align:center; padding:50px; border:4px solid #f39c12; border-radius:20px; background:linear-gradient(to bottom, #fffde7, #ffffff); box-shadow: 0 15px 30px rgba(243, 156, 18, 0.2);'>
        <h1 style='font-size:80px; margin:0; animation: float3d 3s infinite;'>👑</h1>
        <h1 style='color:#2c3e50; font-weight:900;'>QUEST COMPLETE!</h1>
        <h3 style='color:#7f8c8d;'>Legendary effort, <b>{st.session_state.user_name}</b>!</h3>
        <div style='margin-top: 20px; background:#2ecc71; color:white; display:inline-block; padding: 15px 40px; border-radius: 40px; font-size: 30px; font-weight:900; box-shadow: 0 10px 20px rgba(46, 204, 113, 0.3);'>
            {st.session_state.score} Total XP
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    if st.button("🔄 Back to Mission Control", use_container_width=True, type="primary"):
        # Au lieu de tout effacer, on garde la session utilisateur active et on retourne à l'écran setup
        user_backup = st.session_state.user
        name_backup = st.session_state.user_name
        st.session_state.clear()
        st.session_state.update({
            'step': 'setup', 'show_form': True, 'user': user_backup, 'user_name': name_backup,
            'subject': "", 'exercises': [], 'current_index': 0, 'score': 0, 'streak': 0,
            'past_attempts': 0, 'past_successes': 0, 'attempt_count': 1, 'magic_hint_count': 0, 
            'start_time': 0.0, 'feedback': "", 'tutor_mode': 'tutor', 'response_type': 'all', 'item_history': {}
        })
        st.rerun()