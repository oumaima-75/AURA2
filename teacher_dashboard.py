import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client, Client

# --- 1. Page Configuration (MUST BE FIRST) ---
st.set_page_config(page_title="xCARE Teacher Dashboard", page_icon="👨‍🏫", layout="wide", initial_sidebar_state="collapsed")

# --- 2. Supabase Configuration ---
SUPABASE_URL = "https://pakatfbkofdrmhkoarpe.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBha2F0ZmJrb2Zkcm1oa29hcnBlIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzU5ODc3MTcsImV4cCI6MjA5MTU2MzcxN30.RpB6Mua6lnhwec9qGo0pPdxoi4zb3KwkAV3B9h1Ifxw"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- 3. Database Manager Import ---
try:
    from db_manager import get_latest_drift_alert
except ImportError:
    st.error("⚠️ The 'db_manager.py' file is missing. Please ensure it is in the same folder.")
    st.stop()

# --- 4. Session State pour l'Enseignant ---
if 'teacher_user' not in st.session_state:
    st.session_state.teacher_user = None

# --- 5. Premium CSS Injection ---
st.markdown("""
    <style>
    /* Changer la couleur de fond de toute l'application pour un gris très clair */
    .stApp {
        background-color: #f4f7f6;
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }
    
    /* --- LOGIN FORM STYLES --- */
    .teacher-login-box {
        background: white;
        padding: 40px;
        border-radius: 15px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.05);
        border-top: 5px solid #8e44ad;
        max-width: 450px;
        margin: 50px auto;
        text-align: center;
    }
    
    /* Style pour les cartes de statistiques (Top Cards) */
    .dash-card {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.04);
        border: 1px solid #f0f0f0;
        display: flex;
        align-items: center;
        gap: 15px;
        margin-bottom: 20px;
        transition: transform 0.2s ease;
    }
    .dash-card:hover { transform: translateY(-3px); box-shadow: 0 8px 25px rgba(0,0,0,0.08); }
    .dash-icon {
        width: 50px;
        height: 50px;
        border-radius: 10px;
        display: flex;
        justify-content: center;
        align-items: center;
        font-size: 24px;
    }
    .icon-purple { background-color: #f3e8ff; color: #8e44ad; }
    .icon-blue { background-color: #e0f2fe; color: #3498db; }
    .icon-yellow { background-color: #fef9c3; color: #f39c12; }
    .icon-green { background-color: #dcfce7; color: #2ecc71; }
    .icon-red { background-color: #fee2e2; color: #e74c3c; }
    
    .dash-data h4 { margin: 0; color: #7f8c8d; font-size: 13px; text-transform: uppercase; font-weight: 600; letter-spacing: 0.5px;}
    .dash-data h2 { margin: 0; color: #2c3e50; font-size: 28px; font-weight: 800; line-height: 1.2;}
    .dash-data span { font-size: 12px; font-weight: 600; }
    .trend-up { color: #2ecc71; }
    .trend-down { color: #e74c3c; }

    /* RAG Agent Box Style */
    .rag-box {
        background-color: white;
        padding: 25px;
        border-radius: 12px;
        border-left: 6px solid #8e44ad; /* Thème violet */
        box-shadow: 0 4px 15px rgba(0,0,0,0.04);
        margin-bottom: 20px;
    }
    .rag-box h4 { color: #2c3e50; font-weight: 800; margin-top: 0; font-size: 18px; }
    .rag-box p { color: #555; font-style: italic; line-height: 1.5; font-size: 14px;}
    .rag-box ul { color: #555; font-size: 14px; }
    
    /* Panel d'Annonces / Alertes à droite */
    .side-panel {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.04);
        height: 100%;
    }
    .panel-title { font-size: 18px; font-weight: 800; color: #2c3e50; border-bottom: 2px solid #f0f0f0; padding-bottom: 10px; margin-bottom: 15px; }
    
    .alert-item {
        padding: 15px;
        border-radius: 8px;
        background-color: #fff5f5;
        border-left: 4px solid #e74c3c;
        margin-bottom: 15px;
    }
    .alert-item h5 { margin: 0 0 5px 0; color: #c0392b; font-size: 14px; font-weight: 800;}
    .alert-item p { margin: 0; color: #7f8c8d; font-size: 12px; }
    
    .normal-item {
        padding: 15px;
        border-radius: 8px;
        background-color: #f8f9fa;
        border-left: 4px solid #bdc3c7;
        margin-bottom: 15px;
    }
    
    /* Header Navbar */
    .top-navbar {
        background: linear-gradient(90deg, #8e44ad, #6c5ce7); /* Thème violet SkillPath */
        padding: 15px 30px;
        border-radius: 12px;
        color: white;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 30px;
        box-shadow: 0 10px 20px rgba(108, 92, 231, 0.2);
    }
    .top-navbar h2 { margin: 0; font-weight: 900; color: white; font-size: 24px; letter-spacing: -0.5px;}
    </style>
""", unsafe_allow_html=True)


# ==========================================
# ROUTAGE : LOGIN OU DASHBOARD
# ==========================================

if st.session_state.teacher_user is None:
    # ---------------------------------------------------------
    # ÉCRAN DE CONNEXION / INSCRIPTION ENSEIGNANT
    # ---------------------------------------------------------
    _, col_login, _ = st.columns([1, 1.5, 1])
    with col_login:
        st.markdown("<div class='teacher-login-box'>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align: center; color: #2c3e50;'>Secure Access</h3>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #7f8c8d; font-size: 14px;'>Educator & Admin Portal</p>", unsafe_allow_html=True)
        
        auth_mode = st.radio("Action", ["Sign In", "Create Account"], horizontal=True, label_visibility="collapsed")
        
        email = st.text_input("Institutional Email", placeholder="teacher@university.edu")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        
        st.write("")
        if st.button(f"{auth_mode} 🔐", use_container_width=True, type="primary"):
            if not email or not password:
                st.error("⚠️ Email and password required.")
            else:
                with st.spinner("Authenticating..."):
                    try:
                        if auth_mode == "Create Account":
                            res = supabase.auth.sign_up({"email": email, "password": password})
                            if res.user:
                                st.success("Account created successfully!")
                                st.session_state.teacher_user = res.user
                                st.rerun()
                            else:
                                st.error("Failed to create account.")
                        else: # Sign In
                            res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                            if res.user:
                                st.session_state.teacher_user = res.user
                                st.rerun()
                            else:
                                st.error("Invalid credentials.")
                    except Exception as e:
                        st.error(f"Authentication error: {str(e)}")
        
        st.markdown("</div>", unsafe_allow_html=True)

else:
    # ---------------------------------------------------------
    # ÉCRAN DU TABLEAU DE BORD (L'UTILISATEUR EST CONNECTÉ)
    # ---------------------------------------------------------
    
    # --- HEADER NAVBAR ---
    st.markdown(f"""
        <div class="top-navbar">
            <h2>⚡ Aura Tutor | xCARE Educator Dashboard</h2>
            <div style="font-size: 14px; font-weight: 600;">Logged in as: {st.session_state.teacher_user.email}</div>
        </div>
    """, unsafe_allow_html=True)

    # Boutons de contrôle (Refresh / Logout) en haut à droite
    c_space, c_ref, c_out = st.columns([7, 1.5, 1.5])
    with c_ref:
        if st.button("🔄 Refresh Data", use_container_width=True): st.rerun()
    with c_out:
        if st.button("🚪 Logout", type="primary", use_container_width=True):
            try: supabase.auth.sign_out()
            except: pass
            st.session_state.teacher_user = None
            st.rerun()

    # --- TOP METRIC CARDS ---
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
            <div class="dash-card">
                <div class="dash-icon icon-purple">👥</div>
                <div class="dash-data">
                    <h4>Total Students</h4>
                    <h2>120</h2>
                    <span class="trend-up">▲ 8% vs last term</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
            <div class="dash-card">
                <div class="dash-icon icon-blue">📅</div>
                <div class="dash-data">
                    <h4>Active Sessions</h4>
                    <h2>14</h2>
                    <span style="color:#7f8c8d;">Currently learning</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
            <div class="dash-card">
                <div class="dash-icon icon-yellow">🎯</div>
                <div class="dash-data">
                    <h4>Avg. Flow State</h4>
                    <h2>85%</h2>
                    <span class="trend-down">▼ 2% this week</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
    with col4:
        # Vérification des alertes
        alert_data = get_latest_drift_alert()
        if alert_data:
            alert_style = "icon-red"
            alert_icon = "🚨"
            alert_val = "1 Active"
            alert_sub = "<span class='trend-down'>Immediate attention req.</span>"
        else:
            alert_style = "icon-green"
            alert_icon = "✅"
            alert_val = "Nominal"
            alert_sub = "<span class='trend-up'>No concept drift detected</span>"

        st.markdown(f"""
            <div class="dash-card">
                <div class="dash-icon {alert_style}">{alert_icon}</div>
                <div class="dash-data">
                    <h4>System Status</h4>
                    <h2>{alert_val}</h2>
                    {alert_sub}
                </div>
            </div>
        """, unsafe_allow_html=True)

    # --- MAIN LAYOUT (Chart on Left, Alerts on Right) ---
    left_col, right_col = st.columns([7, 3])

    with left_col:
        st.markdown("<h3 style='color: #2c3e50; font-weight:800; font-size:20px;'>📊 Subject Performance (xGATES Engine)</h3>", unsafe_allow_html=True)
        
        # Graphique Plotly (Style SkillPath)
        df_perf = pd.DataFrame({
            "Subject": ["Linear Eq", "Algebra", "Mean/Table", "Probability", "Scatter Plot"],
            "Performance": [85, 78, 92, 66, 74]
        })
        
        colors = ['#8e44ad', '#8e44ad', '#2ecc71', '#e74c3c', '#8e44ad']
        
        fig = px.bar(df_perf, x="Subject", y="Performance", 
                     text="Performance", 
                     color="Subject", color_discrete_sequence=colors)
        
        fig.update_traces(textposition='inside', textfont=dict(color='white', size=14, family='Arial Black'), showlegend=False)
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis=dict(title="", showgrid=False, linecolor='#e2e8f0'),
            yaxis=dict(title="", showgrid=True, gridcolor='#e2e8f0', range=[0, 100]),
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # --- RAG AGENT / INTERVENTION AREA ---
        if alert_data:
            student_id, timestamp, current_xp, avatar_health, hints_used = alert_data
            drop_percentage = 100 - avatar_health
            
            st.markdown(f"""
            <div class="rag-box">
                <h4>🤖 xCARE Explainable AI (XAI) Rationale:</h4>
                <p>"The student (ID: {student_id}) has used <b>{hints_used} Magic Hints</b> and lost significant cognitive energy rapidly. 
                The retrieved exercises, including a diagnostic quiz on chapter prerequisites and a consolidation exercise 
                with maximum Magic Hints unlocked, are the perfect pedagogical response to this specific drift. This will 
                help them regain their Flow state and overcome the current learning block."</p>
                <hr style="border-top: 1px solid #f0f0f0;">
                <h4 style="font-size: 15px; margin-bottom:10px;">🎯 Targeted Remediation Set Ready for Deployment:</h4>
                <ul style="margin:0;">
                    <li><b>Ref: GEN1</b> - Diagnostic quiz on chapter prerequisites.</li>
                    <li><b>Ref: GEN2</b> - Consolidation exercise with maximum scaffolding.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("**Human-in-the-Loop (HITL) Actions:**")
            c_a1, c_a2, c_a3 = st.columns(3)
            with c_a1:
                if st.button("✅ Deploy Remediation", type="primary", use_container_width=True):
                    st.success("Deployed! Updating learner's path.")
            with c_a2:
                st.button("⚙️ Manual Adjustment", use_container_width=True)
            with c_a3:
                st.button("❌ Reject AI Strategy", use_container_width=True)

    with right_col:
        st.markdown("""
            <div class="side-panel">
                <div class="panel-title">Live Telemetry Feed 📡</div>
        """, unsafe_allow_html=True)
        
        if alert_data:
            student_id, timestamp, current_xp, avatar_health, hints_used = alert_data
            drop_percentage = 100 - avatar_health
            
            st.markdown(f"""
                <div class="alert-item">
                    <h5>⚠️ Concept Drift Detected!</h5>
                    <p><b>Learner ID:</b> {student_id}</p>
                    <p><b>Energy Drop:</b> -{drop_percentage}%</p>
                    <p><b>Hints Used:</b> {hints_used}</p>
                    <p style="font-size: 10px; margin-top:5px; color:#c0392b;">{timestamp}</p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("""
                <div class="normal-item">
                    <h5 style="margin: 0 0 5px 0; color: #2980b9; font-size: 14px;">✅ Path Completed</h5>
                    <p style="margin: 0; color: #7f8c8d; font-size: 12px;">Learner #9482 mastered 'Linear Equations' without scaffolding.</p>
                </div>
                
                <div class="normal-item">
                    <h5 style="margin: 0 0 5px 0; color: #f39c12; font-size: 14px;">⏳ Session Paused</h5>
                    <p style="margin: 0; color: #7f8c8d; font-size: 12px;">Learner #1102 has been idle for 15 minutes.</p>
                </div>
                
                <div class="normal-item" style="border-left-color: #8e44ad;">
                    <h5 style="margin: 0 0 5px 0; color: #8e44ad; font-size: 14px;">🧠 Model Update</h5>
                    <p style="margin: 0; color: #7f8c8d; font-size: 12px;">xLSTM weights updated successfully based on yesterday's cohort data.</p>
                </div>
            </div>
        """, unsafe_allow_html=True)