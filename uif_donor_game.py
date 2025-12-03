# GivingLens — Donor Capacity Trainer (Streamlit Game)
# Run locally with:  streamlit run uif_donor_game.py

import streamlit as st
import random
import math
from dataclasses import dataclass
from typing import Dict, List, Tuple

st.set_page_config(
    page_title='GivingLens — Donor Capacity Trainer',
    page_icon='🔎',
    layout='centered'
)

# --------------------------
# Data structures & helpers
# --------------------------

TIERS: List[str] = ['<25k', '25k–100k', '100k–500k', '500k+']

@dataclass
class Donor:
    name: str
    age: int
    degree: str
    location: str
    role: str
    employer: str
    scores: Dict[str, float]

AFFLUENT_LOCS: List[Tuple[str, float]] = [
    ('Winnetka, IL', 1.6),
    ('Hinsdale, IL', 1.5),
    ('Lake Forest, IL', 1.6),
    ('Naperville, IL', 1.25),
    ('Chicago (Loop), IL', 1.30),
]
MID_LOCS: List[Tuple[str, float]] = [
    ('Champaign, IL', 1.00),
    ('Urbana, IL', 1.00),
    ('Springfield, IL', 0.95),
    ('Peoria, IL', 0.95),
    ('Rockford, IL', 0.90),
]
LOW_LOCS: List[Tuple[str, float]] = [
    ('Decatur, IL', 0.85),
    ('Kankakee, IL', 0.85),
    ('Galesburg, IL', 0.85),
    ('East St. Louis, IL', 0.80),
]

ROLES: List[Tuple[str, str, List[str]]] = [
    ('CFO', 'exec', ['MedTech Co.', 'Midwest Holdings', 'Heliox Bio', 'Acme Industrial']),
    ('SVP', 'exec', ['Great Lakes Bank', 'Prairie Logistics', 'Northstar Capital']),
    ('Director', 'mgr', ['Midwest Plastics Group', 'Illini Health', 'Apex Analytics']),
    ('Senior Engineer', 'pro', ['ADM', 'Caterpillar', 'AbbVie']),
    ('Software Engineer', 'pro', ['NVIDIA', 'Google', 'Epic Systems']),
    ('Product Manager', 'pro', ['Salesforce', 'Microsoft', 'Illinois Tool Works']),
    ('Policy Analyst', 'public', ['State of Illinois', 'City of Chicago', 'IDOT']),
    ('Teacher', 'public', ['Unit 4 Schools', 'CPS', 'U-High']),
    ('Small Business Owner', 'smb', ['Self-Employed', 'Family LLC', 'Main St. Ventures']),
]

DEGREES: List[str] = [
    'MBA ’94',
    'BS ’14 Political Science',
    'BS ’99 Mechanical Engineering',
    'MS ’12 Data Science',
    'BS ’10 Finance',
    'BS ’08 Electrical Engineering',
    'BS ’15 Marketing',
    'BS ’17 Accounting',
    'PhD ’05 Chemistry',
    'BS ’13 Industrial Engineering',
]

FIRST_NAMES: List[str] = ['Jordan', 'Taylor', 'Devon', 'Alex', 'Casey', 'Riley', 'Morgan', 'Quinn', 'Avery', 'Parker', 'Drew']
LAST_NAMES: List[str] = ['L.', 'K.', 'R.', 'M.', 'S.', 'H.', 'P.', 'C.', 'B.', 'T.', 'N.']

def softmax(xs: List[float]) -> List[float]:
    m = max(xs)
    exps = [math.exp(x - m) for x in xs]
    s = sum(exps)
    return [e / s for e in exps]

# Create base logits for tiers using role seniority, local affluence, and age
def tier_logits_from_context(role_band: str, loc_multiplier: float, age: int) -> List[float]:
    band_logit = {
        'exec':   [-3.0, -1.5,  0.8,  1.6],
        'mgr':    [-2.5, -0.8,  0.9,  0.6],
        'pro':    [-2.2, -0.4,  0.7,  0.3],
        'public': [-1.2,  0.8,  0.1, -1.6],
        'smb':    [-2.0, -0.2,  0.6,  0.4],
    }
    base = band_logit.get(role_band, [-2.0, -0.2, 0.4, 0.1])

    loc_adj = [0.0, 0.10 * (loc_multiplier - 1.0), 0.25 * (loc_multiplier - 1.0), 0.35 * (loc_multiplier - 1.0)]
    age_norm = max(0.0, min((age - 30) / 30.0, 1.0))
    age_adj = [-0.2 * age_norm, -0.05 * age_norm, 0.10 * age_norm, 0.18 * age_norm]
    noise = [random.uniform(-0.2, 0.2) for _ in range(4)]
    return [b + l + a + n for b, l, a, n in zip(base, loc_adj, age_adj, noise)]

def random_location() -> Tuple[str, float]:
    bucket = random.choices(['affluent', 'mid', 'low'], weights=[0.35, 0.45, 0.20], k=1)[0]
    if bucket == 'affluent':
        return random.choice(AFFLUENT_LOCS)
    if bucket == 'low':
        return random.choice(LOW_LOCS)
    return random.choice(MID_LOCS)

def random_role() -> Tuple[str, str, str]:
    title, band, employers = random.choice(ROLES)
    employer = random.choice(employers)
    return title, band, employer

def random_degree() -> str:
    return random.choice(DEGREES)

def random_name() -> str:
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

def generate_random_donor() -> Donor:
    age = random.randint(28, 72)
    degree = random_degree()
    location, loc_mult = random_location()
    role, band, employer = random_role()
    logits = tier_logits_from_context(band, loc_mult, age)
    probs = softmax(logits)
    scores = {t: round(p, 2) for t, p in zip(TIERS, probs)}
    return Donor(
        name=random_name(),
        age=age,
        degree=degree,
        location=location,
        role=role,
        employer=employer,
        scores=scores,
    )

def top_tier(scores: Dict[str, float]) -> str:
    return max(scores, key=scores.get)

# --------------------------
# Session state
# --------------------------
if 'donor' not in st.session_state:
    st.session_state.donor = generate_random_donor()
if 'total' not in st.session_state:
    st.session_state.total = 0
if 'correct' not in st.session_state:
    st.session_state.correct = 0
if 'streak' not in st.session_state:
    st.session_state.streak = 0

# --------------------------
# UI
# --------------------------
st.title('🔎 GivingLens — Donor Capacity Trainer')
st.caption('Practice interpreting donor profiles and model probabilities using the GivingLens training tool. Click “New Donor” for a randomized profile.')

with st.sidebar:
    st.header('Game Controls')
    if st.button('🔄 New Donor / Restart Round'):
        st.session_state.donor = generate_random_donor()
    if st.button('🧹 Reset Scoreboard'):
        st.session_state.total = 0
        st.session_state.correct = 0
        st.session_state.streak = 0
        st.session_state.donor = generate_random_donor()

    st.markdown('---')
    st.subheader('Scoreboard')
    st.metric('Correct', st.session_state.correct)
    st.metric('Attempts', st.session_state.total)
    st.metric('Streak', st.session_state.streak)

donor = st.session_state.donor

st.subheader('Donor Profile')
col1, col2 = st.columns(2)
with col1:
    st.write(f"**Name:** {donor.name}")
    st.write(f"**Age:** {donor.age}")
    st.write(f"**Degree:** {donor.degree}")
with col2:
    st.write(f"**Location:** {donor.location}")
    st.write(f"**Role:** {donor.role} @ {donor.employer}")

with st.expander('🔍 Model Probabilities (four independent wealth tiers)', expanded=True):
    st.write(
        f"<25k: **{donor.scores['<25k']:.2f}**  \n"
        f"25k–100k: **{donor.scores['25k–100k']:.2f}**  \n"
        f"100k–500k: **{donor.scores['100k–500k']:.2f}**  \n"
        f"500k+: **{donor.scores['500k+']:.2f}**",
        unsafe_allow_html=True,
    )
    st.caption('Tip: Four independent probabilities — near-boundary donors can score high in adjacent tiers.')

st.markdown('### Your Classification')
guess = st.radio('Which tier fits best?', TIERS, horizontal=True, index=2)

left, right = st.columns(2)
with left:
    if st.button('✅ Check / Reveal'):
        st.session_state.total += 1
        answer = top_tier(donor.scores)
        if guess == answer:
            st.session_state.correct += 1
            st.session_state.streak += 1
            st.success(f'Correct! The model suggests **{answer}**.')
        else:
            st.session_state.streak = 0
            st.error(f'Not quite. The model suggests **{answer}**.')
with right:
    if st.button('➡️ Next Donor'):
        st.session_state.donor = generate_random_donor()

# Teaching rationale text
st.markdown('#### Why might this be the answer?')
affluent_names = [n for n, _ in AFFLUENT_LOCS]
mid_names = [n for n, _ in MID_LOCS]
if donor.location in affluent_names:
    st.write('• Affluent location (higher home values & incomes) pushes probabilities upward in higher tiers.')
elif donor.location in mid_names:
    st.write('• Moderate-cost location suggests balanced probabilities.')
else:
    st.write('• Lower-cost location leans away from ultra-high tiers.')
role_band_lookup = {title: band for title, band, _ in ROLES}
band = role_band_lookup.get(donor.role, 'pro')
if band == 'exec':
    st.write('• Executive role suggests strong earning power → higher 100k–500k / 500k+ probabilities.')
elif band == 'mgr':
    st.write('• Director/manager role indicates solid earnings → mid/high tiers.')
elif band == 'pro':
    st.write('• Professional role with competitive earnings → mid/high mix depending on location.')
elif band == 'public':
    st.write('• Public-sector role tends to concentrate probabilities in <25k / 25k–100k / lower mid tiers.')
elif band == 'smb':
    st.write('• Small business owners can vary widely → sometimes high tiers if combined with affluent location.')
if donor.age >= 55:
    st.write('• Age indicates longer wealth accumulation window, slightly boosting upper tiers.')
elif donor.age <= 32:
    st.write('• Early-career stage — lower accumulated wealth, more weight on lower tiers.')
else:
    st.write('• Mid-career stage — balanced accumulation profile.')

st.markdown('---')
st.caption('GivingLens prototype for UIF toolkit: four probabilities per donor (<25k, 25k–100k, 100k–500k, 500k+). Use judgment for near-boundary cases.')
