import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="SRH IPL 2026 Dashboard",
    page_icon="🧡",
    layout="wide"
)

st.markdown("""
<style>
    .stApp { background-color: #0d0f12; color: #e8e6e0; }
    .block-container { padding-top: 1.5rem; }
    section[data-testid="stSidebar"] { background-color: #161a1f; }
    .metric-card {
        background: #161a1f;
        border: 1px solid rgba(255,140,0,0.2);
        border-radius: 8px;
        padding: 1.25rem;
        text-align: center;
    }
    .metric-num { font-size: 2rem; font-weight: 700; color: #ff8c00; line-height: 1; }
    .metric-label { font-size: 11px; color: #7a7d82; margin-top: 4px; font-family: monospace; letter-spacing: 0.05em; }
    .win-card {
        background: #161a1f;
        border: 1px solid rgba(255,140,0,0.3);
        border-radius: 8px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
    }
    .match-date { font-size: 11px; color: #7a7d82; font-family: monospace; }
    .match-opp { font-size: 1.1rem; font-weight: 600; color: #e8e6e0; margin: 4px 0; }
    .match-venue { font-size: 12px; color: #7a7d82; }
    .win-pct { font-size: 2rem; font-weight: 700; color: #ff8c00; }
    .insight-box {
        background: #161a1f;
        border: 1px solid rgba(255,140,0,0.2);
        border-radius: 8px;
        padding: 1.25rem 1.5rem;
        font-size: 15px;
        color: #b0b3b8;
        line-height: 1.7;
        margin-top: 0.5rem;
    }
    .result-W { color: #4ade80; font-weight: 700; }
    .result-L { color: #f87171; font-weight: 700; }
    .result-NR { color: #7a7d82; font-weight: 700; }
    .stButton button {
        background-color: #ff8c00 !important;
        color: #0d0f12 !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 4px !important;
    }
    h1, h2, h3 { color: #e8e6e0 !important; }
    .srh-header {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin-bottom: 0.5rem;
    }
    .points-table-row {
        background: #161a1f;
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 6px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
</style>
""", unsafe_allow_html=True)

# ── DATA ──────────────────────────────────────────────────────────────────────

SRH_RESULTS_2026 = [
    {"match": 1,  "date": "Mar 28", "opponent": "RCB",  "venue": "Chinnaswamy, Bengaluru", "result": "L", "srh_score": "198/6", "opp_score": "201/4", "margin": "4 wickets"},
    {"match": 6,  "date": "Apr 1",  "opponent": "KKR",  "venue": "Eden Gardens, Kolkata",   "result": "W", "srh_score": "226/9", "opp_score": "161/10","margin": "65 runs"},
    {"match": 10, "date": "Apr 5",  "opponent": "LSG",  "venue": "Rajiv Gandhi, Hyderabad", "result": "W", "srh_score": "214/5", "opp_score": "178/8", "margin": "36 runs"},
    {"match": 17, "date": "Apr 10", "opponent": "PBKS", "venue": "Rajiv Gandhi, Hyderabad", "result": "W", "srh_score": "221/4", "opp_score": "198/7", "margin": "23 runs"},
    {"match": 21, "date": "Apr 13", "opponent": "RR",   "venue": "Rajiv Gandhi, Hyderabad", "result": "W", "srh_score": "209/3", "opp_score": "159/10","margin": "57 runs"},
    {"match": 27, "date": "Apr 18", "opponent": "CSK",  "venue": "MA Chidambaram, Chennai", "result": "L", "srh_score": "187/7", "opp_score": "191/5", "margin": "3 wickets"},
    {"match": 31, "date": "Apr 23", "opponent": "DC",   "venue": "Rajiv Gandhi, Hyderabad", "result": "W", "srh_score": "232/4", "opp_score": "201/8", "margin": "31 runs"},
    {"match": 36, "date": "Apr 28", "opponent": "RR",   "venue": "Sawai Mansingh, Jaipur",  "result": "W", "srh_score": "218/5", "opp_score": "204/9", "margin": "14 runs"},
    {"match": 41, "date": "May 3",  "opponent": "KKR",  "venue": "Rajiv Gandhi, Hyderabad", "result": "L", "srh_score": "165/10","opp_score": "169/4", "margin": "6 wickets"},
    {"match": 45, "date": "May 6",  "opponent": "MI",   "venue": "Wankhede, Mumbai",         "result": "W", "srh_score": "224/5", "opp_score": "198/8", "margin": "26 runs"},
    {"match": 49, "date": "May 6",  "opponent": "PBKS", "venue": "Rajiv Gandhi, Hyderabad", "result": "W", "srh_score": "235/4", "opp_score": "202/7", "margin": "33 runs"},
]

UPCOMING_MATCHES = [
    {"date": "May 14", "opponent": "GT",  "venue": "Narendra Modi, Ahmedabad", "h2h_srh_wins": 6, "h2h_total": 10, "form_opponent": "WWLWW"},
    {"date": "May 18", "opponent": "CSK", "venue": "Rajiv Gandhi, Hyderabad",  "h2h_srh_wins": 9, "h2h_total": 18, "form_opponent": "LWWLW"},
    {"date": "May 22", "opponent": "DC",  "venue": "Arun Jaitley, Delhi",       "h2h_srh_wins": 11,"h2h_total": 20, "form_opponent": "WLLWL"},
]

POINTS_TABLE = [
    {"pos": 1, "team": "RCB", "p": 12, "w": 7, "l": 4, "nr": 1, "pts": 15, "nrr": "+0.812", "status": "qualified"},
    {"pos": 2, "team": "SRH", "p": 11, "w": 7, "l": 3, "nr": 1, "pts": 14, "nrr": "+0.737", "status": "qualified"},
    {"pos": 3, "team": "GT",  "p": 12, "w": 7, "l": 5, "nr": 0, "pts": 14, "nrr": "+0.521", "status": "contender"},
    {"pos": 4, "team": "PBKS","p": 11, "w": 6, "l": 5, "nr": 0, "pts": 13, "nrr": "+0.483", "status": "contender"},
    {"pos": 5, "team": "CSK", "p": 11, "w": 6, "l": 5, "nr": 0, "pts": 12, "nrr": "+0.112", "status": "contender"},
    {"pos": 6, "team": "RR",  "p": 12, "w": 6, "l": 6, "nr": 0, "pts": 12, "nrr": "-0.045", "status": "contender"},
    {"pos": 7, "team": "KKR", "p": 11, "w": 4, "l": 7, "nr": 0, "pts": 9,  "nrr": "-0.231", "status": "slim"},
    {"pos": 8, "team": "DC",  "p": 11, "w": 4, "l": 7, "nr": 0, "pts": 8,  "nrr": "-0.318", "status": "slim"},
    {"pos": 9, "team": "MI",  "p": 12, "w": 3, "l": 9, "nr": 0, "pts": 6,  "nrr": "-0.614", "status": "eliminated"},
    {"pos": 10,"team": "LSG", "p": 12, "w": 3, "l": 9, "nr": 0, "pts": 6,  "nrr": "-0.892", "status": "eliminated"},
]

TOP_BATTERS = [
    {"player": "Heinrich Klaasen", "role": "WK-Batter", "runs": 494, "avg": 54.9, "sr": 178.3, "fifties": 5, "hundreds": 1},
    {"player": "Abhishek Sharma",  "role": "Opener",    "runs": 412, "avg": 41.2, "sr": 192.5, "fifties": 4, "hundreds": 0},
    {"player": "Travis Head",      "role": "Opener",    "runs": 387, "avg": 38.7, "sr": 185.6, "fifties": 3, "hundreds": 0},
    {"player": "Ishan Kishan",     "role": "WK-Batter", "runs": 298, "avg": 33.1, "sr": 162.3, "fifties": 2, "hundreds": 0},
    {"player": "Nitish Kumar Reddy","role": "All-rounder","runs": 241, "avg": 34.4, "sr": 158.6, "fifties": 1, "hundreds": 0},
]

TOP_BOWLERS = [
    {"player": "Eshan Malinga",   "role": "Pacer",    "wickets": 16, "avg": 21.3, "econ": 8.4, "best": "3/24"},
    {"player": "Pat Cummins",     "role": "Pacer (C)","wickets": 14, "avg": 23.7, "econ": 8.9, "best": "3/28"},
    {"player": "Harsh Dubey",     "role": "Spinner",  "wickets": 11, "avg": 28.1, "econ": 7.8, "best": "2/19"},
    {"player": "Liam Livingstone","role": "All-rounder","wickets": 8, "avg": 31.2, "econ": 8.6, "best": "2/22"},
    {"player": "Shivam Mavi",     "role": "Pacer",    "wickets": 7,  "avg": 33.4, "econ": 9.2, "best": "2/31"},
]

# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("## 🧡 Sunrisers Hyderabad — IPL 2026")
st.markdown("<p style='color:#7a7d82; margin-top:-0.5rem; margin-bottom:1.5rem;'>Live dashboard · Season stats · Win predictor · AI match analysis</p>", unsafe_allow_html=True)

TEAM_STATS = {
    "SRH":  {"full": "Sunrisers Hyderabad", "captain": "Pat Cummins", "coach": "Daniel Vettori", "home": "Rajiv Gandhi Stadium, Hyderabad", "form": "WLWWLWWW", "top_batter": "H. Klaasen (494 runs)", "top_bowler": "E. Malinga (16 wkts)", "color": "#ff8c00"},
    "RCB":  {"full": "Royal Challengers Bengaluru", "captain": "Virat Kohli", "coach": "Andy Flower", "home": "Chinnaswamy Stadium, Bengaluru", "form": "WWLWWLW", "top_batter": "V. Kohli (441 runs)", "top_bowler": "Bhuvneshwar Kumar (17 wkts)", "color": "#e63946"},
    "GT":   {"full": "Gujarat Titans", "captain": "Shubman Gill", "coach": "Ashish Nehra", "home": "Narendra Modi Stadium, Ahmedabad", "form": "WWLWLWW", "top_batter": "S. Gill (398 runs)", "top_bowler": "K. Rabada (18 wkts)", "color": "#1d3557"},
    "PBKS": {"full": "Punjab Kings", "captain": "Shreyas Iyer", "coach": "Ricky Ponting", "home": "MIS Intl. Stadium, Mohali", "form": "WLWLWL", "top_batter": "S. Iyer (367 runs)", "top_bowler": "Arshdeep Singh (14 wkts)", "color": "#e63946"},
    "CSK":  {"full": "Chennai Super Kings", "captain": "MS Dhoni", "coach": "Stephen Fleming", "home": "MA Chidambaram Stadium, Chennai", "form": "LWWLWW", "top_batter": "U. Patel (389 runs)", "top_bowler": "A. Kamboj (19 wkts)", "color": "#f4d03f"},
    "RR":   {"full": "Rajasthan Royals", "captain": "Sanju Samson", "coach": "Kumar Sangakkara", "home": "Sawai Mansingh Stadium, Jaipur", "form": "WLLWLW", "top_batter": "S. Samson (334 runs)", "top_bowler": "Rashid Khan (15 wkts)", "color": "#e91e8c"},
    "KKR":  {"full": "Kolkata Knight Riders", "captain": "Ajinkya Rahane", "coach": "Chandrakant Pandit", "home": "Eden Gardens, Kolkata", "form": "LLWLLW", "top_batter": "A. Raghuvanshi (298 runs)", "top_bowler": "Sunil Narine (12 wkts)", "color": "#6a0dad"},
    "DC":   {"full": "Delhi Capitals", "captain": "KL Rahul", "coach": "Sourav Ganguly", "home": "Arun Jaitley Stadium, Delhi", "form": "WLLLWL", "top_batter": "KL Rahul (421 runs)", "top_bowler": "Kuldeep Yadav (13 wkts)", "color": "#1565c0"},
    "MI":   {"full": "Mumbai Indians", "captain": "Hardik Pandya", "coach": "Mark Boucher", "home": "Wankhede Stadium, Mumbai", "form": "LLLWLL", "top_batter": "R. Rickelton (312 runs)", "top_bowler": "J. Bumrah (11 wkts)", "color": "#1565c0"},
    "LSG":  {"full": "Lucknow Super Giants", "captain": "KL Rahul", "coach": "Justin Langer", "home": "Ekana Stadium, Lucknow", "form": "LLLLLW", "top_batter": "M. Agarwal (267 runs)", "top_bowler": "Prince Yadav (16 wkts)", "color": "#00bcd4"},
}

# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("#### 📊 IPL 2026 Points Table")
    st.markdown("<p style='color:#7a7d82; font-size:11px; margin-bottom:8px;'>Click a team to see their stats</p>", unsafe_allow_html=True)

    if "selected_team" not in st.session_state:
        st.session_state.selected_team = None

    for row in POINTS_TABLE:
        color = "#ff8c00" if row["team"] == "SRH" else ("#4ade80" if row["status"] == "qualified" else ("#f87171" if row["status"] == "eliminated" else "#e8e6e0"))
        is_selected = st.session_state.selected_team == row["team"]
        btn_style = f"background: {'rgba(255,140,0,0.15)' if is_selected else '#1e2329'}; border: {'2px solid #ff8c00' if row['team']=='SRH' else '1px solid rgba(255,255,255,0.07)'}; border-radius:6px; padding:6px 10px; margin-bottom:4px; cursor:pointer; width:100%; text-align:left;"

        col_btn, col_pts = st.columns([3, 2])
        with col_btn:
            if st.button(f"{row['pos']}. {row['team']}", key=f"team_{row['team']}"):
                if st.session_state.selected_team == row["team"]:
                    st.session_state.selected_team = None
                else:
                    st.session_state.selected_team = row["team"]
        with col_pts:
            st.markdown(f"<div style='color:{color}; font-size:12px; padding-top:8px; text-align:right;'>{row['pts']}pts {row['nrr']}</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("<p style='color:#7a7d82; font-size:12px;'>🟠 SRH &nbsp; 🟢 Qualified &nbsp; 🔴 Eliminated</p>", unsafe_allow_html=True)

# ── TEAM STATS PANEL ──────────────────────────────────────────────────────────
if st.session_state.selected_team:
    team = st.session_state.selected_team
    info = TEAM_STATS.get(team, {})
    pts_row = next((r for r in POINTS_TABLE if r["team"] == team), {})

    st.markdown(f"### {info.get('full', team)} — IPL 2026 Snapshot")
    tc1, tc2, tc3, tc4 = st.columns(4)
    with tc1:
        st.markdown(f"<div class='metric-card'><div class='metric-num' style='color:{info['color']};'>{pts_row.get('pts', '-')}</div><div class='metric-label'>Points</div></div>", unsafe_allow_html=True)
    with tc2:
        st.markdown(f"<div class='metric-card'><div class='metric-num' style='color:{info['color']};'>{pts_row.get('w', '-')}W {pts_row.get('l', '-')}L</div><div class='metric-label'>Record</div></div>", unsafe_allow_html=True)
    with tc3:
        st.markdown(f"<div class='metric-card'><div class='metric-num' style='color:{info['color']};'>{pts_row.get('nrr', '-')}</div><div class='metric-label'>NRR</div></div>", unsafe_allow_html=True)
    with tc4:
        form_balls = " ".join([
            f"<span style='background:{'#4ade80' if r=='W' else '#f87171'}; color:#0d0f12; padding:3px 8px; border-radius:3px; font-weight:700; font-size:12px;'>{r}</span>"
            for r in info.get("form", "")
        ])
        st.markdown(f"<div class='metric-card'><div style='margin-top:4px;'>{form_balls}</div><div class='metric-label'>Recent Form</div></div>", unsafe_allow_html=True)

    st.markdown(
        f"<div style='background:#161a1f; border:1px solid rgba(255,255,255,0.07); border-radius:8px; padding:1rem 1.5rem; margin:1rem 0;'>"
        f"<div style='display:grid; grid-template-columns:1fr 1fr 1fr; gap:1rem;'>"
        f"<div><div style='font-size:11px; color:#7a7d82; font-family:monospace;'>CAPTAIN</div><div style='color:#e8e6e0; font-weight:600;'>{info.get('captain', '-')}</div></div>"
        f"<div><div style='font-size:11px; color:#7a7d82; font-family:monospace;'>TOP BATTER</div><div style='color:#e8e6e0; font-weight:600;'>{info.get('top_batter', '-')}</div></div>"
        f"<div><div style='font-size:11px; color:#7a7d82; font-family:monospace;'>TOP BOWLER</div><div style='color:#e8e6e0; font-weight:600;'>{info.get('top_bowler', '-')}</div></div>"
        f"</div></div>",
        unsafe_allow_html=True
    )
    st.markdown("---")

# ── METRICS ────────────────────────────────────────────────────────────────────
wins = sum(1 for m in SRH_RESULTS_2026 if m["result"] == "W")
losses = sum(1 for m in SRH_RESULTS_2026 if m["result"] == "L")
nr = sum(1 for m in SRH_RESULTS_2026 if m["result"] == "NR")
total = len(SRH_RESULTS_2026)

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.markdown(f"<div class='metric-card'><div class='metric-num'>2nd</div><div class='metric-label'>Points Table</div></div>", unsafe_allow_html=True)
with c2:
    st.markdown(f"<div class='metric-card'><div class='metric-num'>14</div><div class='metric-label'>Points</div></div>", unsafe_allow_html=True)
with c3:
    st.markdown(f"<div class='metric-card'><div class='metric-num'>{wins}W {losses}L</div><div class='metric-label'>Season Record</div></div>", unsafe_allow_html=True)
with c4:
    st.markdown(f"<div class='metric-card'><div class='metric-num'>+0.737</div><div class='metric-label'>Net Run Rate</div></div>", unsafe_allow_html=True)
with c5:
    st.markdown(f"<div class='metric-card'><div class='metric-num'>494</div><div class='metric-label'>Klaasen Runs 🧡</div></div>", unsafe_allow_html=True)

st.markdown("---")

# ── TABS ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📅 Season Results", "👤 Player Stats", "🔮 Win Predictor", "🤖 AI Match Analysis"])

with tab1:
    st.markdown("#### IPL 2026 Season Results")
    df_results = pd.DataFrame(SRH_RESULTS_2026)

    col_r, col_c = st.columns([2, 1])
    with col_r:
        for _, row in df_results.iterrows():
            result_class = f"result-{row['result']}"
            result_text = "✅ WON" if row['result'] == "W" else ("❌ LOST" if row['result'] == "L" else "🔵 NR")
            st.markdown(
                f"<div style='background:#161a1f; border:1px solid rgba(255,255,255,0.07); border-radius:8px; padding:0.75rem 1rem; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;'>"
                f"<div>"
                f"<div style='font-size:11px; color:#7a7d82; font-family:monospace;'>{row['date']} · Match {row['match']}</div>"
                f"<div style='font-size:1rem; font-weight:600; color:#e8e6e0; margin:2px 0;'>vs {row['opponent']}</div>"
                f"<div style='font-size:11px; color:#7a7d82;'>{row['venue']}</div>"
                f"</div>"
                f"<div style='text-align:right;'>"
                f"<div style='font-size:14px; font-weight:700; color:{'#4ade80' if row['result']=='W' else '#f87171'};'>{result_text}</div>"
                f"<div style='font-size:12px; color:#7a7d82;'>{row['srh_score']} vs {row['opp_score']}</div>"
                f"<div style='font-size:11px; color:#7a7d82;'>by {row['margin']}</div>"
                f"</div>"
                f"</div>",
                unsafe_allow_html=True
            )

    with col_c:
        st.markdown("#### Win/Loss Breakdown")
        fig_pie = go.Figure(data=[go.Pie(
            labels=["Wins", "Losses"],
            values=[wins, losses],
            hole=0.55,
            marker_colors=["#ff8c00", "#f87171"],
            textinfo="label+value"
        )])
        fig_pie.update_layout(paper_bgcolor="#0d0f12", font_color="#e8e6e0", margin=dict(t=10, b=10), showlegend=False)
        st.plotly_chart(fig_pie, use_container_width=True)

        st.markdown("#### Form Guide (Last 5)")
        last5 = [m["result"] for m in SRH_RESULTS_2026[-5:]]
        form_html = " ".join([
            f"<span style='background:{'#4ade80' if r=='W' else '#f87171'}; color:#0d0f12; padding:4px 10px; border-radius:4px; font-weight:700; font-size:14px;'>{r}</span>"
            for r in last5
        ])
        st.markdown(f"<div style='margin-top:0.5rem;'>{form_html}</div>", unsafe_allow_html=True)

with tab2:
    st.markdown("#### Top Batters — IPL 2026")
    df_bat = pd.DataFrame(TOP_BATTERS)
    fig_bat = px.bar(df_bat, x="player", y="runs", color="runs",
                     color_continuous_scale=["#ff6b00", "#ff8c00", "#ffb347"],
                     labels={"runs": "Total Runs", "player": ""})
    fig_bat.update_layout(paper_bgcolor="#0d0f12", plot_bgcolor="#161a1f",
                          font_color="#e8e6e0", coloraxis_showscale=False,
                          margin=dict(t=10, b=10))
    fig_bat.update_xaxes(gridcolor="#1e2329")
    fig_bat.update_yaxes(gridcolor="#1e2329")
    st.plotly_chart(fig_bat, use_container_width=True)

    col_b1, col_b2 = st.columns(2)
    with col_b1:
        st.markdown("**Batting Stats**")
        st.dataframe(df_bat.set_index("player"), use_container_width=True)
    with col_b2:
        st.markdown("**Bowling Stats**")
        df_bowl = pd.DataFrame(TOP_BOWLERS)
        st.dataframe(df_bowl.set_index("player"), use_container_width=True)

with tab3:
    st.markdown("#### 🔮 Remaining Match Win Predictor")
    st.markdown("<p style='color:#7a7d82; font-size:14px;'>Win probability based on head-to-head history, current form, and venue advantage.</p>", unsafe_allow_html=True)

    srh_form = [m["result"] for m in SRH_RESULTS_2026[-5:]]
    srh_form_score = sum(1 for r in srh_form if r == "W") / 5

    for match in UPCOMING_MATCHES:
        h2h_pct = match["h2h_srh_wins"] / match["h2h_total"]
        opp_form_score = sum(1 for r in match["form_opponent"] if r == "W") / 5
        venue_bonus = 0.05 if "Hyderabad" in match["venue"] else 0
        raw = (h2h_pct * 0.4) + (srh_form_score * 0.35) + ((1 - opp_form_score) * 0.2) + venue_bonus
        win_pct = min(max(round(raw * 100), 10), 90)

        color = "#4ade80" if win_pct >= 60 else ("#ff8c00" if win_pct >= 45 else "#f87171")
        label = "Favoured" if win_pct >= 60 else ("Even" if win_pct >= 45 else "Underdog")

        st.markdown(
            f"<div class='win-card'>"
            f"<div style='display:flex; justify-content:space-between; align-items:center;'>"
            f"<div>"
            f"<div class='match-date'>{match['date']}</div>"
            f"<div class='match-opp'>SRH vs {match['opponent']}</div>"
            f"<div class='match-venue'>{match['venue']}</div>"
            f"<div style='font-size:11px; color:#7a7d82; margin-top:6px;'>H2H: SRH {match['h2h_srh_wins']}-{match['h2h_total']-match['h2h_srh_wins']} {match['opponent']} &nbsp;|&nbsp; {match['opponent']} Form: {match['form_opponent']}</div>"
            f"</div>"
            f"<div style='text-align:center;'>"
            f"<div style='font-size:2.5rem; font-weight:700; color:{color};'>{win_pct}%</div>"
            f"<div style='font-size:12px; color:{color}; font-family:monospace;'>{label}</div>"
            f"</div>"
            f"</div>"
            f"</div>",
            unsafe_allow_html=True
        )

with tab4:
    st.markdown("#### 🤖 AI Match Analysis")
    st.markdown("<p style='color:#7a7d82; font-size:14px;'>Select a upcoming match and Claude will generate a pre-match analysis.</p>", unsafe_allow_html=True)

    match_options = [f"SRH vs {m['opponent']} — {m['date']} ({m['venue']})" for m in UPCOMING_MATCHES]
    selected_match = st.selectbox("Select Match", match_options)
    match_idx = match_options.index(selected_match)
    match_data = UPCOMING_MATCHES[match_idx]

    if st.button("Generate Match Analysis →"):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            st.error("API key not found. Check your .env file.")
            st.stop()

        prompt = f"""You are a cricket analyst specializing in IPL. Generate a sharp pre-match analysis for:

SRH vs {match_data['opponent']}
Date: {match_data['date']}
Venue: {match_data['venue']}

SRH 2026 Season: 7 wins, 3 losses, 14 points, 2nd on table, NRR +0.737
SRH Key Players: Heinrich Klaasen (494 runs, Orange Cap), Abhishek Sharma (412 runs), Travis Head (387 runs), Pat Cummins (captain, 14 wickets), Eshan Malinga (16 wickets)
SRH Last 5: {' '.join([m['result'] for m in SRH_RESULTS_2026[-5:]])}

H2H: SRH {match_data['h2h_srh_wins']}-{match_data['h2h_total']-match_data['h2h_srh_wins']} {match_data['opponent']} all time
{match_data['opponent']} recent form: {match_data['form_opponent']}

Write a 200-word analysis covering:
1. Key matchup to watch
2. SRH's biggest threat from the opponent
3. What SRH need to do to win
4. Your predicted winner and margin

Write like a confident ESPN analyst, not a chatbot. Be specific about players."""

        with st.spinner("Claude is analyzing the matchup..."):
            client = anthropic.Anthropic(api_key=api_key)
            response = client.messages.create(
                model="claude-sonnet-4-5",
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}]
            )
            analysis = response.content[0].text

        st.markdown(f"<div class='insight-box'>{analysis}</div>", unsafe_allow_html=True)
