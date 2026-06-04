import streamlit as st
import pandas as pd
import random

# --- PAGE CONFIG & STYLING ---
st.set_page_config(page_title="AI FinOps Cost Guardrail", layout="wide")

# Custom Title
st.title("🛡️ AI FinOps Gatekeeper & Cost Guardrail")
st.caption("A real-time token tracking and budget capping proxy prototype.")
st.markdown("---")

# --- INITIALIZE SESSION STATE (To keep data persistent across clicks) ---
if 'total_spent' not in st.session_state:
    st.session_state.total_spent = 0.00000
if 'total_tokens' not in st.session_state:
    st.session_state.total_tokens = 0
if 'history' not in st.session_state:
    st.session_state.history = []

# Pricing per 1,000 tokens (Approx. Claude 3.5 Sonnet Blend)
INPUT_COST_PER_K = 0.003  # $0.003 per 1K input tokens
OUTPUT_COST_PER_K = 0.015 # $0.015 per 1K output tokens

# --- SIDEBAR: GOVERNANCE & CONTROLS ---
st.sidebar.header("⚙️ FinOps Policy Settings")

# 1. Select Employee Department
dept = st.sidebar.selectbox("Select Department", ["Engineering", "Marketing", "Customer Support", "HR"])

# 2. Set Daily Budget Cap
budget_cap = st.sidebar.slider("Set Daily Budget Cap ($)", min_value=0.05, max_value=2.00, value=0.50, step=0.05)

# Clear Session State button
if st.sidebar.button("Reset Dashboard"):
    st.session_state.total_spent = 0.00000
    st.session_state.total_tokens = 0
    st.session_state.history = []
    st.rerun()

# --- MAIN DASHBOARD: REAL-TIME METRICS ---
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Spent Today", f"${st.session_state.total_spent:.5f}")
with col2:
    st.metric("Total Tokens Consumed", f"{st.session_state.total_tokens:,}")
with col3:
    # Check if budget is breached
    if st.session_state.total_spent >= budget_cap:
        st.error("🚨 BUDGET BREACHED: GATEWAY LOCKED")
        status = "LOCKED"
    else:
        st.success("🟢 GATEWAY ACTIVE: WITHIN BUDGET")
        status = "ACTIVE"

st.markdown("---")

# --- AI PROMPT PLAYGROUND (THE MIDDLEMAN PROXY SIMULATION) ---
st.subheader("🤖 Employee Prompt Simulator")
st.write(f"Logged in as: **{dept}_User_01**")

# Text box for user prompt
user_prompt = st.text_area("Ask the AI anything (e.g., 'Write a short coding memo' or 'Analyze data report'):")

# Simulate AI Response and Token Calculation
if st.button("Send Request To AI"):
    if status == "LOCKED":
        st.error("⛔ Request Denied by FinOps Proxy. This user group has exhausted its allocated token budget. Please contact your CFO.")
    elif not user_prompt.strip():
        st.warning("Please type a prompt first!")
    else:
        with st.spinner("Processing request through FinOps Proxy..."):
            # 1. Simulate Token Counting based on prompt size
            input_tokens = len(user_prompt.split()) * 2  # Approximate math
            output_tokens = random.randint(150, 450)    # Simulating a dynamic response length
            total_req_tokens = input_tokens + output_tokens
            
            # 2. Calculate Cost for this exact request
            req_cost = ((input_tokens / 1000) * INPUT_COST_PER_K) + ((output_tokens / 1000) * OUTPUT_COST_PER_K)
            
            # 3. Check if executing this will push us over budget
            if st.session_state.total_spent + req_cost > budget_cap:
                st.error(f"❌ Transaction Blocked! Running this request would cost **${req_cost:.5f}**, breaching your remaining budget.")
            else:
                # 4. Update session variables if approved
                st.session_state.total_spent += req_cost
                st.session_state.total_tokens += total_req_tokens
                
                # Mock AI responses based on prompt complexity
                mock_responses = [
                    "Here is your generated report. [Simulated Output... Complete successfully without infrastructure waste.]",
                    "Code optimized successfully. Tokens tracked in central billing repository.",
                    "Data parsed and indexed. Cost optimization algorithms applied."
                ]
                
                # Save to history log
                st.session_state.history.append({
                    "Department": dept,
                    "Prompt Snippet": user_prompt[:40] + "...",
                    "Tokens": total_req_tokens,
                    "Cost ($)": f"${req_cost:.5f}"
                })
                
                st.info(f"✨ **AI Response:** {random.choice(mock_responses)}")
                st.success(f"📈 Request Allowed! FinOps Metered Cost: ${req_cost:.5f} (Tokens: {total_req_tokens})")
                st.rerun()

# --- HISTORICAL ANALYSIS (For the Finance/CFO Team) ---
st.markdown("---")
st.subheader("📊 CFO Audit Trail (Usage Log)")

if st.session_state.history:
    df = pd.DataFrame(st.session_state.history)
    st.table(df)
else:
    st.write("No transactions logged yet. Type a prompt above to generate logs.")