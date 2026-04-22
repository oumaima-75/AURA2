import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import joblib
import json
from supabase import create_client

# ==========================================
# 1. CONFIGURATION ET CHARGEMENT DES ARTEFACTS
# ==========================================
SUPABASE_URL = "https://pakatfbkofdrmhkoarpe.supabase.co"
SUPABASE_KEY = "VOTRE_CLE_SUPABASE" # N'oubliez pas de remettre votre clé ici !
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Chargement du Scaler et des Features
try:
    SCALER = joblib.load('scaler.pkl')
    with open('model_features.json', 'r') as f:
        MODEL_FEATURES = json.load(f)
except FileNotFoundError:
    print("ERREUR : Les fichiers scaler.pkl ou model_features.json sont introuvables.")
    MODEL_FEATURES = []

INPUT_DIM = len(MODEL_FEATURES) if MODEL_FEATURES else 10 

# ==========================================
# 2. ARCHITECTURE DU MODÈLE
# ==========================================
class xLSTMLayer(nn.Module):
    def __init__(self, input_size, hidden_size):
        super(xLSTMLayer, self).__init__()
        self.hidden_size = hidden_size
        self.W = nn.Linear(input_size, 4 * hidden_size)
        self.U = nn.Linear(hidden_size, 4 * hidden_size)

    def forward(self, x):
        batch_size, seq_len, _ = x.size()
        h = torch.zeros(batch_size, self.hidden_size).to(x.device)
        c = torch.zeros(batch_size, self.hidden_size).to(x.device)
        outputs = []
        for t in range(seq_len):
            xt = x[:, t, :]
            gates = self.W(xt) + self.U(h)
            i, f, o, g = gates.chunk(4, 1)
            i = torch.exp(torch.clamp(i, max=20))
            f, o, g = torch.sigmoid(f), torch.sigmoid(o), torch.tanh(g)
            c = f * c + i * g
            c = torch.clamp(c, min=-1e5, max=1e5)
            h = o * torch.tanh(c)
            outputs.append(h.unsqueeze(1))
        return torch.cat(outputs, dim=1)

class KnowledgeTracingxLSTM(nn.Module):
    def __init__(self, input_size, hidden_size):
        super(KnowledgeTracingxLSTM, self).__init__()
        self.xlstm = xLSTMLayer(input_size, hidden_size)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        out = self.xlstm(x)
        return self.fc(out).squeeze(-1)

# Chargement des poids
try:
    model = KnowledgeTracingxLSTM(input_size=INPUT_DIM, hidden_size=64)
    model.load_state_dict(torch.load('reliable_xlstm_model.pth', map_location=torch.device('cpu')))
    model.eval()
except Exception as e:
    print(f"Erreur de chargement du modèle : {e}")

# ==========================================
# 3. FONCTION DE PRÉDICTION
# ==========================================
def get_xlstm_prediction(student_id):
    """
    Récupère l'historique de l'étudiant, formate les données (Sequence=50),
    et retourne la probabilité de succès (0.0 à 1.0).
    """
    MAX_SEQ_LEN = 50
    
    # 1. Extraction Supabase
    response = supabase.table("xGATES")\
        .select("*")\
        .eq("user_id", student_id)\
        .order("interaction_id", desc=False)\
        .limit(MAX_SEQ_LEN)\
        .execute()
        
    df = pd.DataFrame(response.data)
    
    if df.empty:
        return 0.50 

    # 2. Prétraitement
    categorical_cols = ['tutor_mode', 'answer_type', 'problem_set_type', 'original']
    cat_cols_present = [col for col in categorical_cols if col in df.columns]
    
    if cat_cols_present:
        df = pd.get_dummies(df, columns=cat_cols_present, drop_first=True) 

    df_aligned = df.reindex(columns=MODEL_FEATURES, fill_value=0)

    continuous_features = [
        'ms_first_response_time', 'past_attempts', 'past_successes',
        'historical_accuracy', 'item_difficulty', 'gamification_score', 'magic_hint_count'
    ]
    cols_to_scale = [c for c in continuous_features if c in df_aligned.columns]
    if cols_to_scale:
        df_aligned[cols_to_scale] = SCALER.transform(df_aligned[cols_to_scale])

    # 3. Séquençage
    x_user = df_aligned.values
    if len(x_user) < MAX_SEQ_LEN:
        pad_length = MAX_SEQ_LEN - len(x_user)
        pad_x = np.zeros((pad_length, INPUT_DIM))
        x_user = np.vstack((pad_x, x_user))
        
    # 4. Inférence
    X_tensor = torch.tensor(x_user, dtype=torch.float32).unsqueeze(0) 
    
    with torch.no_grad():
        output = model(X_tensor)
        last_step_output = output[0, -1] 
        probability = torch.sigmoid(last_step_output).item()
        
    return probability