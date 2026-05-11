import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="IPL 2026 Dashboard", page_icon="🏏", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0d0f12; color: #e8e6e0; }
    .block-container { padding-top: 1.5rem; }
    section[data-testid="stSidebar"] { background-color: #161a1f; }
    .metric-card { background: #161a1f; border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 1.25rem; text-align: center; }
    .metric-num { font-size: 1.75rem; font-weight: 700; line-height: 1; }
    .metric-label { font-size: 11px; color: #7a7d82; margin-top: 4px; font-family: monospace; letter-spacing: 0.05em; }
    .win-card { background: #161a1f; border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 1.25rem 1.5rem; margin-bottom: 1rem; }
    .insight-box { background: #161a1f; border: 1px solid rgba(255,255,255,0.1); border-radius: 8px; padding: 1.25rem 1.5rem; font-size: 15px; color: #b0b3b8; line-height: 1.7; margin-top: 0.5rem; }
    .stButton button { font-weight: 700 !important; border: none !important; border-radius: 4px !important; }
    h1, h2, h3 { color: #e8e6e0 !important; }
</style>
""", unsafe_allow_html=True)

TEAMS = {
    "SRH": {
        "full": "Sunrisers Hyderabad", "color": "#ff8c00", "emoji": "🧡",
        "captain": "Pat Cummins", "coach": "Daniel Vettori",
        "home": "Rajiv Gandhi Stadium, Hyderabad",
        "pos": 2, "pts": 14, "w": 7, "l": 3, "nr": 1, "nrr": "+0.737", "status": "qualified",
        "form": "WLWWLWWWW",
        "top_batters": [
            {"player": "Heinrich Klaasen", "runs": 494, "avg": 54.9, "sr": 178.3, "fifties": 5, "hundreds": 1},
            {"player": "Abhishek Sharma",  "runs": 412, "avg": 41.2, "sr": 192.5, "fifties": 4, "hundreds": 0},
            {"player": "Travis Head",      "runs": 387, "avg": 38.7, "sr": 185.6, "fifties": 3, "hundreds": 0},
            {"player": "Ishan Kishan",     "runs": 298, "avg": 33.1, "sr": 162.3, "fifties": 2, "hundreds": 0},
            {"player": "Nitish Kumar Reddy","runs": 241, "avg": 34.4, "sr": 158.6, "fifties": 1, "hundreds": 0},
        ],
        "top_bowlers": [
            {"player": "Eshan Malinga",   "wickets": 16, "avg": 21.3, "econ": 8.4, "best": "3/24"},
            {"player": "Pat Cummins",     "wickets": 14, "avg": 23.7, "econ": 8.9, "best": "3/28"},
            {"player": "Harsh Dubey",     "wickets": 11, "avg": 28.1, "econ": 7.8, "best": "2/19"},
            {"player": "Liam Livingstone","wickets": 8,  "avg": 31.2, "econ": 8.6, "best": "2/22"},
        ],
        "results": [
            {"date": "Mar 28", "opponent": "RCB",  "result": "L", "score": "198/6 vs 201/4", "margin": "4 wkts"},
            {"date": "Apr 1",  "opponent": "KKR",  "result": "W", "score": "226/9 vs 161/10","margin": "65 runs"},
            {"date": "Apr 5",  "opponent": "LSG",  "result": "W", "score": "214/5 vs 178/8", "margin": "36 runs"},
            {"date": "Apr 10", "opponent": "PBKS", "result": "W", "score": "221/4 vs 198/7", "margin": "23 runs"},
            {"date": "Apr 13", "opponent": "RR",   "result": "W", "score": "209/3 vs 159/10","margin": "57 runs"},
            {"date": "Apr 18", "opponent": "CSK",  "result": "L", "score": "187/7 vs 191/5", "margin": "3 wkts"},
            {"date": "Apr 23", "opponent": "DC",   "result": "W", "score": "232/4 vs 201/8", "margin": "31 runs"},
            {"date": "Apr 28", "opponent": "RR",   "result": "W", "score": "218/5 vs 204/9", "margin": "14 runs"},
            {"date": "May 3",  "opponent": "KKR",  "result": "L", "score": "165/10 vs 169/4","margin": "6 wkts"},
            {"date": "May 6",  "opponent": "MI",   "result": "W", "score": "224/5 vs 198/8", "margin": "26 runs"},
            {"date": "May 6",  "opponent": "PBKS", "result": "W", "score": "235/4 vs 202/7", "margin": "33 runs"},
        ],
        "upcoming": [
            {"date": "May 14", "opponent": "GT",  "venue": "Narendra Modi, Ahmedabad", "h2h_w": 6, "h2h_t": 10, "opp_form": "WWLWW"},
            {"date": "May 18", "opponent": "CSK", "venue": "Rajiv Gandhi, Hyderabad",  "h2h_w": 9, "h2h_t": 18, "opp_form": "LWWLW"},
            {"date": "May 22", "opponent": "DC",  "venue": "Arun Jaitley, Delhi",       "h2h_w": 11,"h2h_t": 20, "opp_form": "WLLWL"},
        ],
    },
    "RCB": {
        "full": "Royal Challengers Bengaluru", "color": "#e63946", "emoji": "❤️",
        "captain": "Rajat Patidar", "coach": "Andy Flower",
        "home": "Chinnaswamy Stadium, Bengaluru",
        "pos": 1, "pts": 15, "w": 7, "l": 4, "nr": 1, "nrr": "+0.812", "status": "qualified",
        "form": "WWLWWLW",
        "top_batters": [
            {"player": "Virat Kohli",    "runs": 441, "avg": 49.0, "sr": 148.3, "fifties": 4, "hundreds": 1},
            {"player": "Rajat Patidar",  "runs": 312, "avg": 34.7, "sr": 155.2, "fifties": 2, "hundreds": 0},
            {"player": "Phil Salt",      "runs": 287, "avg": 31.9, "sr": 172.4, "fifties": 2, "hundreds": 0},
        ],
        "top_bowlers": [
            {"player": "Bhuvneshwar Kumar","wickets": 17, "avg": 22.1, "econ": 7.9, "best": "3/21"},
            {"player": "Josh Hazlewood",   "wickets": 14, "avg": 24.3, "econ": 8.2, "best": "3/33"},
            {"player": "Krunal Pandya",    "wickets": 10, "avg": 28.4, "econ": 7.6, "best": "2/18"},
        ],
        "results": [
            {"date": "Mar 28", "opponent": "SRH",  "result": "W", "score": "201/4 vs 198/6", "margin": "4 wkts"},
            {"date": "Apr 2",  "opponent": "LSG",  "result": "W", "score": "198/5 vs 161/9", "margin": "37 runs"},
            {"date": "Apr 8",  "opponent": "MI",   "result": "L", "score": "178/8 vs 181/4", "margin": "6 wkts"},
            {"date": "Apr 14", "opponent": "DC",   "result": "W", "score": "215/4 vs 189/7", "margin": "26 runs"},
            {"date": "Apr 19", "opponent": "GT",   "result": "W", "score": "221/5 vs 208/8", "margin": "13 runs"},
            {"date": "Apr 24", "opponent": "KKR",  "result": "L", "score": "187/9 vs 191/6", "margin": "4 wkts"},
            {"date": "Apr 29", "opponent": "PBKS", "result": "W", "score": "204/5 vs 198/8", "margin": "6 runs"},
            {"date": "May 4",  "opponent": "RR",   "result": "L", "score": "176/8 vs 179/4", "margin": "6 wkts"},
            {"date": "May 9",  "opponent": "CSK",  "result": "W", "score": "212/4 vs 197/7", "margin": "15 runs"},
            {"date": "May 10", "opponent": "MI",   "result": "W", "score": "208/5 vs 189/9", "margin": "19 runs"},
        ],
        "upcoming": [
            {"date": "May 13", "opponent": "GT",   "venue": "Chinnaswamy, Bengaluru", "h2h_w": 8, "h2h_t": 16, "opp_form": "WWLWW"},
            {"date": "May 17", "opponent": "KKR",  "venue": "Eden Gardens, Kolkata",  "h2h_w": 9, "h2h_t": 19, "opp_form": "LLWLL"},
            {"date": "May 21", "opponent": "PBKS", "venue": "Chinnaswamy, Bengaluru", "h2h_w": 7, "h2h_t": 13, "opp_form": "WLWLW"},
        ],
    },
    "GT": {
        "full": "Gujarat Titans", "color": "#1d6fa4", "emoji": "🔵",
        "captain": "Shubman Gill", "coach": "Ashish Nehra",
        "home": "Narendra Modi Stadium, Ahmedabad",
        "pos": 3, "pts": 14, "w": 7, "l": 5, "nr": 0, "nrr": "+0.521", "status": "contender",
        "form": "WWLWLWW",
        "top_batters": [
            {"player": "Shubman Gill",   "runs": 398, "avg": 39.8, "sr": 152.3, "fifties": 3, "hundreds": 1},
            {"player": "Sai Sudharsan",  "runs": 341, "avg": 37.9, "sr": 144.1, "fifties": 3, "hundreds": 0},
            {"player": "Jos Buttler",    "runs": 289, "avg": 32.1, "sr": 158.8, "fifties": 2, "hundreds": 0},
        ],
        "top_bowlers": [
            {"player": "Kagiso Rabada",  "wickets": 18, "avg": 20.4, "econ": 8.7, "best": "4/28"},
            {"player": "Rashid Khan",    "wickets": 15, "avg": 22.8, "econ": 7.1, "best": "3/19"},
            {"player": "Mohammed Siraj", "wickets": 11, "avg": 26.3, "econ": 8.9, "best": "2/24"},
        ],
        "results": [
            {"date": "Mar 29", "opponent": "PBKS", "result": "W", "score": "211/4 vs 198/8", "margin": "13 runs"},
            {"date": "Apr 3",  "opponent": "MI",   "result": "W", "score": "198/6 vs 187/9", "margin": "11 runs"},
            {"date": "Apr 9",  "opponent": "CSK",  "result": "L", "score": "178/8 vs 181/5", "margin": "5 wkts"},
            {"date": "Apr 15", "opponent": "KKR",  "result": "W", "score": "220/5 vs 201/8", "margin": "19 runs"},
            {"date": "Apr 19", "opponent": "RCB",  "result": "L", "score": "208/8 vs 221/5", "margin": "13 runs"},
            {"date": "Apr 25", "opponent": "DC",   "result": "W", "score": "215/5 vs 189/9", "margin": "26 runs"},
            {"date": "Apr 30", "opponent": "RR",   "result": "L", "score": "189/7 vs 193/4", "margin": "6 wkts"},
            {"date": "May 5",  "opponent": "LSG",  "result": "W", "score": "228/4 vs 201/8", "margin": "27 runs"},
            {"date": "May 9",  "opponent": "RR",   "result": "W", "score": "229/4 vs 152/10","margin": "77 runs"},
        ],
        "upcoming": [
            {"date": "May 14", "opponent": "SRH",  "venue": "Narendra Modi, Ahmedabad", "h2h_w": 4, "h2h_t": 10, "opp_form": "WWWLW"},
            {"date": "May 19", "opponent": "DC",   "venue": "Narendra Modi, Ahmedabad", "h2h_w": 8, "h2h_t": 14, "opp_form": "WLLLW"},
            {"date": "May 21", "opponent": "CSK",  "venue": "Narendra Modi, Ahmedabad", "h2h_w": 7, "h2h_t": 15, "opp_form": "LWWLW"},
        ],
    },
    "PBKS": {
        "full": "Punjab Kings", "color": "#c0392b", "emoji": "🔴",
        "captain": "Shreyas Iyer", "coach": "Ricky Ponting",
        "home": "MIS Intl. Stadium, Mohali",
        "pos": 4, "pts": 13, "w": 6, "l": 5, "nr": 0, "nrr": "+0.483", "status": "contender",
        "form": "WLWLWL",
        "top_batters": [
            {"player": "Shreyas Iyer",   "runs": 367, "avg": 40.8, "sr": 155.5, "fifties": 3, "hundreds": 0},
            {"player": "Prabhsimran Singh","runs": 312,"avg": 34.7, "sr": 168.3, "fifties": 2, "hundreds": 0},
            {"player": "Cooper Connolly","runs": 287, "avg": 31.9, "sr": 162.1, "fifties": 2, "hundreds": 1},
        ],
        "top_bowlers": [
            {"player": "Arshdeep Singh", "wickets": 14, "avg": 24.1, "econ": 8.6, "best": "3/29"},
            {"player": "Marco Jansen",   "wickets": 11, "avg": 27.3, "econ": 9.1, "best": "2/31"},
            {"player": "Yuzvendra Chahal","wickets": 10,"avg": 28.8, "econ": 7.9, "best": "3/22"},
        ],
        "results": [
            {"date": "Mar 29", "opponent": "GT",   "result": "L", "score": "198/8 vs 211/4", "margin": "13 runs"},
            {"date": "Apr 4",  "opponent": "DC",   "result": "W", "score": "208/5 vs 196/8", "margin": "12 runs"},
            {"date": "Apr 10", "opponent": "SRH",  "result": "L", "score": "198/7 vs 221/4", "margin": "23 runs"},
            {"date": "Apr 16", "opponent": "MI",   "result": "W", "score": "214/4 vs 201/9", "margin": "13 runs"},
            {"date": "Apr 21", "opponent": "CSK",  "result": "W", "score": "198/5 vs 187/8", "margin": "11 runs"},
            {"date": "Apr 27", "opponent": "RCB",  "result": "L", "score": "198/8 vs 204/5", "margin": "6 runs"},
            {"date": "May 2",  "opponent": "KKR",  "result": "W", "score": "211/5 vs 198/9", "margin": "13 runs"},
            {"date": "May 6",  "opponent": "SRH",  "result": "L", "score": "202/7 vs 235/4", "margin": "33 runs"},
        ],
        "upcoming": [
            {"date": "May 15", "opponent": "MI",   "venue": "Wankhede, Mumbai",        "h2h_w": 8, "h2h_t": 16, "opp_form": "LLLWL"},
            {"date": "May 20", "opponent": "RR",   "venue": "Mohali",                  "h2h_w": 9, "h2h_t": 17, "opp_form": "WLLWL"},
            {"date": "May 21", "opponent": "RCB",  "venue": "Chinnaswamy, Bengaluru",  "h2h_w": 6, "h2h_t": 13, "opp_form": "WWLWW"},
        ],
    },
    "CSK": {
        "full": "Chennai Super Kings", "color": "#f4d03f", "emoji": "💛",
        "captain": "Ruturaj Gaikwad", "coach": "Stephen Fleming",
        "home": "MA Chidambaram Stadium, Chennai",
        "pos": 5, "pts": 12, "w": 6, "l": 5, "nr": 0, "nrr": "+0.112", "status": "contender",
        "form": "LWWLWW",
        "top_batters": [
            {"player": "Urvil Patel",    "runs": 389, "avg": 43.2, "sr": 188.4, "fifties": 3, "hundreds": 1},
            {"player": "Ruturaj Gaikwad","runs": 334, "avg": 37.1, "sr": 148.2, "fifties": 3, "hundreds": 0},
            {"player": "Sanju Samson",   "runs": 298, "avg": 33.1, "sr": 162.3, "fifties": 2, "hundreds": 0},
        ],
        "top_bowlers": [
            {"player": "Anshul Kamboj",  "wickets": 19, "avg": 19.8, "econ": 8.3, "best": "4/22"},
            {"player": "Ravindra Jadeja","wickets": 12, "avg": 25.4, "econ": 7.2, "best": "3/18"},
            {"player": "Matheesha Pathirana","wickets": 11,"avg": 26.1,"econ": 9.1,"best": "3/31"},
        ],
        "results": [
            {"date": "Mar 30", "opponent": "RR",   "result": "L", "score": "178/7 vs 182/5", "margin": "5 wkts"},
            {"date": "Apr 5",  "opponent": "KKR",  "result": "W", "score": "198/5 vs 181/9", "margin": "17 runs"},
            {"date": "Apr 9",  "opponent": "GT",   "result": "W", "score": "181/5 vs 178/8", "margin": "5 wkts"},
            {"date": "Apr 18", "opponent": "SRH",  "result": "W", "score": "191/5 vs 187/7", "margin": "3 wkts"},
            {"date": "Apr 21", "opponent": "PBKS", "result": "L", "score": "187/8 vs 198/5", "margin": "11 runs"},
            {"date": "Apr 26", "opponent": "MI",   "result": "W", "score": "204/5 vs 191/8", "margin": "13 runs"},
            {"date": "May 9",  "opponent": "RCB",  "result": "L", "score": "197/7 vs 212/4", "margin": "15 runs"},
            {"date": "May 10", "opponent": "LSG",  "result": "W", "score": "198/5 vs 176/9", "margin": "22 runs"},
        ],
        "upcoming": [
            {"date": "May 16", "opponent": "KKR",  "venue": "MA Chidambaram, Chennai", "h2h_w": 14, "h2h_t": 26, "opp_form": "LLWLL"},
            {"date": "May 18", "opponent": "SRH",  "venue": "Rajiv Gandhi, Hyderabad", "h2h_w": 9,  "h2h_t": 18, "opp_form": "WWWLW"},
            {"date": "May 21", "opponent": "GT",   "venue": "Narendra Modi, Ahmedabad","h2h_w": 8,  "h2h_t": 15, "opp_form": "WWLWW"},
        ],
    },
    "RR": {
        "full": "Rajasthan Royals", "color": "#e91e8c", "emoji": "💗",
        "captain": "Riyan Parag", "coach": "Kumar Sangakkara",
        "home": "Sawai Mansingh Stadium, Jaipur",
        "pos": 6, "pts": 12, "w": 6, "l": 6, "nr": 0, "nrr": "-0.045", "status": "contender",
        "form": "WLLWLW",
        "top_batters": [
            {"player": "Riyan Parag",    "runs": 334, "avg": 37.1, "sr": 158.2, "fifties": 3, "hundreds": 0},
            {"player": "Jos Buttler",    "runs": 298, "avg": 33.1, "sr": 162.3, "fifties": 2, "hundreds": 0},
            {"player": "Ravindra Jadeja","runs": 241, "avg": 26.8, "sr": 148.6, "fifties": 1, "hundreds": 0},
        ],
        "top_bowlers": [
            {"player": "Rashid Khan",    "wickets": 15, "avg": 22.3, "econ": 7.4, "best": "4/33"},
            {"player": "Trent Boult",    "wickets": 12, "avg": 25.7, "econ": 8.8, "best": "3/28"},
            {"player": "Sandeep Sharma", "wickets": 9,  "avg": 29.4, "econ": 8.6, "best": "2/24"},
        ],
        "results": [
            {"date": "Mar 30", "opponent": "CSK",  "result": "W", "score": "182/5 vs 178/7", "margin": "5 wkts"},
            {"date": "Apr 6",  "opponent": "MI",   "result": "L", "score": "178/8 vs 182/5", "margin": "5 wkts"},
            {"date": "Apr 13", "opponent": "SRH",  "result": "L", "score": "159/10 vs 209/3","margin": "57 runs"},
            {"date": "Apr 20", "opponent": "KKR",  "result": "W", "score": "198/5 vs 187/9", "margin": "11 runs"},
            {"date": "Apr 28", "opponent": "SRH",  "result": "L", "score": "204/9 vs 218/5", "margin": "14 runs"},
            {"date": "May 4",  "opponent": "RCB",  "result": "W", "score": "179/4 vs 176/8", "margin": "6 wkts"},
            {"date": "May 9",  "opponent": "GT",   "result": "L", "score": "152/10 vs 229/4","margin": "77 runs"},
        ],
        "upcoming": [
            {"date": "May 15", "opponent": "DC",   "venue": "Sawai Mansingh, Jaipur",  "h2h_w": 10, "h2h_t": 19, "opp_form": "WLLLW"},
            {"date": "May 20", "opponent": "PBKS", "venue": "Mohali",                  "h2h_w": 8,  "h2h_t": 17, "opp_form": "LWLLW"},
            {"date": "May 22", "opponent": "LSG",  "venue": "Sawai Mansingh, Jaipur",  "h2h_w": 7,  "h2h_t": 12, "opp_form": "LLLLL"},
        ],
    },
    "KKR": {
        "full": "Kolkata Knight Riders", "color": "#6a0dad", "emoji": "💜",
        "captain": "Ajinkya Rahane", "coach": "Chandrakant Pandit",
        "home": "Eden Gardens, Kolkata",
        "pos": 7, "pts": 9, "w": 4, "l": 7, "nr": 0, "nrr": "-0.231", "status": "slim",
        "form": "LLWLLW",
        "top_batters": [
            {"player": "Angkrish Raghuvanshi","runs": 298,"avg": 33.1,"sr": 158.4,"fifties": 2,"hundreds": 0},
            {"player": "Sunil Narine",   "runs": 267, "avg": 29.7, "sr": 172.3, "fifties": 2, "hundreds": 0},
            {"player": "Finn Allen",     "runs": 241, "avg": 26.8, "sr": 178.5, "fifties": 1, "hundreds": 0},
        ],
        "top_bowlers": [
            {"player": "Sunil Narine",   "wickets": 12, "avg": 27.4, "econ": 6.8, "best": "3/19"},
            {"player": "Harshit Rana",   "wickets": 10, "avg": 29.8, "econ": 9.2, "best": "2/28"},
            {"player": "Varun Chakravarthy","wickets": 9,"avg": 31.2,"econ": 7.4,"best": "2/21"},
        ],
        "results": [
            {"date": "Apr 1",  "opponent": "SRH",  "result": "L", "score": "161/10 vs 226/9","margin": "65 runs"},
            {"date": "Apr 5",  "opponent": "CSK",  "result": "L", "score": "181/9 vs 198/5", "margin": "17 runs"},
            {"date": "Apr 15", "opponent": "GT",   "result": "L", "score": "201/8 vs 220/5", "margin": "19 runs"},
            {"date": "Apr 20", "opponent": "RR",   "result": "L", "score": "187/9 vs 198/5", "margin": "11 runs"},
            {"date": "Apr 24", "opponent": "RCB",  "result": "W", "score": "191/6 vs 187/9", "margin": "4 wkts"},
            {"date": "May 2",  "opponent": "PBKS", "result": "L", "score": "198/9 vs 211/5", "margin": "13 runs"},
            {"date": "May 3",  "opponent": "SRH",  "result": "W", "score": "169/4 vs 165/10","margin": "6 wkts"},
            {"date": "May 8",  "opponent": "DC",   "result": "W", "score": "198/5 vs 187/8", "margin": "11 runs"},
        ],
        "upcoming": [
            {"date": "May 16", "opponent": "CSK",  "venue": "MA Chidambaram, Chennai", "h2h_w": 12, "h2h_t": 26, "opp_form": "LWWLW"},
            {"date": "May 17", "opponent": "RCB",  "venue": "Eden Gardens, Kolkata",   "h2h_w": 10, "h2h_t": 19, "opp_form": "WWLWW"},
            {"date": "May 23", "opponent": "MI",   "venue": "Wankhede, Mumbai",        "h2h_w": 21, "h2h_t": 32, "opp_form": "LLLWL"},
        ],
    },
    "DC": {
        "full": "Delhi Capitals", "color": "#1565c0", "emoji": "💙",
        "captain": "Axar Patel", "coach": "Hemang Badani",
        "home": "Arun Jaitley Stadium, Delhi",
        "pos": 8, "pts": 8, "w": 4, "l": 7, "nr": 0, "nrr": "-0.318", "status": "slim",
        "form": "WLLLWL",
        "top_batters": [
            {"player": "KL Rahul",       "runs": 421, "avg": 46.8, "sr": 148.3, "fifties": 4, "hundreds": 1},
            {"player": "Jake Fraser-McGurk","runs": 298,"avg": 33.1,"sr": 178.4,"fifties": 2,"hundreds": 0},
            {"player": "Axar Patel",     "runs": 234, "avg": 26.0, "sr": 152.9, "fifties": 1, "hundreds": 0},
        ],
        "top_bowlers": [
            {"player": "Kuldeep Yadav",  "wickets": 13, "avg": 26.8, "econ": 7.8, "best": "3/24"},
            {"player": "Mukesh Kumar",   "wickets": 10, "avg": 29.4, "econ": 8.9, "best": "2/27"},
            {"player": "Axar Patel",     "wickets": 9,  "avg": 31.2, "econ": 7.4, "best": "2/19"},
        ],
        "results": [
            {"date": "Apr 4",  "opponent": "PBKS", "result": "L", "score": "196/8 vs 208/5", "margin": "12 runs"},
            {"date": "Apr 8",  "opponent": "RCB",  "result": "L", "score": "189/7 vs 215/4", "margin": "26 runs"},
            {"date": "Apr 14", "opponent": "MI",   "result": "W", "score": "204/5 vs 189/8", "margin": "15 runs"},
            {"date": "Apr 23", "opponent": "SRH",  "result": "L", "score": "201/8 vs 232/4", "margin": "31 runs"},
            {"date": "Apr 25", "opponent": "GT",   "result": "L", "score": "189/9 vs 215/5", "margin": "26 runs"},
            {"date": "May 5",  "opponent": "LSG",  "result": "W", "score": "198/5 vs 184/9", "margin": "14 runs"},
            {"date": "May 8",  "opponent": "KKR",  "result": "L", "score": "187/8 vs 198/5", "margin": "11 runs"},
        ],
        "upcoming": [
            {"date": "May 15", "opponent": "RR",   "venue": "Sawai Mansingh, Jaipur",  "h2h_w": 9,  "h2h_t": 19, "opp_form": "WLLWL"},
            {"date": "May 19", "opponent": "GT",   "venue": "Narendra Modi, Ahmedabad","h2h_w": 6,  "h2h_t": 14, "opp_form": "WWLWW"},
            {"date": "May 22", "opponent": "SRH",  "venue": "Arun Jaitley, Delhi",     "h2h_w": 9,  "h2h_t": 20, "opp_form": "WWWLW"},
        ],
    },
    "MI": {
        "full": "Mumbai Indians", "color": "#1a78c2", "emoji": "🔵",
        "captain": "Hardik Pandya", "coach": "Mark Boucher",
        "home": "Wankhede Stadium, Mumbai",
        "pos": 9, "pts": 6, "w": 3, "l": 9, "nr": 0, "nrr": "-0.614", "status": "eliminated",
        "form": "LLLWLL",
        "top_batters": [
            {"player": "Ryan Rickelton", "runs": 312, "avg": 34.7, "sr": 158.3, "fifties": 2, "hundreds": 1},
            {"player": "Rohit Sharma",   "runs": 287, "avg": 31.9, "sr": 148.5, "fifties": 2, "hundreds": 0},
            {"player": "Hardik Pandya",  "runs": 241, "avg": 26.8, "sr": 162.4, "fifties": 1, "hundreds": 0},
        ],
        "top_bowlers": [
            {"player": "Jasprit Bumrah", "wickets": 11, "avg": 28.4, "econ": 7.8, "best": "3/22"},
            {"player": "Trent Boult",    "wickets": 9,  "avg": 31.2, "econ": 8.9, "best": "2/28"},
            {"player": "Hardik Pandya",  "wickets": 7,  "avg": 34.1, "econ": 9.2, "best": "2/31"},
        ],
        "results": [
            {"date": "Apr 3",  "opponent": "GT",   "result": "L", "score": "187/9 vs 198/6", "margin": "11 runs"},
            {"date": "Apr 8",  "opponent": "RCB",  "result": "W", "score": "181/4 vs 178/8", "margin": "6 wkts"},
            {"date": "Apr 14", "opponent": "DC",   "result": "L", "score": "189/8 vs 204/5", "margin": "15 runs"},
            {"date": "Apr 16", "opponent": "PBKS", "result": "L", "score": "201/9 vs 214/4", "margin": "13 runs"},
            {"date": "Apr 26", "opponent": "CSK",  "result": "L", "score": "191/8 vs 204/5", "margin": "13 runs"},
            {"date": "May 6",  "opponent": "SRH",  "result": "L", "score": "198/8 vs 224/5", "margin": "26 runs"},
            {"date": "May 10", "opponent": "RCB",  "result": "L", "score": "189/9 vs 208/5", "margin": "19 runs"},
        ],
        "upcoming": [
            {"date": "May 15", "opponent": "PBKS", "venue": "Wankhede, Mumbai",        "h2h_w": 8,  "h2h_t": 16, "opp_form": "WLWLW"},
            {"date": "May 20", "opponent": "LSG",  "venue": "Wankhede, Mumbai",        "h2h_w": 9,  "h2h_t": 16, "opp_form": "LLLLL"},
            {"date": "May 23", "opponent": "KKR",  "venue": "Wankhede, Mumbai",        "h2h_w": 11, "h2h_t": 32, "opp_form": "LLWLL"},
        ],
    },
    "LSG": {
        "full": "Lucknow Super Giants", "color": "#00bcd4", "emoji": "🩵",
        "captain": "Rishabh Pant", "coach": "Justin Langer",
        "home": "Ekana Stadium, Lucknow",
        "pos": 10, "pts": 6, "w": 3, "l": 9, "nr": 0, "nrr": "-0.892", "status": "eliminated",
        "form": "LLLLLW",
        "top_batters": [
            {"player": "Rishabh Pant",   "runs": 298, "avg": 33.1, "sr": 162.3, "fifties": 2, "hundreds": 0},
            {"player": "Mayank Agarwal", "runs": 267, "avg": 29.7, "sr": 148.5, "fifties": 2, "hundreds": 0},
            {"player": "Nicholas Pooran","runs": 234, "avg": 26.0, "sr": 172.8, "fifties": 1, "hundreds": 0},
        ],
        "top_bowlers": [
            {"player": "Prince Yadav",   "wickets": 16, "avg": 23.4, "econ": 8.9, "best": "3/28"},
            {"player": "Mohsin Khan",    "wickets": 10, "avg": 27.8, "econ": 8.4, "best": "2/22"},
            {"player": "Ravi Bishnoi",   "wickets": 8,  "avg": 31.4, "econ": 7.6, "best": "2/19"},
        ],
        "results": [
            {"date": "Apr 2",  "opponent": "RCB",  "result": "L", "score": "161/9 vs 198/5", "margin": "37 runs"},
            {"date": "Apr 5",  "opponent": "SRH",  "result": "L", "score": "178/8 vs 214/5", "margin": "36 runs"},
            {"date": "Apr 12", "opponent": "KKR",  "result": "L", "score": "178/9 vs 198/5", "margin": "20 runs"},
            {"date": "Apr 22", "opponent": "DC",   "result": "L", "score": "184/9 vs 198/5", "margin": "14 runs"},
            {"date": "May 5",  "opponent": "GT",   "result": "L", "score": "201/8 vs 228/4", "margin": "27 runs"},
            {"date": "May 10", "opponent": "CSK",  "result": "L", "score": "176/9 vs 198/5", "margin": "22 runs"},
        ],
        "upcoming": [
            {"date": "May 20", "opponent": "MI",   "venue": "Wankhede, Mumbai",        "h2h_w": 7,  "h2h_t": 16, "opp_form": "LLLWL"},
            {"date": "May 22", "opponent": "RR",   "venue": "Sawai Mansingh, Jaipur",  "h2h_w": 5,  "h2h_t": 12, "opp_form": "WLLWL"},
        ],
    },
}

POINTS_TABLE_ORDER = ["RCB","SRH","GT","PBKS","CSK","RR","KKR","DC","MI","LSG"]

# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("#### 🏏 IPL 2026 Points Table")
    st.markdown("<p style='color:#7a7d82; font-size:11px; margin-bottom:8px;'>Click any team for their full dashboard</p>", unsafe_allow_html=True)

    if "selected_team" not in st.session_state:
        st.session_state.selected_team = "SRH"

    for i, team_key in enumerate(POINTS_TABLE_ORDER):
        t = TEAMS[team_key]
        status_color = "#4ade80" if t["status"] == "qualified" else ("#f87171" if t["status"] == "eliminated" else "#e8e6e0")
        is_selected = st.session_state.selected_team == team_key
        col_btn, col_pts = st.columns([3, 2])
        with col_btn:
            label = f"{'▶ ' if is_selected else ''}{i+1}. {t['emoji']} {team_key}"
            if st.button(label, key=f"team_{team_key}"):
                st.session_state.selected_team = team_key
        with col_pts:
            st.markdown(f"<div style='color:{status_color}; font-size:12px; padding-top:8px; text-align:right;'>{t['pts']}pts {t['nrr']}</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("<p style='color:#7a7d82; font-size:12px;'>🟢 Qualified &nbsp; 🔴 Eliminated</p>", unsafe_allow_html=True)

# ── MAIN DASHBOARD ─────────────────────────────────────────────────────────────
team_key = st.session_state.selected_team
t = TEAMS[team_key]
color = t["color"]

st.markdown(f"## {t['emoji']} {t['full']} — IPL 2026")
st.markdown(f"<p style='color:#7a7d82; margin-top:-0.5rem; margin-bottom:1.5rem;'>Captain: {t['captain']} &nbsp;·&nbsp; Coach: {t['coach']} &nbsp;·&nbsp; Home: {t['home']}</p>", unsafe_allow_html=True)

c1, c2, c3, c4, c5 = st.columns(5)
pos_suffix = {1:"st",2:"nd",3:"rd"}.get(t["pos"],"th")
with c1:
    st.markdown(f"<div class='metric-card'><div class='metric-num' style='color:{color};'>{t['pos']}{pos_suffix}</div><div class='metric-label'>Points Table</div></div>", unsafe_allow_html=True)
with c2:
    st.markdown(f"<div class='metric-card'><div class='metric-num' style='color:{color};'>{t['pts']}</div><div class='metric-label'>Points</div></div>", unsafe_allow_html=True)
with c3:
    st.markdown(f"<div class='metric-card'><div class='metric-num' style='color:{color};'>{t['w']}W {t['l']}L</div><div class='metric-label'>Season Record</div></div>", unsafe_allow_html=True)
with c4:
    st.markdown(f"<div class='metric-card'><div class='metric-num' style='color:{color};'>{t['nrr']}</div><div class='metric-label'>Net Run Rate</div></div>", unsafe_allow_html=True)
with c5:
    form_balls = " ".join([
        f"<span style='background:{'#4ade80' if r=='W' else '#f87171'}; color:#0d0f12; padding:2px 6px; border-radius:3px; font-weight:700; font-size:11px;'>{r}</span>"
        for r in t["form"][-5:]
    ])
    st.markdown(f"<div class='metric-card'><div style='margin-top:6px;'>{form_balls}</div><div class='metric-label'>Last 5 Form</div></div>", unsafe_allow_html=True)

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(["📅 Season Results", "👤 Player Stats", "🔮 Win Predictor", "🤖 AI Match Analysis"])

with tab1:
    st.markdown(f"#### {t['full']} — Season Results")
    col_r, col_c = st.columns([2, 1])
    with col_r:
        for r in t["results"]:
            result_text = "✅ WON" if r['result'] == "W" else ("❌ LOST" if r['result'] == "L" else "🔵 NR")
            rc = '#4ade80' if r['result'] == 'W' else '#f87171'
            st.markdown(
                f"<div style='background:#161a1f; border:1px solid rgba(255,255,255,0.07); border-radius:8px; padding:0.75rem 1rem; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;'>"
                f"<div><div style='font-size:11px; color:#7a7d82; font-family:monospace;'>{r['date']}</div>"
                f"<div style='font-size:1rem; font-weight:600; color:#e8e6e0; margin:2px 0;'>vs {r['opponent']}</div>"
                f"<div style='font-size:11px; color:#7a7d82;'>{r['score']}</div></div>"
                f"<div style='text-align:right;'><div style='font-size:14px; font-weight:700; color:{rc};'>{result_text}</div>"
                f"<div style='font-size:11px; color:#7a7d82;'>by {r['margin']}</div></div>"
                f"</div>", unsafe_allow_html=True
            )
    with col_c:
        st.markdown("#### Win/Loss")
        fig_pie = go.Figure(data=[go.Pie(
            labels=["Wins","Losses"], values=[t["w"],t["l"]],
            hole=0.55, marker_colors=[color,"#f87171"], textinfo="label+value"
        )])
        fig_pie.update_layout(paper_bgcolor="#0d0f12", font_color="#e8e6e0", margin=dict(t=10,b=10), showlegend=False)
        st.plotly_chart(fig_pie, use_container_width=True)

with tab2:
    st.markdown("#### Top Batters")
    df_bat = pd.DataFrame(t["top_batters"])
    fig_bat = px.bar(df_bat, x="player", y="runs", color="runs",
                     color_continuous_scale=["#444", color],
                     labels={"runs": "Total Runs", "player": ""})
    fig_bat.update_layout(paper_bgcolor="#0d0f12", plot_bgcolor="#161a1f",
                          font_color="#e8e6e0", coloraxis_showscale=False, margin=dict(t=10,b=10))
    fig_bat.update_xaxes(gridcolor="#1e2329")
    fig_bat.update_yaxes(gridcolor="#1e2329")
    st.plotly_chart(fig_bat, use_container_width=True)
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        st.markdown("**Batting Stats**")
        st.dataframe(df_bat.set_index("player"), use_container_width=True)
    with col_b2:
        st.markdown("**Bowling Stats**")
        df_bowl = pd.DataFrame(t["top_bowlers"])
        st.dataframe(df_bowl.set_index("player"), use_container_width=True)

with tab3:
    st.markdown("#### 🔮 Remaining Matches & Win Probability")
    form_score = sum(1 for r in t["form"][-5:] if r == "W") / 5
    if t["upcoming"]:
        for m in t["upcoming"]:
            h2h_pct = m["h2h_w"] / m["h2h_t"]
            opp_form_score = sum(1 for r in m["opp_form"] if r == "W") / 5
            raw = (h2h_pct * 0.4) + (form_score * 0.35) + ((1 - opp_form_score) * 0.2)
            win_pct = min(max(round(raw * 100), 10), 90)
            wc = "#4ade80" if win_pct >= 60 else ("#ff8c00" if win_pct >= 45 else "#f87171")
            label = "Favoured" if win_pct >= 60 else ("Even" if win_pct >= 45 else "Underdog")
            st.markdown(
                f"<div class='win-card'><div style='display:flex; justify-content:space-between; align-items:center;'>"
                f"<div><div style='font-size:11px; color:#7a7d82; font-family:monospace;'>{m['date']}</div>"
                f"<div style='font-size:1.1rem; font-weight:600; color:#e8e6e0; margin:2px 0;'>{team_key} vs {m['opponent']}</div>"
                f"<div style='font-size:11px; color:#7a7d82;'>{m['venue']}</div>"
                f"<div style='font-size:11px; color:#7a7d82; margin-top:4px;'>H2H: {team_key} {m['h2h_w']}-{m['h2h_t']-m['h2h_w']} {m['opponent']} &nbsp;|&nbsp; {m['opponent']} form: {m['opp_form']}</div></div>"
                f"<div style='text-align:center;'><div style='font-size:2.5rem; font-weight:700; color:{wc};'>{win_pct}%</div>"
                f"<div style='font-size:12px; color:{wc}; font-family:monospace;'>{label}</div></div>"
                f"</div></div>", unsafe_allow_html=True
            )
    else:
        st.info(f"{t['full']} has no remaining league matches.")

with tab4:
    st.markdown("#### 🤖 AI Pre-Match Analysis")
    if t["upcoming"]:
        match_options = [f"{team_key} vs {m['opponent']} — {m['date']} ({m['venue']})" for m in t["upcoming"]]
        selected_match = st.selectbox("Select Match", match_options)
        match_idx = match_options.index(selected_match)
        match_data = t["upcoming"][match_idx]

        if st.button("Generate Match Analysis →"):
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                st.error("API key not found.")
                st.stop()

            prompt = f"""You are a cricket analyst specializing in IPL 2026. Generate a sharp pre-match analysis for:

{team_key} vs {match_data['opponent']}
Date: {match_data['date']} | Venue: {match_data['venue']}

{t['full']} 2026: {t['w']}W {t['l']}L, {t['pts']} pts, {t['pos']} on table, NRR {t['nrr']}
Captain: {t['captain']}
Top Batter: {t['top_batters'][0]['player']} ({t['top_batters'][0]['runs']} runs)
Top Bowler: {t['top_bowlers'][0]['player']} ({t['top_bowlers'][0]['wickets']} wkts)
Recent Form: {t['form'][-5:]}

H2H: {team_key} {match_data['h2h_w']}-{match_data['h2h_t']-match_data['h2h_w']} {match_data['opponent']} all time
{match_data['opponent']} recent form: {match_data['opp_form']}

Write a 200-word analysis: key matchup, biggest threat, what {team_key} must do to win, predicted winner and margin.
Write like a confident ESPN analyst. Name specific players."""

            with st.spinner("Claude is analyzing..."):
                client = anthropic.Anthropic(api_key=api_key)
                response = client.messages.create(
                    model="claude-sonnet-4-5", max_tokens=500,
                    messages=[{"role": "user", "content": prompt}]
                )
            st.markdown(f"<div class='insight-box'>{response.content[0].text}</div>", unsafe_allow_html=True)
    else:
        st.info(f"{t['full']} has no remaining matches this season.")
