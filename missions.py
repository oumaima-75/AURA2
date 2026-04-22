# missions_data.py

exercises_pool = {
    "Linear Equations": [
        {"problem_id": 3001, "assistment_id": 9001, "original": 1, "sequence_id": 501, "base_sequence_id": 500, "type": "choose_1", "question": "Find x in: x + 7 = 15", "choices": ["5", "8", "-8", "22"], "expected_answer": "8", "item_difficulty": 0.2, "hints": ["💡 Hint: Subtract 7 from both sides."]},
        {"problem_id": 3002, "assistment_id": 9002, "original": 1, "sequence_id": 501, "base_sequence_id": 500, "type": "fill_in_1", "question": "Solve: 3x - 4 = 11", "expected_answer": "5", "item_difficulty": 0.5, "hints": ["💡 Hint: Add 4 to both sides."]}
    ],
    "Algebra": [
        {"problem_id": 4001, "assistment_id": 9101, "original": 1, "sequence_id": 502, "base_sequence_id": 500, "type": "fill_in_1", "question": "Solve: 2(x + 3) = 5x - 9", "expected_answer": "5", "item_difficulty": 0.85, "hints": ["💡 Hint: Expand the left side first."]}
    ],
    "Mean;Table": [
        {"problem_id": 5001, "assistment_id": 9201, "original": 1, "sequence_id": 503, "base_sequence_id": 500, "type": "fill_in_1", "question": "Find the mean of the values in the table: 2, 4, 6, 8.", "expected_answer": "5", "item_difficulty": 0.3, "hints": ["💡 Hint: Sum / Count."]}
    ],
    "Probability Compound": [
         {"problem_id": 6001, "assistment_id": 9301, "original": 1, "sequence_id": 504, "base_sequence_id": 500, "type": "fill_in_1", "question": "P(Heads) and P(4) on a die? (Format: a/b)", "expected_answer": "1/12", "item_difficulty": 0.7, "hints": ["💡 Hint: Multiply 1/2 and 1/6."]}
    ],
    "Venn Diagram": [
        {"problem_id": 7001, "assistment_id": 9401, "original": 1, "sequence_id": 505, "base_sequence_id": 500, "type": "choose_1", "question": "What does the middle section represent?", "choices": ["Union", "Intersection", "Difference"], "expected_answer": "Intersection", "item_difficulty": 0.4, "hints": ["💡 Hint: Elements in BOTH."]}
    ],
    "Scatter Plot": [
        {"problem_id": 8001, "assistment_id": 9501, "original": 1, "sequence_id": 506, "base_sequence_id": 500, "type": "choose_1", "question": "Type of correlation for upward points?", "choices": ["Positive", "Negative", "None"], "expected_answer": "Positive", "item_difficulty": 0.3, "hints": ["💡 Hint: Points go up left to right."]}
    ]
}

skill_mapping = { 
    "Linear Equations": 101, 
    "Algebra": 102, 
    "Mean;Table": 103, 
    "Probability Compound": 104, 
    "Venn Diagram": 105, 
    "Scatter Plot": 106 
}

subject_meta = {
    "Linear Equations": {"color": "#b2f5ea", "icon": "📏", "desc": "Find x, variables, balancing.", "assignment_id": 1001, "problem_set_type": "Linear"},
    "Algebra":          {"color": "#e1bee7", "icon": "🧮", "desc": "Expand, factorize, solve.", "assignment_id": 1002, "problem_set_type": "Linear"},
    "Mean;Table":       {"color": "#ffecb3", "icon": "📊", "desc": "Averages, tables, freq.", "assignment_id": 1003, "problem_set_type": "Linear"},
    "Probability Compound": {"color": "#c8e6c9", "icon": "🎲", "desc": "Coin tosses, dice rolls.", "assignment_id": 1004, "problem_set_type": "Linear"},
    "Venn Diagram":     {"color": "#f8bbd0", "icon": "⭕", "desc": "Intersections, unions.", "assignment_id": 1005, "problem_set_type": "Linear"},
    "Scatter Plot":     {"color": "#bbdefb", "icon": "📈", "desc": "Correlations, trends.", "assignment_id": 1006, "problem_set_type": "Linear"}
}