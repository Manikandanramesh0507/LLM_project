import streamlit as st
from textblob import TextBlob
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.stem import PorterStemmer
from collections import Counter
import random
import time
import re
import string
import json
from datetime import datetime

# ── Download NLTK Data ─────────────────────────────────────────
nltk.download('stopwords',              quiet=True)
nltk.download('punkt',                  quiet=True)
nltk.download('punkt_tab',              quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)

# ── Page Config ────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Interview Preparation System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Sora', sans-serif;
    background-color: #010409;
    color: #e6edf3;
}

/* ── Metric Cards ── */
.metric-box {
    background: linear-gradient(135deg, #0d1117, #161b22);
    border: 1px solid #30363d;
    color: #e6edf3;
    padding: 18px 12px;
    border-radius: 14px;
    text-align: center;
    margin: 4px 0;
    box-shadow: 0 4px 20px rgba(88,166,255,0.08);
    transition: transform 0.2s;
}
.metric-box:hover { transform: translateY(-2px); }
.metric-box h2 { margin: 0; font-size: 2em; font-weight: 800; }
.metric-box p  { margin: 6px 0 0; font-size: 0.78em; color: #8b949e; font-weight: 600; letter-spacing: 0.5px; }

/* ── Section Cards ── */
.nlp-card {
    background: #0d1117;
    border: 1px solid #21262d;
    border-left: 4px solid #58a6ff;
    padding: 14px 18px;
    border-radius: 10px;
    margin: 8px 0;
    font-size: 0.9em;
    line-height: 1.7;
}

/* ── Score Box ── */
.score-hero {
    background: linear-gradient(135deg, #0d1117, #161b22);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    margin: 12px 0;
}
.score-hero h1 { margin: 0; font-size: 3.5em; font-weight: 900; }
.score-hero p  { margin: 6px 0 0; font-size: 1em; font-weight: 700; }

/* ── Keyword Badge ── */
.kw-badge {
    display: inline-block;
    background: rgba(88,166,255,0.12);
    color: #58a6ff;
    border: 1px solid rgba(88,166,255,0.3);
    border-radius: 99px;
    padding: 3px 12px;
    margin: 3px;
    font-size: 0.8em;
    font-weight: 700;
}

/* ── Tip Box ── */
.tip-box {
    background: rgba(243,156,18,0.08);
    border: 1px solid rgba(243,156,18,0.3);
    border-left: 4px solid #f39c12;
    border-radius: 10px;
    padding: 12px 16px;
    color: #f0c060;
    font-size: 0.9em;
    font-weight: 600;
    margin: 8px 0;
}

/* ── History Card ── */
.history-card {
    background: #0d1117;
    border: 1px solid #21262d;
    border-radius: 12px;
    padding: 14px 18px;
    margin: 8px 0;
}

/* ── Feedback Item ── */
.feedback-item {
    background: rgba(243,156,18,0.08);
    border: 1px solid rgba(243,156,18,0.25);
    border-radius: 10px;
    padding: 10px 14px;
    color: #f0c060;
    font-size: 0.88em;
    font-weight: 600;
    margin: 6px 0;
}

/* ── Header Banner ── */
.header-banner {
    background: linear-gradient(135deg, #0d1117, #161b22);
    border: 1px solid #21262d;
    border-top: 3px solid #58a6ff;
    color: #e6edf3;
    padding: 22px 28px;
    border-radius: 16px;
    margin-bottom: 22px;
}
.header-banner h1 { margin: 0; font-size: 1.7em; font-weight: 900; letter-spacing: -0.5px; }
.header-banner p  { margin: 6px 0 0; opacity: 0.7; font-size: 0.88em; }

/* ── Streak Banner ── */
.streak-box {
    background: linear-gradient(135deg, rgba(231,76,60,0.15), rgba(243,156,18,0.1));
    border: 1px solid rgba(231,76,60,0.4);
    border-radius: 99px;
    padding: 6px 18px;
    display: inline-block;
    font-weight: 800;
    font-size: 0.88em;
    color: #f39c12;
}

/* ── Progress Bar custom ── */
.prog-wrap { margin: 8px 0; }
.prog-label { display: flex; justify-content: space-between; font-size: 0.78em; color: #8b949e; margin-bottom: 4px; font-weight:600; }
.prog-bar-bg { background: #21262d; border-radius: 99px; height: 8px; overflow: hidden; }
.prog-bar-fill { height: 100%; border-radius: 99px; transition: width 0.8s ease; }

/* ── Leaderboard Row ── */
.lb-row {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 10px;
    padding: 10px 16px;
    margin: 6px 0;
    display: flex;
    align-items: center;
    gap: 12px;
}
.lb-medal { font-size: 1.4em; }
.lb-score { font-size: 1.1em; font-weight: 900; margin-left: auto; }

/* ── STAR card ── */
.star-card {
    background: #0d1117;
    border: 1px solid #21262d;
    border-radius: 10px;
    padding: 14px 16px;
    margin: 6px 0;
    display: flex;
    align-items: flex-start;
    gap: 14px;
}
.star-letter {
    min-width: 38px; height: 38px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-weight: 900; font-size: 1.2em;
}

/* ── Comparison table ── */
.comp-table { width: 100%; border-collapse: collapse; }
.comp-table th {
    background: #161b22; color: #8b949e;
    padding: 8px 12px; font-size: 0.78em;
    text-align: left; border-bottom: 1px solid #21262d;
}
.comp-table td {
    padding: 9px 12px; font-size: 0.87em;
    border-bottom: 1px solid #21262d; color: #e6edf3;
}
.comp-table tr:last-child td { border-bottom: none; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #0d1117 !important;
    border-right: 1px solid #21262d;
}
.sidebar-section {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 14px;
}

/* ── Question Box ── */
.question-box {
    background: linear-gradient(135deg, rgba(88,166,255,0.08), rgba(188,140,255,0.05));
    border: 1px solid rgba(88,166,255,0.3);
    border-radius: 14px;
    padding: 18px 22px;
    font-size: 1.05em;
    font-weight: 700;
    color: #e6edf3;
    line-height: 1.5;
    margin-bottom: 16px;
}

/* ── Buttons ── */
div[data-testid="stButton"] button {
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-family: 'Sora', sans-serif !important;
    transition: all 0.2s !important;
}

/* ── Tabs ── */
div[data-testid="stTabs"] button {
    font-family: 'Sora', sans-serif !important;
    font-weight: 700 !important;
}

/* ── Text Area ── */
textarea {
    background: #161b22 !important;
    color: #e6edf3 !important;
    border: 1px solid #30363d !important;
    border-radius: 10px !important;
    font-family: 'Sora', sans-serif !important;
}
textarea:focus { border-color: #58a6ff !important; }

/* ── Select / Slider ── */
div[data-testid="stSelectbox"] > div { background: #161b22 !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0d1117; }
::-webkit-scrollbar-thumb { background: #30363d; border-radius: 3px; }

.sample-box {
    background: rgba(46,204,113,0.06);
    border: 1px solid rgba(46,204,113,0.25);
    border-radius: 10px;
    padding: 14px 16px;
    color: #e6edf3;
    font-size: 0.88em;
    line-height: 1.7;
}
</style>
""", unsafe_allow_html=True)

# ── NLP Engine ─────────────────────────────────────────────────
stemmer    = PorterStemmer()
stop_words = set(stopwords.words('english'))

def nlp_analyze(text):
    """Full NLP analysis pipeline — original scoring preserved."""
    blob         = TextBlob(text)
    sentences    = sent_tokenize(text)
    words_raw    = word_tokenize(text.lower())
    words_clean  = [w for w in words_raw if w.isalpha() and w not in stop_words]
    word_count   = len(text.split())
    sent_count   = len(sentences)
    avg_sent_len = round(word_count / max(sent_count, 1), 1)

    polarity     = blob.sentiment.polarity
    subjectivity = blob.sentiment.subjectivity

    if polarity > 0.2:
        sentiment = ("Positive 😊", "#2ecc71")
    elif polarity < -0.1:
        sentiment = ("Negative 😟", "#e74c3c")
    else:
        sentiment = ("Neutral 😐", "#f39c12")

    if subjectivity > 0.6:
        subj_label = "Subjective (Opinion-based)"
    elif subjectivity < 0.3:
        subj_label = "Objective (Fact-based) ✅"
    else:
        subj_label = "Balanced"

    freq         = Counter(words_clean)
    top_keywords = freq.most_common(8)

    syllables = sum(max(1, len(re.findall(r'[aeiou]', w))) for w in words_raw if w.isalpha())
    if word_count > 0 and sent_count > 0:
        fk_score = 206.835 - 1.015*(word_count/sent_count) - 84.6*(syllables/max(word_count,1))
        fk_score = max(0, min(100, round(fk_score, 1)))
    else:
        fk_score = 0

    if fk_score >= 70:
        readability = ("Easy to Read ✅", "#2ecc71")
    elif fk_score >= 50:
        readability = ("Moderate 📖", "#f39c12")
    else:
        readability = ("Complex 🧠", "#e74c3c")

    unique_words   = len(set(words_clean))
    vocab_richness = round(unique_words / max(len(words_clean), 1) * 100, 1)

    # ── ORIGINAL SCORING SYSTEM (unchanged) ────────────────────
    score    = 0
    feedback = []

    if word_count >= 30:
        score += 2
    else:
        feedback.append("📌 Add more detail — aim for at least 30 words.")

    if any(w in text.lower() for w in ["example", "for instance", "such as", "like"]):
        score += 2
    else:
        feedback.append("📌 Include a real-world example to strengthen your answer.")

    if any(w in text.lower() for w in ["project", "work", "experience", "built", "developed", "implemented"]):
        score += 2
    else:
        feedback.append("📌 Mention your personal project or work experience.")

    if sent_count >= 3:
        score += 2
    else:
        feedback.append("📌 Structure your answer with at least 3 sentences.")

    if polarity >= 0:
        score += 1
    else:
        feedback.append("📌 Use a more positive and confident tone.")

    if vocab_richness >= 60:
        score += 1
    else:
        feedback.append("📌 Use more varied vocabulary to sound professional.")

    return {
        "word_count":    word_count,
        "sent_count":    sent_count,
        "avg_sent_len":  avg_sent_len,
        "polarity":      round(polarity, 3),
        "subjectivity":  round(subjectivity, 3),
        "sentiment":     sentiment,
        "subj_label":    subj_label,
        "top_keywords":  top_keywords,
        "fk_score":      fk_score,
        "readability":   readability,
        "vocab_richness": vocab_richness,
        "unique_words":  unique_words,
        "score":         score,
        "feedback":      feedback
    }

# ── Helper: HTML progress bar ──────────────────────────────────
def progress_bar(value, max_val=100, color="#58a6ff", label="", show_val=True):
    pct = min(100, round(value / max_val * 100))
    disp = f"{value}{'%' if max_val==100 else f'/{max_val}'}" if show_val else ""
    return f"""
    <div class="prog-wrap">
      <div class="prog-label">
        <span>{label}</span>
        <span style="color:{color};">{disp}</span>
      </div>
      <div class="prog-bar-bg">
        <div class="prog-bar-fill" style="width:{pct}%;background:linear-gradient(90deg,{color}88,{color});"></div>
      </div>
    </div>"""

# ── Data ──────────────────────────────────────────────────────
questions = {
    "Software Developer": [
        "Explain Object-Oriented Programming.",
        "What is a REST API?",
        "Difference between Stack and Queue?",
        "What is multithreading?",
        "Explain MVC architecture.",
        "What is a design pattern? Give an example.",
        "Explain the concept of recursion.",
        "What is time complexity and Big-O notation?"
    ],
    "Data Scientist": [
        "What is Machine Learning?",
        "Explain Overfitting.",
        "What is Data Preprocessing?",
        "What is feature engineering?",
        "Difference between supervised and unsupervised learning?",
        "What is a confusion matrix?",
        "Explain the bias-variance tradeoff.",
        "What is Principal Component Analysis (PCA)?"
    ],
    "Web Developer": [
        "What is HTML?",
        "Explain CSS Flexbox.",
        "What is JavaScript?",
        "What is DOM?",
        "Explain responsive design.",
        "What is an API call in JavaScript?",
        "What is React and why is it used?",
        "Explain the box model in CSS."
    ],
    "AI Engineer": [
        "What is NLP?",
        "Explain Neural Networks.",
        "What is Deep Learning?",
        "What is transformer architecture?",
        "What is model training?",
        "What is attention mechanism?",
        "Explain transfer learning.",
        "What is a loss function?"
    ],
    "Machine Learning Engineer": [
        "What is gradient descent?",
        "What is bias vs variance?",
        "Explain cross validation.",
        "What is feature scaling?",
        "What is model deployment?",
        "What is regularization?",
        "Explain ensemble methods.",
        "What is hyperparameter tuning?"
    ],
    "Python Developer": [
        "What are Python decorators?",
        "What is list comprehension?",
        "Difference between tuple and list?",
        "What is a virtual environment?",
        "What is a lambda function?",
        "Explain Python's GIL.",
        "What are generators in Python?",
        "What is the difference between deepcopy and copy?"
    ],
    "Cloud Engineer": [
        "What is cloud computing?",
        "Explain AWS EC2.",
        "What is serverless computing?",
        "What is load balancing?",
        "What is containerization?",
        "What is auto-scaling?",
        "Explain VPC in cloud.",
        "What is object storage?"
    ],
    "DevOps Engineer": [
        "What is CI/CD?",
        "What is Docker?",
        "What is Kubernetes?",
        "What is Infrastructure as Code?",
        "What is monitoring?",
        "Explain blue-green deployment.",
        "What is a service mesh?",
        "What are Helm charts?"
    ]
}

sample_answers = {
    "Explain Object-Oriented Programming.":
        "OOP is a programming paradigm based on objects and classes. It includes four pillars: Encapsulation (hiding data), Inheritance (reusing code), Polymorphism (many forms), and Abstraction (hiding complexity). For example, a Car class can have attributes like speed and methods like drive().",
    "What is Machine Learning?":
        "Machine Learning is a subset of AI where systems learn patterns from data and improve over time without being explicitly programmed. For example, spam filters learn from labeled emails to classify new messages. It includes supervised, unsupervised, and reinforcement learning.",
    "What is HTML?":
        "HTML stands for HyperText Markup Language. It is the standard language used to structure web pages using elements like headings, paragraphs, links, and images. For example, the h1 tag defines a heading and the p tag defines a paragraph.",
    "What is NLP?":
        "Natural Language Processing is a field of AI that enables computers to understand, interpret, and generate human language. For example, chatbots, sentiment analysis, and machine translation all use NLP. It involves tokenization, stemming, and deep learning models like BERT.",
    "What is cloud computing?":
        "Cloud computing delivers computing services such as servers, storage, databases, networking, and software over the internet. For example, AWS, Google Cloud, and Microsoft Azure are major cloud providers. It offers scalability, cost savings, and high availability.",
    "What is gradient descent?":
        "Gradient descent is an optimization algorithm used to minimize a loss function in machine learning. It works by iteratively adjusting model parameters in the direction of the steepest descent. For example, in training a neural network, gradient descent helps find the best weights. I implemented it in a project to train a regression model.",
    "What is Docker?":
        "Docker is a containerization platform that packages applications and dependencies into isolated containers. For example, I used Docker to deploy a Python web app ensuring it runs consistently across development and production. Containers are lightweight compared to virtual machines and improve deployment efficiency.",
}

resources = {
    "Software Developer":        ["https://developer.mozilla.org", "https://geeksforgeeks.org", "https://stackoverflow.com"],
    "Data Scientist":             ["https://kaggle.com", "https://towardsdatascience.com", "https://scikit-learn.org"],
    "Web Developer":              ["https://developer.mozilla.org", "https://css-tricks.com", "https://w3schools.com"],
    "AI Engineer":                ["https://huggingface.co", "https://paperswithcode.com", "https://towardsdatascience.com"],
    "Machine Learning Engineer":  ["https://scikit-learn.org", "https://kaggle.com", "https://machinelearningmastery.com"],
    "Python Developer":           ["https://realpython.com", "https://docs.python.org", "https://geeksforgeeks.org"],
    "Cloud Engineer":             ["https://aws.amazon.com", "https://cloud.google.com", "https://learn.microsoft.com/azure"],
    "DevOps Engineer":            ["https://docker.com", "https://kubernetes.io", "https://devops.com"]
}

role_icons = {
    "Software Developer":"💻","Data Scientist":"📊","Web Developer":"🌐",
    "AI Engineer":"🤖","Machine Learning Engineer":"🧠","Python Developer":"🐍",
    "Cloud Engineer":"☁️","DevOps Engineer":"⚙️"
}

tips = [
    "Use the STAR method — Situation, Task, Action, Result.",
    "Always give a real-world example in your answer.",
    "Keep your answer between 60–120 words for clarity.",
    "Maintain a positive and confident tone.",
    "Mention your personal project or hands-on experience.",
    "Start with a definition, then explain with an example.",
    "Avoid filler words like 'umm', 'basically', 'you know'.",
    "Structure: Definition → Explanation → Example → Result.",
    "Quantify your results whenever possible (e.g., '20% faster').",
    "Smile and maintain eye contact during in-person interviews.",
    "Research the company before your interview.",
    "Prepare 2-3 questions to ask the interviewer at the end."
]

star_method = [
    ("S", "Situation", "Describe the context and background of your example.", "#58a6ff"),
    ("T", "Task",      "Explain your specific responsibility or challenge.",    "#2ecc71"),
    ("A", "Action",    "Describe the exact steps you took to address it.",      "#bc8cff"),
    ("R", "Result",    "Share the measurable outcome and what you learned.",    "#f39c12"),
]

# ── Session State Init ─────────────────────────────────────────
for key, default in [
    ("history", []),
    ("streak",  0),
    ("question", None),
    ("start_time", None),
    ("show_analysis", False),
    ("active_tip", None),
    ("mock_mode", False),
    ("mock_questions", []),
    ("mock_index", 0),
    ("mock_answers", []),
]:
    if key not in st.session_state:
        st.session_state[key] = default

# ── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:10px 0 16px;">
      <div style="font-size:2.5em;">🤖</div>
      <div style="font-weight:900;font-size:1.05em;color:#e6edf3;">Interview Prep AI</div>
      <div style="font-size:0.72em;color:#8b949e;margin-top:2px;">NLP-Powered Practice</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    role = st.selectbox("🎯 Job Role", list(questions.keys()),
                        format_func=lambda r: f"{role_icons[r]} {r}")
    difficulty = st.slider("🔥 Difficulty", 1, 5, 3)
    st.markdown(f"<div style='text-align:center;margin-top:8px;font-size:0.88em;color:#f39c12;font-weight:700;'>{'⭐'*difficulty} {'Easy' if difficulty<=2 else 'Medium' if difficulty<=3 else 'Hard'}</div>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Streak
    if st.session_state.streak > 0:
        st.markdown(f"<div class='streak-box'>🔥 {st.session_state.streak} Answer Streak!</div><br>", unsafe_allow_html=True)

    # Stats
    if st.session_state.history:
        scores = [h['score'] for h in st.session_state.history]
        avg_score = round(sum(scores)/len(scores), 1)
        best_score = max(scores)
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("<div style='font-size:0.75em;color:#8b949e;font-weight:700;letter-spacing:1px;margin-bottom:10px;'>📈 YOUR STATS</div>", unsafe_allow_html=True)
        cols = st.columns(2)
        cols[0].metric("Attempts", len(st.session_state.history))
        cols[1].metric("Avg Score", f"{avg_score}/10")
        cols2 = st.columns(2)
        cols2[0].metric("Best", f"{best_score}/10")
        cols2[1].metric("Streak", f"🔥{st.session_state.streak}")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("<div style='font-size:0.75em;color:#8b949e;font-weight:700;letter-spacing:1px;margin-bottom:10px;'>📚 RESOURCES</div>", unsafe_allow_html=True)
    for site in resources[role]:
        label = site.replace("https://","").split("/")[0]
        st.markdown(f"🔗 [{label}]({site})", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Header ─────────────────────────────────────────────────────
st.markdown(f"""
<div class="header-banner">
  <h1>🤖 AI Interview Preparation System</h1>
  <p>Practice questions · NLP-powered answer analysis · Real-time feedback · Mock Interview Mode</p>
</div>
""", unsafe_allow_html=True)

# ── TABS ───────────────────────────────────────────────────────
tab_practice, tab_mock, tab_history, tab_leaderboard, tab_tips = st.tabs([
    "🎯 Practice", "🎬 Mock Interview", "📜 History", "🏆 Leaderboard", "💡 Tips & STAR"
])

# ══════════════════════════════════════════════════════════════
# TAB 1 — PRACTICE
# ══════════════════════════════════════════════════════════════
with tab_practice:

    # Action Row
    c1, c2, c3, c4 = st.columns([2,2,1,1])
    gen_btn   = c1.button("🎯 Generate Question",       use_container_width=True)
    tip_btn   = c2.button("💡 Random Tip",              use_container_width=True)
    clear_btn = c3.button("🔄 Reset",                   use_container_width=True)
    skip_btn  = c4.button("⏭️ Skip",                    use_container_width=True)

    if gen_btn:
        st.session_state.question    = random.choice(questions[role])
        st.session_state.start_time  = time.time()
        st.session_state.show_analysis = False

    if tip_btn:
        st.session_state.active_tip = random.choice(tips)

    if clear_btn:
        st.session_state.question      = None
        st.session_state.show_analysis = False
        st.session_state.active_tip    = None

    if skip_btn and st.session_state.question:
        st.session_state.question    = random.choice(questions[role])
        st.session_state.start_time  = time.time()
        st.session_state.show_analysis = False

    if st.session_state.active_tip:
        st.markdown(f"<div class='tip-box'>💡 {st.session_state.active_tip}</div>", unsafe_allow_html=True)

    # Welcome State
    if not st.session_state.question:
        st.markdown("""
        <div style="background:#0d1117;border:2px dashed #21262d;border-radius:16px;
                    padding:48px 24px;text-align:center;margin-top:16px;">
          <div style="font-size:3em;margin-bottom:12px;">🎙️</div>
          <div style="font-size:1.1em;font-weight:800;color:#e6edf3;margin-bottom:8px;">
            Ready to ace your interview?
          </div>
          <div style="color:#8b949e;font-size:0.88em;">
            Select your role from the sidebar and click <b style="color:#58a6ff;">Generate Question</b>
          </div>
        </div>""", unsafe_allow_html=True)

    else:
        # Timer display
        elapsed = int(time.time() - (st.session_state.start_time or time.time()))
        timer_color = "#e74c3c" if elapsed>120 else "#f39c12" if elapsed>60 else "#2ecc71"
        m, s = divmod(elapsed, 60)
        timer_label = "🐢 Slow" if elapsed>120 else "⚠️ Fair" if elapsed>60 else "✅ Fast"
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:14px;margin-bottom:14px;">
          <div style="background:#0d1117;border:2px solid {timer_color}44;border-radius:12px;
                      padding:8px 18px;display:inline-flex;align-items:center;gap:10px;">
            <span style="font-size:1.1em;">⏱️</span>
            <span style="font-family:monospace;font-size:1.3em;font-weight:900;color:{timer_color};">
              {m:02d}:{s:02d}
            </span>
            <span style="font-size:0.75em;color:#8b949e;">{timer_label}</span>
          </div>
          <span style="background:rgba(88,166,255,0.12);color:#58a6ff;border:1px solid rgba(88,166,255,0.3);
                       border-radius:99px;padding:4px 14px;font-size:0.78em;font-weight:700;">
            {role_icons[role]} {role}
          </span>
          <span style="background:rgba(243,156,18,0.12);color:#f39c12;border:1px solid rgba(243,156,18,0.3);
                       border-radius:99px;padding:4px 14px;font-size:0.78em;font-weight:700;">
            {'⭐'*difficulty}
          </span>
        </div>""", unsafe_allow_html=True)

        st.markdown(f"<div class='question-box'>📌 {st.session_state.question}</div>", unsafe_allow_html=True)

        answer = st.text_area(
            "✍️ Your Answer",
            height=170,
            placeholder="Use STAR method: Situation → Task → Action → Result. Include a real-world example...",
            key="answer_input"
        )

        word_count_live = len(answer.split()) if answer.strip() else 0
        wc_color = "#2ecc71" if word_count_live>=30 else "#f39c12" if word_count_live>=15 else "#e74c3c"
        st.markdown(f"<div style='font-size:0.78em;color:{wc_color};text-align:right;margin-top:-10px;margin-bottom:8px;font-weight:700;'>{word_count_live} words {'✅' if word_count_live>=30 else '(aim for 30+)'}</div>", unsafe_allow_html=True)

        analyze_btn = st.button("📊 Analyze Answer with NLP", use_container_width=True, type="primary")

        if analyze_btn:
            if answer.strip():
                time_taken = int(time.time() - (st.session_state.start_time or time.time()))
                nlp = nlp_analyze(answer)
                score = nlp['score']

                # Update streak
                if score >= 8:
                    st.session_state.streak += 1
                else:
                    st.session_state.streak = 0

                # Save history
                st.session_state.history.append({
                    "role":      role,
                    "question":  st.session_state.question,
                    "answer":    answer,
                    "score":     score,
                    "words":     nlp['word_count'],
                    "sentiment": nlp['sentiment'][0],
                    "time":      time_taken,
                    "ts":        datetime.now().strftime("%d %b %Y %H:%M")
                })

                st.markdown("---")
                st.subheader("📊 NLP Analysis Report")

                # ── Metric Row ────────────────────────────────
                m1,m2,m3,m4,m5 = st.columns(5)
                m1.markdown(f"<div class='metric-box'><h2 style='color:#58a6ff;'>{nlp['word_count']}</h2><p>📝 WORDS</p></div>", unsafe_allow_html=True)
                m2.markdown(f"<div class='metric-box'><h2 style='color:#2ecc71;'>{nlp['sent_count']}</h2><p>✂️ SENTENCES</p></div>", unsafe_allow_html=True)
                m3.markdown(f"<div class='metric-box'><h2 style='color:#bc8cff;'>{nlp['unique_words']}</h2><p>🔤 UNIQUE WORDS</p></div>", unsafe_allow_html=True)
                m4.markdown(f"<div class='metric-box'><h2 style='color:#f39c12;'>{nlp['vocab_richness']}%</h2><p>📚 VOCAB RICH</p></div>", unsafe_allow_html=True)
                timer_color2 = "#e74c3c" if time_taken>120 else "#f39c12" if time_taken>60 else "#2ecc71"
                m5.markdown(f"<div class='metric-box'><h2 style='color:{timer_color2};'>{time_taken}s</h2><p>⏱️ TIME TAKEN</p></div>", unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # ── Score Hero ────────────────────────────────
                score_color = "#2ecc71" if score>=8 else "#f39c12" if score>=5 else "#e74c3c"
                score_label = "Excellent! 🌟" if score>=8 else "Good 👍" if score>=5 else "Needs Improvement 📈"
                st.markdown(f"""
                <div class="score-hero" style="border:2px solid {score_color}55;">
                  <div style="font-size:0.75em;color:#8b949e;letter-spacing:2px;font-weight:700;margin-bottom:6px;">INTERVIEW SCORE</div>
                  <div style="font-size:3.5em;font-weight:900;color:{score_color};line-height:1;">{score}<span style="font-size:0.5em;color:#8b949e;">/10</span></div>
                  <div style="font-size:1em;font-weight:700;color:{score_color};margin-top:6px;">{score_label}</div>
                </div>""", unsafe_allow_html=True)

                # Progress bars
                st.markdown(progress_bar(score, 10, score_color, "Overall Score"), unsafe_allow_html=True)
                st.markdown(progress_bar(nlp['vocab_richness'], 100, "#bc8cff", "Vocabulary Richness"), unsafe_allow_html=True)
                st.markdown(progress_bar(nlp['fk_score'], 100, "#58a6ff", "Readability (Flesch-Kincaid)"), unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)

                # ── Two Column Analysis ────────────────────────
                left, right = st.columns(2)

                with left:
                    st.markdown("#### 😊 Sentiment Analysis")
                    sentiment_label, sentiment_color = nlp['sentiment']
                    read_label, read_color           = nlp['readability']
                    st.markdown(f"""
                    <div class='nlp-card'>
                      <b>Sentiment:</b> <span style='color:{sentiment_color};font-weight:800;'>{sentiment_label}</span><br>
                      <b>Polarity:</b> {nlp['polarity']} &nbsp;|&nbsp; <b>Subjectivity:</b> {nlp['subjectivity']}<br>
                      <b>Tone Type:</b> <span style='color:#58a6ff;'>{nlp['subj_label']}</span>
                    </div>""", unsafe_allow_html=True)

                    st.markdown("#### 🔑 Top Keywords")
                    if nlp['top_keywords']:
                        kw_html = "".join([f"<span class='kw-badge'>{w} ({c})</span>" for w,c in nlp['top_keywords']])
                        st.markdown(kw_html, unsafe_allow_html=True)
                    else:
                        st.write("No significant keywords found.")

                with right:
                    st.markdown("#### 📖 Readability Analysis")
                    st.markdown(f"""
                    <div class='nlp-card' style='border-left-color:#bc8cff;'>
                      <b>Flesch-Kincaid Score:</b> <span style='color:#bc8cff;font-weight:800;'>{nlp['fk_score']}/100</span><br>
                      <b>Readability:</b> <span style='color:{read_color};font-weight:800;'>{read_label}</span><br>
                      <b>Avg Sentence Length:</b> {nlp['avg_sent_len']} words
                    </div>""", unsafe_allow_html=True)

                    st.markdown("#### ⏱️ Response Time")
                    if time_taken <= 30:
                        st.success(f"✅ Excellent! Answered in {time_taken} seconds.")
                    elif time_taken <= 60:
                        st.warning(f"⚠️ Good. Answered in {time_taken} seconds.")
                    else:
                        st.error(f"🐢 Slow response. Took {time_taken} seconds.")

                # ── NLP Deep Dive ─────────────────────────────
                with st.expander("🔬 Advanced NLP Deep Dive", expanded=False):
                    d1, d2 = st.columns(2)
                    with d1:
                        st.markdown("**📐 Structural Analysis**")
                        st.markdown(f"""
                        <div class='nlp-card'>
                          <b>Total Words:</b> {nlp['word_count']}<br>
                          <b>Total Sentences:</b> {nlp['sent_count']}<br>
                          <b>Avg Words/Sentence:</b> {nlp['avg_sent_len']}<br>
                          <b>Unique Content Words:</b> {nlp['unique_words']}<br>
                          <b>Vocabulary Richness:</b> {nlp['vocab_richness']}%
                        </div>""", unsafe_allow_html=True)
                    with d2:
                        st.markdown("**🧪 Linguistic Scores**")
                        st.markdown(f"""
                        <div class='nlp-card' style='border-left-color:#2ecc71;'>
                          <b>Sentiment Polarity:</b> {nlp['polarity']} <small style='color:#8b949e;'>(-1 neg → +1 pos)</small><br>
                          <b>Subjectivity Score:</b> {nlp['subjectivity']} <small style='color:#8b949e;'>(0 obj → 1 subj)</small><br>
                          <b>Flesch-Kincaid:</b> {nlp['fk_score']}/100<br>
                          <b>Tone Classification:</b> {nlp['subj_label']}
                        </div>""", unsafe_allow_html=True)

                # ── AI Suggestions ────────────────────────────
                st.markdown("---")
                if nlp['feedback']:
                    st.subheader("🤖 AI Suggestions to Improve")
                    for fb in nlp['feedback']:
                        st.markdown(f"<div class='feedback-item'>{fb}</div>", unsafe_allow_html=True)
                else:
                    st.success("✅ Great answer! No major improvements needed.")

                # ── Sample Answer + Comparison ─────────────────
                st.markdown("---")
                st.subheader("🧠 Sample Answer & Comparison")
                if st.session_state.question in sample_answers:
                    with st.expander("👁️ View Sample Answer & Compare", expanded=False):
                        st.markdown(f"<div class='sample-box'>{sample_answers[st.session_state.question]}</div>", unsafe_allow_html=True)
                        st.markdown("<br>**📊 Your Answer vs Sample Answer:**", unsafe_allow_html=True)
                        sample_nlp = nlp_analyze(sample_answers[st.session_state.question])

                        st.markdown(f"""
                        <table class='comp-table'>
                          <thead>
                            <tr>
                              <th>Metric</th>
                              <th style='color:#58a6ff;'>Your Answer</th>
                              <th style='color:#8b949e;'>Sample Answer</th>
                            </tr>
                          </thead>
                          <tbody>
                            <tr><td>Word Count</td>
                                <td style='color:#58a6ff;font-weight:700;'>{nlp['word_count']}</td>
                                <td style='color:#8b949e;'>{sample_nlp['word_count']}</td></tr>
                            <tr><td>Score</td>
                                <td style='color:{score_color};font-weight:800;'>{nlp['score']}/10</td>
                                <td style='color:#8b949e;'>{sample_nlp['score']}/10</td></tr>
                            <tr><td>Vocab Richness</td>
                                <td style='color:#bc8cff;font-weight:700;'>{nlp['vocab_richness']}%</td>
                                <td style='color:#8b949e;'>{sample_nlp['vocab_richness']}%</td></tr>
                            <tr><td>Readability</td>
                                <td style='color:#f39c12;font-weight:700;'>{nlp['fk_score']}</td>
                                <td style='color:#8b949e;'>{sample_nlp['fk_score']}</td></tr>
                            <tr><td>Sentences</td>
                                <td style='color:#2ecc71;font-weight:700;'>{nlp['sent_count']}</td>
                                <td style='color:#8b949e;'>{sample_nlp['sent_count']}</td></tr>
                          </tbody>
                        </table>""", unsafe_allow_html=True)
                else:
                    st.info("Sample answer not available for this question. Try generating a different question!")

            else:
                st.warning("⚠️ Please type your answer before analyzing.")

# ══════════════════════════════════════════════════════════════
# TAB 2 — MOCK INTERVIEW MODE
# ══════════════════════════════════════════════════════════════
with tab_mock:
    st.markdown("""
    <div style='background:linear-gradient(135deg,rgba(188,140,255,0.1),rgba(88,166,255,0.05));
                border:1px solid rgba(188,140,255,0.3);border-radius:14px;padding:18px 22px;margin-bottom:18px;'>
      <h3 style='margin:0;color:#bc8cff;'>🎬 Mock Interview Mode</h3>
      <p style='margin:6px 0 0;color:#8b949e;font-size:0.88em;'>
        Answer 5 questions back-to-back and get a final performance report.
      </p>
    </div>""", unsafe_allow_html=True)

    if not st.session_state.mock_mode:
        num_q = st.selectbox("Number of questions", [3, 5, 8], index=1)
        if st.button("🚀 Start Mock Interview", use_container_width=True, type="primary"):
            all_qs = questions[role]
            st.session_state.mock_questions = random.sample(all_qs, min(num_q, len(all_qs)))
            st.session_state.mock_index     = 0
            st.session_state.mock_answers   = []
            st.session_state.mock_mode      = True
            st.rerun()
    else:
        idx   = st.session_state.mock_index
        total = len(st.session_state.mock_questions)

        if idx < total:
            # Progress
            prog_pct = idx/total*100
            st.markdown(f"""
            <div style='display:flex;justify-content:space-between;font-size:0.8em;color:#8b949e;margin-bottom:6px;font-weight:700;'>
              <span>Question {idx+1} of {total}</span>
              <span style='color:#bc8cff;'>{int(prog_pct)}% complete</span>
            </div>
            <div style='background:#21262d;border-radius:99px;height:8px;margin-bottom:18px;overflow:hidden;'>
              <div style='width:{prog_pct}%;height:100%;background:linear-gradient(90deg,#bc8cff88,#bc8cff);border-radius:99px;'></div>
            </div>""", unsafe_allow_html=True)

            q = st.session_state.mock_questions[idx]
            st.markdown(f"<div class='question-box'>📌 {q}</div>", unsafe_allow_html=True)

            mock_answer = st.text_area("✍️ Your Answer", height=150, key=f"mock_{idx}",
                                       placeholder="Answer concisely using STAR method...")
            wc = len(mock_answer.split()) if mock_answer.strip() else 0
            wc_c = "#2ecc71" if wc>=30 else "#f39c12" if wc>=15 else "#e74c3c"
            st.markdown(f"<div style='font-size:0.78em;color:{wc_c};text-align:right;margin-top:-10px;margin-bottom:8px;font-weight:700;'>{wc} words</div>", unsafe_allow_html=True)

            col_next, col_quit = st.columns([3,1])
            next_btn = col_next.button("Next Question ▶️" if idx<total-1 else "Finish Interview ✅", use_container_width=True, type="primary")
            quit_btn = col_quit.button("Quit ✕", use_container_width=True)

            if next_btn:
                if mock_answer.strip():
                    nlp = nlp_analyze(mock_answer)
                    st.session_state.mock_answers.append({
                        "question": q, "answer": mock_answer, "nlp": nlp
                    })
                    st.session_state.mock_index += 1
                    st.rerun()
                else:
                    st.warning("Please write an answer before continuing.")

            if quit_btn:
                st.session_state.mock_mode = False
                st.rerun()

        else:
            # Final Report
            answers = st.session_state.mock_answers
            if answers:
                total_score = sum(a['nlp']['score'] for a in answers)
                avg_score   = round(total_score/len(answers), 1)
                avg_color   = "#2ecc71" if avg_score>=8 else "#f39c12" if avg_score>=5 else "#e74c3c"

                st.markdown(f"""
                <div class='score-hero' style='border:2px solid {avg_color}55;margin-bottom:18px;'>
                  <div style='font-size:0.75em;color:#8b949e;letter-spacing:2px;font-weight:700;margin-bottom:6px;'>MOCK INTERVIEW COMPLETE</div>
                  <div style='font-size:3em;font-weight:900;color:{avg_color};line-height:1;'>{avg_score}<span style='font-size:0.5em;color:#8b949e;'>/10 avg</span></div>
                  <div style='font-size:0.9em;color:#8b949e;margin-top:6px;'>Across {len(answers)} questions</div>
                </div>""", unsafe_allow_html=True)

                for i, a in enumerate(answers):
                    sc = a['nlp']['score']
                    sc_color = "#2ecc71" if sc>=8 else "#f39c12" if sc>=5 else "#e74c3c"
                    with st.expander(f"Q{i+1}: {a['question'][:55]}… | Score: {sc}/10"):
                        st.markdown(f"<div class='sample-box'>{a['answer']}</div>", unsafe_allow_html=True)
                        st.markdown(f"""
                        <div style='display:flex;gap:10px;margin-top:10px;flex-wrap:wrap;'>
                          <span class='kw-badge'>Score: {sc}/10</span>
                          <span class='kw-badge' style='color:#2ecc71;border-color:rgba(46,204,113,0.3);background:rgba(46,204,113,0.1);'>{a['nlp']['word_count']} words</span>
                          <span class='kw-badge' style='color:{a["nlp"]["sentiment"][1]};'>{a['nlp']['sentiment'][0]}</span>
                        </div>""", unsafe_allow_html=True)
                        if a['nlp']['feedback']:
                            for fb in a['nlp']['feedback']:
                                st.markdown(f"<div class='feedback-item'>{fb}</div>", unsafe_allow_html=True)

                if st.button("🔄 Start New Mock Interview", use_container_width=True):
                    st.session_state.mock_mode = False
                    st.rerun()

# ══════════════════════════════════════════════════════════════
# TAB 3 — HISTORY
# ══════════════════════════════════════════════════════════════
with tab_history:
    st.subheader(f"📜 Answer History ({len(st.session_state.history)} attempts)")

    if not st.session_state.history:
        st.markdown("""
        <div style='text-align:center;color:#8b949e;padding:40px;'>
          No history yet. Start practicing in the Practice tab!
        </div>""", unsafe_allow_html=True)
    else:
        # Filter
        filter_role = st.selectbox("Filter by Role", ["All"] + list(questions.keys()), key="hist_filter")
        filtered = st.session_state.history if filter_role=="All" else [h for h in st.session_state.history if h['role']==filter_role]

        for i, h in enumerate(reversed(filtered)):
            sc = h['score']
            sc_color = "#2ecc71" if sc>=8 else "#f39c12" if sc>=5 else "#e74c3c"
            with st.expander(f"Q{len(filtered)-i}: {h['question'][:58]}… | 🏆 {sc}/10"):
                cols = st.columns([2,1])
                with cols[0]:
                    st.markdown(f"<div style='font-size:0.78em;color:#8b949e;font-weight:700;margin-bottom:6px;'>{role_icons.get(h['role'],'🎯')} {h['role']} · {h.get('ts','')}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='sample-box'>{h['answer']}</div>", unsafe_allow_html=True)
                with cols[1]:
                    st.markdown(f"""
                    <div style='background:#161b22;border-radius:12px;padding:14px;text-align:center;'>
                      <div style='font-size:2em;font-weight:900;color:{sc_color};'>{sc}/10</div>
                      <div style='font-size:0.75em;color:#8b949e;margin-top:4px;'>{h['words']} words</div>
                      <div style='font-size:0.8em;color:#e6edf3;margin-top:4px;'>{h['sentiment']}</div>
                      <div style='font-size:0.75em;color:#8b949e;margin-top:4px;'>⏱️ {h.get('time','-')}s</div>
                    </div>""", unsafe_allow_html=True)

        # Download
        st.markdown("---")
        report_lines = []
        for i, h in enumerate(st.session_state.history):
            report_lines.append(
                f"Q{i+1}: {h['question']}\n"
                f"Role: {h['role']}\n"
                f"Answer: {h['answer']}\n"
                f"Score: {h['score']}/10 | Words: {h['words']} | Sentiment: {h['sentiment']} | Time: {h.get('time','-')}s\n"
                f"Date: {h.get('ts','')}\n"
                + "─"*50
            )
        report_text = "AI INTERVIEW PREP REPORT\n" + "═"*50 + "\n\n" + "\n\n".join(report_lines)
        st.download_button("⬇️ Download Full Interview Report", report_text,
                           file_name="interview_report.txt", use_container_width=True)

# ══════════════════════════════════════════════════════════════
# TAB 4 — LEADERBOARD
# ══════════════════════════════════════════════════════════════
with tab_leaderboard:
    st.subheader("🏆 Your Best Scores")

    if not st.session_state.history:
        st.markdown("<div style='text-align:center;color:#8b949e;padding:40px;'>Complete some practice questions to see your leaderboard!</div>", unsafe_allow_html=True)
    else:
        medals = ["🥇","🥈","🥉","4️⃣","5️⃣"]
        top5   = sorted(st.session_state.history, key=lambda x: x['score'], reverse=True)[:5]

        st.markdown("**🎖️ Top 5 Best Answers**")
        for i, h in enumerate(top5):
            sc = h['score']
            sc_color = "#2ecc71" if sc>=8 else "#f39c12" if sc>=5 else "#e74c3c"
            bg = "linear-gradient(90deg,rgba(46,204,113,0.08),#0d1117)" if i==0 else "#161b22"
            st.markdown(f"""
            <div class='lb-row' style='background:{bg};'>
              <span class='lb-medal'>{medals[i]}</span>
              <div style='flex:1;'>
                <div style='font-weight:700;color:#e6edf3;font-size:0.88em;'>{h['question'][:55]}…</div>
                <div style='color:#8b949e;font-size:0.72em;margin-top:2px;'>{role_icons.get(h['role'],'🎯')} {h['role']} · {h['words']} words · {h.get('ts','')}</div>
              </div>
              <span class='lb-score' style='color:{sc_color};'>{sc}/10</span>
            </div>""", unsafe_allow_html=True)

        # Performance by Role
        st.markdown("<br>**📊 Average Score by Role**", unsafe_allow_html=True)
        role_scores = {}
        for h in st.session_state.history:
            r = h['role']
            role_scores.setdefault(r, []).append(h['score'])

        for r, scores_list in sorted(role_scores.items(), key=lambda x: -sum(x[1])/len(x[1])):
            avg = round(sum(scores_list)/len(scores_list), 1)
            bar_color = "#2ecc71" if avg>=8 else "#f39c12" if avg>=5 else "#e74c3c"
            st.markdown(progress_bar(avg, 10, bar_color,
                f"{role_icons.get(r,'🎯')} {r} ({len(scores_list)} attempts)"), unsafe_allow_html=True)

        # Sentiment Distribution
        if len(st.session_state.history) > 2:
            st.markdown("<br>**😊 Sentiment Distribution**", unsafe_allow_html=True)
            sentiments = [h['sentiment'] for h in st.session_state.history]
            pos = sum(1 for s in sentiments if "Positive" in s)
            neu = sum(1 for s in sentiments if "Neutral" in s)
            neg = sum(1 for s in sentiments if "Negative" in s)
            total_s = len(sentiments)
            s1,s2,s3 = st.columns(3)
            s1.markdown(f"<div class='metric-box'><h2 style='color:#2ecc71;'>{pos}</h2><p>😊 POSITIVE</p></div>", unsafe_allow_html=True)
            s2.markdown(f"<div class='metric-box'><h2 style='color:#f39c12;'>{neu}</h2><p>😐 NEUTRAL</p></div>", unsafe_allow_html=True)
            s3.markdown(f"<div class='metric-box'><h2 style='color:#e74c3c;'>{neg}</h2><p>😟 NEGATIVE</p></div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# TAB 5 — TIPS & STAR METHOD
# ══════════════════════════════════════════════════════════════
with tab_tips:
    st.subheader("💡 Interview Tips & Strategies")

    tip_colors = ["#58a6ff","#2ecc71","#bc8cff","#f39c12","#e74c3c"]
    for i, tip in enumerate(tips):
        c = tip_colors[i % len(tip_colors)]
        st.markdown(f"""
        <div style='background:#0d1117;border:1px solid #21262d;border-left:4px solid {c};
                    border-radius:12px;padding:13px 18px;margin:7px 0;
                    font-size:0.9em;font-weight:600;color:#e6edf3;line-height:1.6;'>
          💡 {tip}
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("🧭 STAR Method Breakdown")
    for letter, title, desc, color in star_method:
        st.markdown(f"""
        <div class='star-card'>
          <div class='star-letter' style='background:{color}22;color:{color};'>{letter}</div>
          <div>
            <div style='font-weight:800;color:{color};font-size:0.95em;'>{title}</div>
            <div style='color:#8b949e;font-size:0.85em;margin-top:3px;'>{desc}</div>
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("🎯 Scoring Criteria")
    criteria = [
        ("30+ words",             2, "#58a6ff",  "Provide a detailed answer with sufficient length."),
        ("Real-world example",    2, "#2ecc71",  "Use 'for example', 'such as', 'like' in your answer."),
        ("Personal experience",   2, "#bc8cff",  "Mention project, work, built, developed, or implemented."),
        ("3+ sentences",          2, "#f39c12",  "Structure your answer clearly across multiple sentences."),
        ("Positive tone",         1, "#e74c3c",  "Keep your language confident and optimistic."),
        ("Vocabulary richness",   1, "#58a6ff",  "Use varied, professional vocabulary throughout."),
    ]
    for crit, pts, color, hint in criteria:
        st.markdown(f"""
        <div style='background:#0d1117;border:1px solid #21262d;border-radius:10px;
                    padding:12px 16px;margin:6px 0;display:flex;align-items:center;gap:14px;'>
          <div style='background:{color}22;color:{color};font-weight:900;font-size:1em;
                      border-radius:8px;padding:5px 12px;white-space:nowrap;'>+{pts} pts</div>
          <div>
            <div style='font-weight:700;color:#e6edf3;font-size:0.9em;'>{crit}</div>
            <div style='color:#8b949e;font-size:0.78em;margin-top:2px;'>{hint}</div>
          </div>
        </div>""", unsafe_allow_html=True)

# ── Footer ─────────────────────────────────────────────────────
st.markdown("""
<br>
<div style='text-align:center;padding:16px;border-top:1px solid #21262d;
            color:#8b949e;font-size:0.75em;'>
  🤖 AI Interview Prep · Powered by Python, NLTK & TextBlob NLP · Scoring system preserved ✅
</div>""", unsafe_allow_html=True)
