import smtplib
import pandas as pd
import streamlit as st
from email.message import EmailMessage
from datetime import datetime
import io

# ═════════════════ CONFIGURATION ═════════════════
SENDER_EMAIL = "garryboypepito71@gmail.com"
SENDER_PASSWORD = "fhyv cimp gync wjmj"

RECEIVER_EMAILS = [
    "garryboypepito2004@gmail.com",
    "garryboypepito08@gmail.com",
    "pepitoanita52@gmail.com",
    "ailyn_peps0678@yahoo.com"
]
# ═════════════════════════════════════════════════

# --- UI STYLING: REFINED V7 EMERALD GLASS ---
st.set_page_config(page_title="AILYN PAYROLL PRO", layout="centered")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700;900&display=swap');
    .stApp { 
        background: linear-gradient(rgba(0,0,0,0.85), rgba(0,0,0,0.85)), 
                    url('https://images.unsplash.com/photo-1504307651254-35680f356dfd?q=80&w=2070&auto=format&fit=crop'); 
        background-size: cover; background-attachment: fixed; 
    }
    [data-testid="stVerticalBlock"] > div > [data-testid="stVerticalBlock"] { 
        background: rgba(16, 45, 30, 0.45) !important; 
        backdrop-filter: blur(20px); border-radius: 30px; padding: 40px;
        border: 1px solid rgba(52, 211, 153, 0.3) !important; 
    }
    .stButton>button { 
        background: rgba(52, 211, 153, 0.15) !important; color: #34d399 !important; 
        border: 1px solid rgba(52, 211, 153, 0.5) !important;
        height: 55px !important; border-radius: 12px !important;
        font-weight: 900 !important; width: 100%; transition: 0.3s;
    }
    .stButton>button:hover { background: #34d399 !important; color: #000 !important; }
    
    .worker-card {
        background: rgba(255, 255, 255, 0.07); padding: 18px; 
        border-radius: 12px; border-left: 5px solid #34d399; margin-bottom: 12px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- SESSION STATES ---
if 'payroll' not in st.session_state: st.session_state.payroll = []
if 'expenses' not in st.session_state: st.session_state.expenses = []

# --- RECEIPT LOGIC ---
def generate_html_report():
    date_str = datetime.now().strftime("%B %d, %Y | %I:%M %p")
    total_payroll = sum(r['Net'] for r in st.session_state.payroll)
    total_exp = sum(e['Amt'] for e in st.session_state.expenses)
    grand_total = total_payroll + total_exp
    
    p_rows = "".join([f"<tr><td style='padding:10px; border-bottom:1px solid #eee;'>{r['Worker']}</td><td style='text-align:center;'>{r['Days']}</td><td style='text-align:right;'>{r['Rate']:,}</td><td style='text-align:right; color:red;'>({r['CA']:,})</td><td style='text-align:right; font-weight:bold; color:green;'>{r['Net']:,.2f}</td></tr>" for r in st.session_state.payroll])
    e_rows = "".join([f"<tr><td colspan='4' style='padding:10px; border-bottom:1px solid #eee;'>{e['Desc']}</td><td style='text-align:right; font-weight:bold; color:red;'>{e['Amt']:,.2f}</td></tr>" for e in st.session_state.expenses])

    html = f"""
    <div style="max-width: 700px; margin: auto; background: white; border-top: 10px solid #1b5e20; padding: 40px; border-radius: 8px; font-family: sans-serif;">
        <h1 style="color: #1b5e20; margin: 0;">AILYN CONSTRUCTION</h1>
        <p style="color: #666;">Official Combined Report | {date_str}</p>
        <hr>
        <h3 style="color:#1b5e20;">LABOR PAYROLL</h3>
        <table style="width: 100%; border-collapse: collapse;">
            <tr style="background:#f4f4f4;"><th>Worker</th><th>Days</th><th>Rate</th><th>CA</th><th>Net</th></tr>
            {p_rows}
        </table>
        <h3 style="color:#1b5e20; margin-top:20px;">OTHER EXPENSES</h3>
        <table style="width: 100%; border-collapse: collapse;">{e_rows}</table>
        <div style="background: #1b5e20; color: white; padding: 25px; margin-top: 20px; text-align: right; border-radius: 5px;">
            <span style="font-size: 14px;">GRAND TOTAL AMOUNT</span><br>
            <span style="font-size: 32px; font-weight: bold;">PHP {grand_total:,.2f}</span>
        </div>
        <p style="text-align: center; margin-top: 30px; font-weight: bold; color: #1b5e20;">THANK YOU FOR YOUR TIME TO SEE THIS EMAIL TAYLIN ❤️</p>
    </div>
    """
    return html, grand_total

# --- APP HEADER ---
st.markdown("<h1 style='text-align:center; color:white;'>👷 AILYN <span style='color:#34d399;'>PAYROLL PRO</span></h1>", unsafe_allow_html=True)

# --- TOTAL DISPLAY ---
report_content, grand_val = generate_html_report()
st.markdown(f"<h2 style='text-align:center; color:#34d399; font-size:45px;'>₱ {grand_val:,.2f}</h2>", unsafe_allow_html=True)

# --- ENTRY FORMS ---
with st.container():
    t1, t2 = st.tabs(["LABOR", "EXPENSES"])
    with t1:
        with st.form("labor_form", clear_on_submit=True):
            name = st.text_input("WORKER NAME").upper()
            c1, c2, c3 = st.columns(3)
            days = c1.number_input("DAYS", min_value=0.0, step=0.5)
            rate = c2.selectbox("RATE", [800, 650, 500, 450])
            ca = c3.number_input("CASH ADVANCE", min_value=0.0)
            if st.form_submit_button("ADD TO PAYROLL"):
                if name:
                    st.session_state.payroll.append({"Worker": name, "Days": days, "Rate": rate, "CA": ca, "Net": (days*rate)-ca})
                    st.rerun()

    with t2:
        with st.form("expense_form", clear_on_submit=True):
            desc = st.text_input("EXPENSE DESCRIPTION").upper()
            amt = st.number_input("AMOUNT", min_value=0.0)
            if st.form_submit_button("ADD EXPENSE"):
                if desc:
                    st.session_state.expenses.append({"Desc": desc, "Amt": amt})
                    st.rerun()

# --- ACTIONS & LIST ---
if st.session_state.payroll or st.session_state.expenses:
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🚀 SEND TO TAYLIN"):
            try:
                msg = EmailMessage()
                msg['Subject'] = f"Ailyn Construction Report | ₱{grand_val:,.2f}"
                msg['From'] = f"AILYN SYSTEM <{SENDER_EMAIL}>"
                msg['To'] = ", ".join(RECEIVER_EMAILS)
                msg.add_alternative(report_content, subtype='html')
                with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                    server.login(SENDER_EMAIL, SENDER_PASSWORD)
                    server.send_message(msg)
                st.success("✅ EMAIL SENT!")
            except Exception as e: st.error(f"Error: {e}")
            
    with col2:
        st.download_button(
            label="📥 DOWNLOAD REPORT",
            data=report_content,
            file_name=f"Payroll_Report_{datetime.now().strftime('%Y%m%d')}.html",
            mime="text/html"
        )

    if st.button("🔄 RESET ALL DATA"):
        st.session_state.payroll = []; st.session_state.expenses = []; st.rerun()

    # SUMMARY LISTING
    for r in st.session_state.payroll:
        st.markdown(f'<div class="worker-card"><b>{r["Worker"]}</b> | Net: <span style="color:#34d399;">₱{r["Net"]:,.2f}</span></div>', unsafe_allow_html=True)
    for e in st.session_state.expenses:
        st.markdown(f'<div class="worker-card"><b>{e["Desc"]}</b> | Cost: <span style="color:#ff4b4b;">₱{e["Amt"]:,.2f}</span></div>', unsafe_allow_html=True)