import streamlit as st

# 1. Configuration de la page (Doit être la première commande)
st.set_page_config(page_title="xCARE Supervision Console", layout="wide")

# --- CSS Personnalisé pour se rapprocher de votre design ---
st.markdown("""
    <style>
    .agent-box {
        background-color: #E0F7FA;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #00BCD4;
        margin-bottom: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# 2. En-tête (Header)
col1, col2, col3 = st.columns([6, 2, 2])
with col1:
    st.title("📋 DSS - Gamified ITS Supervision Console")
with col2:
    st.button("🧑‍🎓 Learner ID: #99999", disabled=True)
with col3:
    st.button("⭐ Score: 1450 XP", disabled=True)

st.markdown("---")

# 3. Barre d'énergie (Gamification)
st.subheader("❤️ Avatar Health / Cognitive Energy")
# Streamlit progress bar (valeur entre 0.0 et 1.0)
st.progress(0.25) # Représente l'énergie restante
st.caption("Estimated accuracy/energy drop on current skill: **-34.4%**")

st.markdown("---")

# 4. Contenu Principal (Divisé en 2 colonnes)
col_left, col_right = st.columns([2, 1])

with col_left:
    st.error("### Learner #99999: Unstable Progress Alert 🚨\n"
             "Learner #99999 is experiencing a significant drop in Avatar Energy and Accuracy, "
             "indicating a high cognitive load due to an Abrupt Concept Shift, which has resulted in a 34.4% "
             "decline in performance. This drift suggests that the learner is struggling to grasp the underlying concepts, "
             "leading to frustration and a potential loss of motivation.")
    
    # Boîte de l'Agent RAG (Utilisation du CSS personnalisé)
    st.markdown("""
    <div class="agent-box">
        <h4>🤖 Agent's Rationale (XAI):</h4>
        <p><i>"The retrieved exercises, including a diagnostic quiz on chapter prerequisites, a consolidation exercise 
        with maximum Magic Hints unlocked, and a conceptual knowledge checkpoint, are the perfect pedagogical response 
        to this specific drift because they provide a comprehensive review of foundational knowledge, targeted support, 
        and an assessment of the learner's understanding, which will help them regain their Flow state and overcome 
        the current learning block."</i></p>
        <hr>
        <h4>🎯 Targeted Remediation Set:</h4>
        <ul>
            <li>Ref: GEN1 - Diagnostic quiz on chapter prerequisites.</li>
            <li>Ref: GEN2 - Consolidation exercise with maximum Magic Hints unlocked.</li>
            <li>Ref: GEN3 - Conceptual knowledge checkpoint.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col_right:
    st.markdown("### 🎯 Target Telemetry")
    st.markdown("**Current Block State:**")
    st.markdown("⏱️ Avg Latency: 45s | 💡 Magic Hints Used: 0")
    st.divider()
    st.markdown("**Target Flow State:**")
    st.markdown("🎯 Target Flow: 21s | 💡 Recommended Scaffolding: 1 Magic Hint(s)")

st.markdown("---")

# 5. Les Boutons Human-in-the-Loop (HITL)
st.markdown("<h4 style='text-align: center;'>Human-in-the-Loop: Validate Intervention Strategy</h4>", unsafe_allow_html=True)

# Centrer les boutons avec des colonnes vides
_, btn_col1, btn_col2, btn_col3, _ = st.columns([1, 2, 2, 2, 1])

with btn_col1:
    if st.button("✅ DEPLOY REMEDIATION TO LEARNER", type="primary", use_container_width=True):
        st.success("Remediation deployed successfully! Updating learner path...")
with btn_col2:
    if st.button("⚙️ ADJUST PATH", use_container_width=True):
        st.info("Opening manual adjustment panel...")
with btn_col3:
    if st.button("❌ REJECT (Manual Intervention)", use_container_width=True):
        st.warning("AI recommendation rejected. Awaiting teacher instructions.")