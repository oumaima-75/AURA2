import streamlit as st
import time
from datetime import datetime
from supabase import create_client, Client
import hashlib
import random
import streamlit.components.v1 as components

# --- IMPORTS IA ET DATA ---
from inference import get_xlstm_prediction
from missions import exercises_pool, skill_mapping, subject_meta
from river import drift

# ==========================================
# 0. STREAMLIT PAGE CONFIGURATION
# ==========================================
st.set_page_config(page_title="Aura Tutor", page_icon="🎓", layout="wide", initial_sidebar_state="collapsed")

# ==========================================
# ÉCRAN DE CHARGEMENT & CSS
# ==========================================
st.markdown("""
    <style>
    /* Preloader */
    #custom-loader {
        position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
        background: linear-gradient(135deg, #141E30, #243B55);
        z-index: 99999; display: flex; flex-direction: column;
        justify-content: center; align-items: center;
        animation: fadeOut 0.8s ease-in-out 1.5s forwards; 
    }
    .loader-text {
        color: white; font-family: 'Segoe UI', sans-serif;
        font-size: 24px; font-weight: bold; margin-top: 20px;
        letter-spacing: 2px; animation: pulse 1.5s infinite;
    }
    @keyframes pulse { 0% { opacity: 0.6; } 50% { opacity: 1; } 100% { opacity: 0.6; } }
    @keyframes fadeOut { to { opacity: 0; visibility: hidden; z-index: -1; } }
    
    /* UI Générale */
    body { font-family: 'Nunito', 'Segoe UI', sans-serif; }
    .stApp > header { background-color: transparent; }
    
    /* Login Container */
    .login-container {
        background: white; padding: 40px; border-radius: 20px;
        box-shadow: 0 15px 35px rgba(0,0,0,0.1); border: 3px solid #f1f2f6;
        text-align: center; max-width: 400px; margin: 50px auto;
    }
    
    /* Mission Cards */
    .mission-card {
        border: 3px solid #2c3e50; border-radius: 12px; overflow: hidden;
        margin-bottom: 15px; box-shadow: 4px 6px 0px rgba(44,62,80,0.15);
        background-color: white; position: relative; transition: transform 0.2s ease;
    }
    .mission-card:hover { transform: translateY(-5px); box-shadow: 4px 12px 0px rgba(44,62,80,0.2); }
    .mission-top { height: 65px; border-bottom: 3px solid #2c3e50; width: 100%; }
    .mission-icon { position: absolute; right: 20px; top: 40px; font-size: 40px; z-index: 5; filter: drop-shadow(2px 4px 0px rgba(0,0,0,0.1)); }
    .mission-content { padding: 20px; }
    .mission-header { display: flex; align-items: center; gap: 12px; margin-bottom: 10px; }
    .mission-count { font-size: 24px; font-weight: 900; background: white; padding: 5px 12px; border: 2px solid #2c3e50; border-radius: 8px; }
    .mission-title { font-size: 20px; font-weight: 800; color: #2c3e50; line-height: 1.1; }
    
    /* Score Card (Sidebar) */
    .score-card { background: linear-gradient(135deg, #141E30, #243B55); color: white; padding: 20px; border-radius: 20px; text-align: center; border: 4px solid #34495e;}
    .streak-badge { background: #ff9f43; color: white; padding: 5px 12px; border-radius: 20px; font-weight: 900; font-size: 14px; display: inline-block; margin-top: 10px; animation: pulse-glow 2s infinite; }
    @keyframes pulse-glow { 0% { box-shadow: 0 0 0 0 rgba(255, 159, 67, 0.7); } 70% { box-shadow: 0 0 0 10px rgba(255, 159, 67, 0); } 100% { box-shadow: 0 0 0 0 rgba(255, 159, 67, 0); } }
    .level-bar-bg { background: rgba(255,255,255,0.2); height: 10px; border-radius: 10px; margin-top: 15px; overflow: hidden; position: relative;}
    .level-bar-fill { background: #2ecc71; height: 100%; border-radius: 10px; transition: width 0.5s ease; }
    </style>
    <div id="custom-loader">
        <img src="https://raw.githubusercontent.com/Tarikul-Islam-Anik/Animated-Fluent-Emojis/master/Emojis/Travel%20and%20places/Rocket.png" width="150">
        <div class="loader-text">AURA TUTOR</div>
    </div>
""", unsafe_allow_html=True)

# ==========================================
# 1. CONFIGURATION SUPABASE
# ==========================================
SUPABASE_URL = "https://pakatfbkofdrmhkoarpe.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBha2F0ZmJrb2Zkcm1oa29hcnBlIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzU5ODc3MTcsImV4cCI6MjA5MTU2MzcxN30.RpB6Mua6lnhwec9qGo0pPdxoi4zb3KwkAV3B9h1Ifxw"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ==========================================
# 2. GESTION DE L'ÉTAT (SESSION STATE) & SIAD
# ==========================================
if 'current_view' not in st.session_state:
    st.session_state.update({
        'current_view': 'auth', 
        'user': None, 'user_name': "", 'student_id': None, 
        'subject': "", 'exercises': [], 'current_index': 0, 
        'score': 0, 'streak': 0, 'past_attempts': 0, 'past_successes': 0,
        'attempt_count': 1, 'magic_hint_count': 0, 'start_time': 0.0, 'feedback': "",
        'tutor_mode': 'tutor', 'response_type': 'all', 'item_history': {},
        
        # --- MÉMOIRE SIAD (Méta-Détecteur) ---
        'adwin_detector': drift.ADWIN(),
        'kswin_detector': drift.KSWIN(alpha=0.005, window_size=1000, stat_size=300, seed=42),
        'major_drift_detected': False,
        'total_interactions_session': 0,
        'adwin_alarms': [],
        'kswin_alarms': [],
        'xgates_alarms': []
    })

if st.session_state.user is None and st.session_state.current_view != 'auth':
    st.session_state.current_view = 'auth'

# ==========================================
# 3. SIDEBAR (Affichée uniquement si connecté)
# ==========================================
if st.session_state.user is not None:
    st.markdown("""<script>window.parent.document.querySelector('section[data-testid="stSidebar"]').style.display = "block";</script>""", unsafe_allow_html=True)
    
    with st.sidebar:
        level = (st.session_state.score // 50) + 1
        xp_in_current_level = st.session_state.score % 50
        progress_pct = min(100, max(0, (xp_in_current_level / 50) * 100))
        streak_display = f"<div class='streak-badge'>🔥 {st.session_state.streak} Streak!</div>" if st.session_state.streak >= 2 else ""

        st.markdown(f"""
            <div class="score-card">
                <img src="https://api.dicebear.com/8.x/bottts/svg?seed={st.session_state.user_name}&baseColor=f39c12" width="70" style="filter: drop-shadow(0 5px 5px rgba(0,0,0,0.3));">
                <h3 style="margin: 10px 0 0 0;">{st.session_state.user_name}</h3>
                <span style="font-size:12px; color:#f1c40f; font-weight:bold;">LVL {level} Scholar</span><br>
                {streak_display}
                <div class="level-bar-bg"><div class="level-bar-fill" style="width: {progress_pct}%;"></div></div>
                <div class="level-text" style="margin-top:10px;">
                    <span>{st.session_state.score} XP</span> 
                    <span>{50 - xp_in_current_level} to next</span>
                </div>
            </div>
            <br>
        """, unsafe_allow_html=True)
        
        if st.button("🗺️ Mission Control", use_container_width=True):
            st.session_state.current_view = 'missions'
            st.rerun()
            
        st.divider()
        
        # --- BOUTON SECRET MLOPS ---
        if st.button("📊 MLOps Analytics (Prof)", use_container_width=True):
            st.session_state.current_view = 'analytics'
            st.rerun()
            
        if st.button("🚪 Logout", use_container_width=True):
            try: supabase.auth.sign_out()
            except: pass
            st.session_state.clear()
            st.rerun()

# ==========================================
# VUE 1 : AUTHENTIFICATION
# ==========================================
if st.session_state.current_view == 'auth':
    st.markdown("""<style>[data-testid="collapsedControl"] {display: none;}</style>""", unsafe_allow_html=True)
    
    st.markdown("<h1 style='text-align:center; color:#2c3e50; font-weight:900;'>Aura Tutor <span style='color:#f39c12'>xGATES</span></h1>", unsafe_allow_html=True)
    
    _, col_login, _ = st.columns([1, 1.5, 1])
    with col_login:
        st.markdown("<div class='login-container'>", unsafe_allow_html=True)
        st.markdown("<img src='https://api.dicebear.com/8.x/bottts/svg?seed=Login&baseColor=f39c12' width='80'>", unsafe_allow_html=True)
        st.markdown("<h3 style='color:#2c3e50; font-weight:900;'>Enter the Arena</h3>", unsafe_allow_html=True)
        
        auth_mode = st.radio("Choose Action", ["Sign In", "Sign Up"], horizontal=True, label_visibility="collapsed")
        email = st.text_input("Email", placeholder="player@school.edu").strip()
        password = st.text_input("Password", type="password", placeholder="••••••••")
        
        gamer_tag = ""
        if auth_mode == "Sign Up":
            gamer_tag = st.text_input("Gamer Tag (Public Name)", placeholder="E.g.: WissalPro")
        
        st.write("")
        if st.button(f"{auth_mode} 🚀", use_container_width=True, type="primary"):
            if not email or not password:
                st.error("⚠️ Email and password are required.")
            else:
                with st.spinner("Connecting..."):
                    try:
                        if auth_mode == "Sign Up":
                            if not gamer_tag:
                                st.error("⚠️ Gamer Tag required.")
                                st.stop()
                            generated_student_id = random.randint(100000, 999999)
                            res = supabase.auth.sign_up({
                                "email": email, "password": password,
                                "options": {"data": {"gamer_tag": gamer_tag, "student_id": generated_student_id}} 
                            })
                            if res.user:
                                st.session_state.user = res.user
                                st.session_state.user_name = res.user.user_metadata.get("gamer_tag", email.split("@")[0])
                                st.session_state.student_id = res.user.user_metadata.get("student_id")
                                st.session_state.current_view = 'missions'
                                st.rerun()
                        else: # Sign In
                            res = supabase.auth.sign_in_with_password({"email": email, "password": password})
                            if res.user:
                                st.session_state.user = res.user
                                st.session_state.user_name = res.user.user_metadata.get("gamer_tag", email.split("@")[0])
                                st.session_state.student_id = res.user.user_metadata.get("student_id")
                                st.session_state.current_view = 'missions'
                                st.rerun()
                            else:
                                st.error("❌ Invalid credentials.")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
        st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# VUE 2 : SÉLECTION DES MISSIONS (DASHBOARD)
# ==========================================
elif st.session_state.current_view == 'missions':
    st.markdown("<h2 style='color: #2c3e50; font-weight: 900; margin-bottom:0;'>Mission Control Center 🗺️</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #7f8c8d; margin-bottom:30px;'>Select a subject to begin your training sequence.</p>", unsafe_allow_html=True)
    
    with st.expander("⚙️ Mission Settings", expanded=False):
        c_diff, c_type = st.columns(2)
        with c_diff:
            mode_input = st.radio("Difficulty:", ["tutor", "test"], format_func=lambda x: "🟢 Practice (Hints)" if x == "tutor" else "🔴 Hardcore (No Hints)")
        with c_type:
            type_input = st.selectbox("Quest Type:", ["all", "choose_1", "fill_in_1"], format_func=lambda x: "🔀 All" if x == "all" else ("🔘 Multiple Choice" if x == "choose_1" else "⌨️ Boss Fights (Input)"))

    st.write("")
    cols = st.columns(3)
    for i, (subj, exercises) in enumerate(exercises_pool.items()):
        meta = subject_meta.get(subj, {"color": "#eee", "icon": "📝", "desc": ""})
        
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
            
            if st.button(f"Launch Sequence", key=f"btn_{subj}", use_container_width=True):
                raw_exercises = exercises_pool[subj]
                filtered_exercises = [exo for exo in raw_exercises if exo['type'] == type_input] if type_input != "all" else raw_exercises
                if not filtered_exercises: filtered_exercises = raw_exercises
           
                st.session_state.update({
                    'subject': subj, 'tutor_mode': mode_input, 'response_type': type_input,
                    'exercises': sorted(filtered_exercises, key=lambda x: x['item_difficulty']), 
                    'start_time': time.time(), 'current_index': 0, 'attempt_count': 1, 'magic_hint_count': 0, 'feedback': "",
                    'current_view': 'active_mission'
                })
                st.rerun()


# ==========================================
# VUE 3 : MISSION ACTIVE (RÉSOLUTION)
# ==========================================
elif st.session_state.current_view == 'active_mission':
    exo = st.session_state.exercises[st.session_state.current_index]
    meta = subject_meta.get(st.session_state.subject, {"color": "#eee", "icon": "📝", "desc": ""})
    
    c_head1, c_head2 = st.columns([3, 1])
    with c_head1:
        st.markdown(f"<h3 style='margin:0;'>{meta['icon']} {st.session_state.subject} - Phase {st.session_state.current_index + 1}/{len(st.session_state.exercises)}</h3>", unsafe_allow_html=True)
    with c_head2:
        if st.button("🛑 Abort Mission", use_container_width=True):
            st.session_state.current_view = 'missions'
            st.rerun()
    st.divider()
    
    col_main, col_timer = st.columns([3, 1])
   
    with col_timer:
        elapsed_so_far = time.time() - st.session_state.start_time
        components.html(f"""
            <!DOCTYPE html><html><head><style>
            body {{ margin: 0; padding: 0; display: flex; justify-content: center; align-items: center; font-family: 'Segoe UI', sans-serif; overflow: hidden; height: 150px; }}
            .chrono-container {{ display: flex; flex-direction: column; align-items: center; }}
            .chrono-body {{ position: relative; width: 60px; height: 60px; background: #f8fafc; border: 6px solid #f39c12; border-radius: 50%; box-shadow: 0 5px 15px rgba(243, 156, 18, 0.2); }}
            .chrono-dot {{ position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 8px; height: 8px; background: #d35400; border-radius: 50%; z-index: 10; }}
            .chrono-needle {{ position: absolute; bottom: 50%; left: calc(50% - 1.5px); width: 3px; height: 25px; background: #e67e22; border-radius: 3px; transform-origin: bottom center; z-index: 5; }}
            .chrono-time {{ margin-top: 10px; font-size: 16px; font-weight: 900; color: #d35400; background: white; padding: 2px 10px; border-radius: 15px; border: 2px solid #fdebd0; }}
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
        """, height=150)

    with col_main:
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
            else: st.markdown("<p style='color:#bdc3c7; text-align:center; font-weight:bold;'><i>Hints Locked</i></p>", unsafe_allow_html=True)
       
        with c2:
            if st.button("✅ Submit Action", use_container_width=True, type="primary"):
                if not reponse: 
                    st.warning("Answer required!")
                else:
                    # 1. Calculs préparatoires
                    prob_id = exo['problem_id']
                    ms_time = (time.time() - st.session_state.start_time) * 1000
                    is_correct = 1 if str(reponse).strip().lower() == str(exo['expected_answer']).strip().lower() else 0
                   
                    if prob_id not in st.session_state.item_history: dynamic_difficulty = exo['item_difficulty']
                    else: stats = st.session_state.item_history[prob_id]; dynamic_difficulty = 1.0 - (stats['successes'] / stats['attempts']) if stats['attempts'] > 0 else exo['item_difficulty']
                   
                    historical_acc = (st.session_state.past_successes / st.session_state.past_attempts) if st.session_state.past_attempts > 0 else 0.0
                    
                    # --- NOUVEAU : APPEL À L'IA xLSTM ---
                    try:
                        proba_prediction = get_xlstm_prediction(st.session_state.student_id)
                    except Exception as e:
                        proba_prediction = historical_acc if st.session_state.past_attempts > 0 else 0.50
                        print(f"Erreur IA, utilisation de la baseline : {e}")
                        
                    residu = abs(is_correct - proba_prediction)
                   
                    # Métadonnées
                    assistment_id = exo.get('assistment_id', 0)
                    original_flag = exo.get('original', 1)
                    seq_id = exo.get('sequence_id', 0)
                    base_seq_id = exo.get('base_sequence_id', 0)
                    assign_id = meta.get('assignment_id', 0)
                    pset_type = meta.get('problem_set_type', "Linear")

                   # 2. INSERTION SUPABASE
                    try:
                        real_user_id = st.session_state.student_id
                        
                        response = supabase.table("xGATES").insert({
                            "interaction_id": int(time.time()*1000), 
                            "user_id": real_user_id, 
                            "skill_id": skill_mapping.get(st.session_state.subject, 999),
                            "problem_id": prob_id, 
                            "assistment_id": assistment_id, 
                            "original": original_flag,               
                            "sequence_id": seq_id, 
                            "base_sequence_id": base_seq_id, 
                            "assignment_id": assign_id,              
                            "problem_set_type": pset_type, 
                            "correct": is_correct, 
                            "attempt_count": st.session_state.attempt_count, 
                            "ms_first_response_time": round(ms_time, 2), 
                            "magic_hint_count": st.session_state.magic_hint_count, 
                            "position": st.session_state.current_index + 1, 
                            "past_successes": st.session_state.past_successes, 
                            "past_attempts": st.session_state.past_attempts, 
                            "historical_accuracy": round(historical_acc, 2),
                            "gamification_score": st.session_state.score, 
                            "item_difficulty": round(dynamic_difficulty, 2),
                            "tutor_mode": st.session_state.tutor_mode, 
                            "answer_type": exo['type'], 
                            "xlstm_prediction": round(proba_prediction, 4), 
                            "residual_error": round(residu, 4), 
                            "created_at": datetime.now().isoformat()
                        }).execute()
                        
                        if hasattr(response, 'error') and response.error is not None:
                            st.error(f"❌ Database Refusal: {response.error}")
                            st.stop()
                        elif not response.data:
                             st.error("❌ Database Silent Failure. Check RLS policies.")
                             st.stop()
                        
                        # 3. MISE À JOUR POINTS & SIAD (MÉTA-DÉTECTEUR)
                        points = 10 if is_correct else -5
                        if is_correct and st.session_state.streak >= 2: points += 2
                        
                        st.session_state.total_interactions_session += 1
                        current_t = st.session_state.total_interactions_session

                        # Mise à jour des capteurs
                        st.session_state.adwin_detector.update(residu)
                        st.session_state.kswin_detector.update(points)

                        alerte_ia = st.session_state.adwin_detector.drift_detected
                        alerte_motivation = st.session_state.kswin_detector.drift_detected

                        # Enregistrement pour l'audit MLOps
                        if alerte_ia:
                            st.session_state.adwin_alarms.append(current_t)
                        if alerte_motivation:
                            st.session_state.kswin_alarms.append(current_t)

                        # Réinitialisation de l'état majeur
                        st.session_state.major_drift_detected = False 
                        if alerte_ia and alerte_motivation:
                            st.session_state.major_drift_detected = True
                            st.session_state.xgates_alarms.append(current_t)

                        # Mise à jour des stats globales
                        st.session_state.score = max(0, st.session_state.score + points)
                        if is_correct: st.session_state.streak += 1
                        else: st.session_state.streak = 0
                        
                        if prob_id not in st.session_state.item_history: st.session_state.item_history[prob_id] = {'attempts': 0, 'successes': 0}
                        st.session_state.item_history[prob_id]['attempts'] += 1
                        if is_correct: st.session_state.item_history[prob_id]['successes'] += 1

                        st.session_state.past_attempts += 1
                        
                        # 4. FEEDBACK ET NAVIGATION
                        if is_correct:
                            st.session_state.past_successes += 1
                            st.session_state.current_index += 1
                            st.session_state.attempt_count = 1
                            st.session_state.magic_hint_count = 0
                            st.session_state.feedback = ""
                            
                            if st.session_state.current_index >= len(st.session_state.exercises):
                                st.session_state.current_view = 'mission_complete'
                            else:
                                st.session_state.start_time = time.time()
                        else:
                            st.session_state.attempt_count += 1
                            
                            # FEEDBACK DYNAMIQUE SI DÉRIVE
                            if st.session_state.major_drift_detected:
                                st.session_state.feedback = f"""
                                <div style='background-color:#4a0e4e; color:#ff9f43; padding:15px; border-radius:10px; border:2px solid #ff9f43;'>
                                    <b>⚠️ AURA SYSTEM ALERT : CONCEPT SHIFT DETECTED !</b><br>
                                    Our AI noticed a sudden drop in your usual performance. Don't panic! 
                                    Let's take a Tactical Pause. The rules of the game might have changed.
                                </div>"""
                            else:
                                st.session_state.feedback = f"<div style='background-color:#f8d7da; color:#721c24; padding:10px; border-radius:10px;'><b>❌ Analysis Incorrect. (-5 XP)</b> Try again!</div>"
                        
                        st.rerun()

                    except Exception as e:
                        st.error(f"❌ Application Error: {str(e)}")

# ==========================================
# VUE 4 : MISSION TERMINÉE
# ==========================================
elif st.session_state.current_view == 'mission_complete':
    st.balloons()
    st.markdown(f"""
    <div style='text-align:center; padding:50px; border:4px solid #f39c12; border-radius:20px; background:linear-gradient(to bottom, #fffde7, #ffffff); box-shadow: 0 15px 30px rgba(243, 156, 18, 0.2);'>
        <h1 style='font-size:80px; margin:0; animation: float3d 3s infinite;'>👑</h1>
        <h1 style='color:#2c3e50; font-weight:900;'>SEQUENCE COMPLETED</h1>
        <h3 style='color:#7f8c8d;'>Excellent calculation execution, <b>{st.session_state.user_name}</b>!</h3>
        <div style='margin-top: 20px; background:#2ecc71; color:white; display:inline-block; padding: 15px 40px; border-radius: 40px; font-size: 30px; font-weight:900; box-shadow: 0 10px 20px rgba(46, 204, 113, 0.3);'>
            Total Score: {st.session_state.score} XP
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    _, c_back, _ = st.columns([1, 2, 1])
    with c_back:
        if st.button("🔄 Return to Mission Control", use_container_width=True, type="primary"):
            st.session_state.current_view = 'missions'
            st.rerun()

# ==========================================
# VUE 5 : TABLEAU DE BORD MLOps (Pour les Professeurs/Jury)
# ==========================================
elif st.session_state.current_view == 'analytics':
    st.markdown("<h2 style='color:#2c3e50; font-weight:900;'>📊 MLOps System Audit</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color:#7f8c8d;'>Évaluation en temps réel des performances du Méta-Détecteur xGATES.</p>", unsafe_allow_html=True)
    
    # Fonction copiée de votre Colab
    def calculate_ablation_metrics(alarm_indices, drift_start_index):
        false_alarms = [t for t in alarm_indices if t < drift_start_index]
        true_alarms = [t for t in alarm_indices if t >= drift_start_index]

        far_percentage = (len(false_alarms) / drift_start_index) * 100 if drift_start_index > 0 else 0

        if len(true_alarms) > 0:
            detection_delay = true_alarms[0] - drift_start_index
        else:
            detection_delay = "N/A"

        return detection_delay, far_percentage

    st.info(f"**Interactions totales dans cette session de jeu : {st.session_state.total_interactions_session}**")
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown("### 🎯 Vérité Terrain")
        st.write("Pour calculer le délai, indiquez à quelle interaction la dérive a commencé (ex: quand avez-vous commencé à faire exprès de rater ?).")
        injection_point = st.number_input("Index d'injection :", min_value=1, max_value=max(2, st.session_state.total_interactions_session), value=max(1, st.session_state.total_interactions_session // 2))

    with col2:
        st.markdown("### 📈 Résultats de l'Ablation")
        
        delay_adwin, far_adwin = calculate_ablation_metrics(st.session_state.adwin_alarms, injection_point)
        delay_kswin, far_kswin = calculate_ablation_metrics(st.session_state.kswin_alarms, injection_point)
        delay_xgates, far_xgates = calculate_ablation_metrics(st.session_state.xgates_alarms, injection_point)

        metrics_cols = st.columns(3)
        with metrics_cols[0]:
            st.markdown("#### ADWIN (IA)")
            st.metric("Detection Delay", delay_adwin)
            st.metric("False Alert Rate", f"{far_adwin:.2f} %")
            with st.expander("Voir Logs"): st.write(st.session_state.adwin_alarms)

        with metrics_cols[1]:
            st.markdown("#### KSWIN (Élève)")
            st.metric("Detection Delay", delay_kswin)
            st.metric("False Alert Rate", f"{far_kswin:.2f} %")
            with st.expander("Voir Logs"): st.write(st.session_state.kswin_alarms)

        with metrics_cols[2]:
            st.markdown("#### xGATES (AND)")
            st.metric("Detection Delay", delay_xgates)
            st.metric("False Alert Rate", f"{far_xgates:.2f} %")
            with st.expander("Voir Logs"): st.write(st.session_state.xgates_alarms)

    st.divider()
    _, c_back, _ = st.columns([1, 2, 1])
    with c_back:
        if st.button("⬅️ Retourner à la Mission", use_container_width=True, type="primary"):
            st.session_state.current_view = 'active_mission' if st.session_state.exercises else 'missions'
            st.rerun()