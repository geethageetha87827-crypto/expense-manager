"""
Streamlit front end for the Personal Expense Manager.

This file is intentionally "thin" - all business logic (validation,
persistence, search/filter/sort, aggregation) lives in expense_tracker/.
The UI just calls that layer and displays results, and catches the
custom exceptions it raises to show friendly error messages.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

from expense_tracker.manager import ExpenseManager
from expense_tracker.models import VALID_CATEGORIES
from expense_tracker.exceptions import ExpenseError, StorageError

st.set_page_config(page_title="Personal Expense Manager", page_icon="💰", layout="wide")

# ---------------------------------------------------------------
# Custom styling
# Forces a light theme via CSS directly (rather than only relying on
# .streamlit/config.toml), so text stays readable even if that config
# file wasn't picked up and the browser defaults to a dark theme.
# ---------------------------------------------------------------
CATEGORY_COLORS = {
    "Food": "#FF7675", "Transport": "#74B9FF", "Rent": "#A29BFE",
    "Utilities": "#55EFC4", "Entertainment": "#FDCB6E", "Shopping": "#FD79A8",
    "Health": "#00B894", "Education": "#0984E3", "Other": "#B2BEC3",
}

st.markdown("""
<style>
    /* Force a light background everywhere, regardless of browser/OS theme */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
    .main, .block-container, section[data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
    }
    .main .block-container { padding-top: 2rem; max-width: 1100px; }

    /* Force readable dark text on all standard text elements */
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] span:not(.badge-text),
    h1, h2, h3, h4, h5, h6,
    label, .stCaption, [data-testid="stCaptionContainer"] p,
    [data-testid="stWidgetLabel"] p {
        color: #1F2430 !important;
    }
    h1 { font-weight: 800; letter-spacing: -0.5px; }
    h3 { font-weight: 700; }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #F5F3FF 0%, #EDE9FE 100%);
        border: 1px solid #E4DEFB;
        border-radius: 14px;
        padding: 1.1rem 1.2rem;
        box-shadow: 0 2px 8px rgba(108, 92, 231, 0.06);
    }
    div[data-testid="stMetricLabel"] p { color: #6C5CE7 !important; font-weight: 700 !important; }
    div[data-testid="stMetricValue"] { color: #1F2430 !important; font-weight: 800 !important; }

    /* Tabs */
    button[data-baseweb="tab"] { font-size: 1rem; font-weight: 600; padding: 0.6rem 1rem; }

    /* Buttons - always white text on purple, wins over the dark-text rule above */
    div.stButton > button, div.stFormSubmitButton > button {
        background: linear-gradient(135deg, #6C5CE7 0%, #A29BFE 100%);
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.5rem 1.2rem;
        transition: transform 0.1s ease, box-shadow 0.1s ease;
    }
    div.stButton > button p, div.stFormSubmitButton > button p,
    div.stButton > button, div.stFormSubmitButton > button {
        color: #FFFFFF !important;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(108, 92, 231, 0.35);
    }

    /* Cards for forms */
    div[data-testid="stForm"] {
        background: #FAFAFF;
        border: 1px solid #ECE9FB;
        border-radius: 16px;
        padding: 1.5rem;
    }

    /* Home menu big cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FAFAFF;
        border-radius: 18px !important;
        border: 1px solid #ECE9FB !important;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(108, 92, 231, 0.15);
    }
    .home-icon { font-size: 3rem; text-align: center; margin-bottom: 0.3rem; }
    .home-title { font-size: 1.3rem; font-weight: 800; text-align: center; color: #1F2430 !important; }
    .home-desc { font-size: 0.9rem; text-align: center; color: #636E72 !important; margin-bottom: 0.8rem; }

    /* Progress bar */
    div[data-testid="stProgress"] > div > div { background: linear-gradient(90deg, #6C5CE7, #A29BFE); }

    hr { margin: 1.6rem 0; }
</style>
""", unsafe_allow_html=True)


def category_badge(category):
    color = CATEGORY_COLORS.get(category, "#B2BEC3")
    return f"""<span class="badge-text" style="background:{color}22 !important; color:{color} !important;
        border:1px solid {color}55; padding:2px 10px; border-radius:20px; font-size:0.8rem;
        font-weight:600; display:inline-block;">{category}</span>"""


@st.cache_resource
def get_manager():
    return ExpenseManager(filepath="data/expenses.json")


try:
    manager = get_manager()
except StorageError as e:
    st.error(f"Could not load saved data: {e}")
    st.stop()

if "page" not in st.session_state:
    st.session_state.page = "home"


def go_to(page_name):
    st.session_state.page = page_name


st.markdown("# 💰 Personal Expense Manager")
st.caption("Track what you spend, where it goes, and stay on budget — all in one place.")

# ---------------------------------------------------------------
# HOME MENU - big clickable option cards
# ---------------------------------------------------------------
if st.session_state.page == "home":
    st.markdown("### What would you like to do?")
    st.write("")
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown('<div class="home-icon">➕</div>', unsafe_allow_html=True)
            st.markdown('<div class="home-title">Add Expense</div>', unsafe_allow_html=True)
            st.markdown('<div class="home-desc">Log a new expense with date, category and amount</div>', unsafe_allow_html=True)
            st.button("Open", key="btn_add", use_container_width=True, on_click=go_to, args=("add",))

    with col2:
        with st.container(border=True):
            st.markdown('<div class="home-icon">📊</div>', unsafe_allow_html=True)
            st.markdown('<div class="home-title">Dashboard</div>', unsafe_allow_html=True)
            st.markdown('<div class="home-desc">See totals, charts and your monthly budget</div>', unsafe_allow_html=True)
            st.button("Open", key="btn_dash", use_container_width=True, on_click=go_to, args=("dashboard",))

    with col3:
        with st.container(border=True):
            st.markdown('<div class="home-icon">📋</div>', unsafe_allow_html=True)
            st.markdown('<div class="home-title">All Expenses</div>', unsafe_allow_html=True)
            st.markdown('<div class="home-desc">Search, filter, sort and manage every entry</div>', unsafe_allow_html=True)
            st.button("Open", key="btn_all", use_container_width=True, on_click=go_to, args=("all",))

    st.write("")
    total = manager.total_spending()
    if total > 0:
        st.info(f"💡 You've logged **₹{total:,.2f}** in total so far across {len(manager.get_all())} expense(s).")

# ---------------------------------------------------------------
# ADD EXPENSE PAGE
# ---------------------------------------------------------------
elif st.session_state.page == "add":
    st.button("⬅ Back to menu", on_click=go_to, args=("home",))
    st.markdown("### Add a new expense")

    with st.expander("⚙️ Set spending limits (optional)"):
        colL1, colL2 = st.columns(2)
        with colL1:
            st.number_input("Daily limit (₹)", min_value=0.0, step=100.0, key="daily_limit",
                             value=st.session_state.get("daily_limit", 1000.0))
        with colL2:
            st.number_input("Monthly limit (₹)", min_value=0.0, step=500.0, key="monthly_limit",
                             value=st.session_state.get("monthly_limit", 10000.0))
        st.caption("Set either to 0 to disable that alert.")

    with st.form("add_expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            exp_date = st.date_input("📅 Date", value=date.today())
            category = st.selectbox("🏷️ Category", VALID_CATEGORIES)
        with col2:
            amount = st.number_input("₹ Amount", min_value=0.0, step=10.0, format="%.2f")
            description = st.text_input("📝 Description (optional)")

        submitted = st.form_submit_button("Add Expense", use_container_width=True)
        if submitted:
            try:
                manager.add_expense(str(exp_date), category, amount, description)
                st.success(f"✅ Added ₹{amount:.2f} under {category}")

                # Daily total + limit check
                day_total = manager.daily_total(str(exp_date))
                st.info(f"🧮 Total expenses on **{exp_date}** so far: **₹{day_total:,.2f}**")
                daily_limit = st.session_state.get("daily_limit", 0)
                if daily_limit and day_total > daily_limit:
                    st.error(f"🚨 You've crossed your daily limit of ₹{daily_limit:,.2f}! "
                              f"You're at ₹{day_total:,.2f} for {exp_date}.")

                # Monthly total + limit check
                month_key = str(exp_date)[:7]
                month_total = manager.monthly_total(month_key)
                monthly_limit = st.session_state.get("monthly_limit", 0)
                if monthly_limit and month_total > monthly_limit:
                    st.error(f"🚨 You've crossed your monthly limit of ₹{monthly_limit:,.2f}! "
                              f"You're at ₹{month_total:,.2f} for {month_key}.")
            except ExpenseError as e:
                st.error(f"⚠️ {e}")

# ---------------------------------------------------------------
# DASHBOARD PAGE
# ---------------------------------------------------------------
elif st.session_state.page == "dashboard":
    st.button("⬅ Back to menu", on_click=go_to, args=("home",))
    expenses = manager.get_all()
    if not expenses:
        st.info("No expenses yet. Add some first to see your dashboard come alive.")
    else:
        total = manager.total_spending()
        current_month = date.today().strftime("%Y-%m")
        this_month = manager.monthly_total(current_month)

        c1, c2, c3 = st.columns(3)
        c1.metric("💵 Total Spent (all time)", f"₹{total:,.2f}")
        c2.metric("📆 This Month", f"₹{this_month:,.2f}")
        c3.metric("🧾 Number of Entries", len(expenses))

        st.markdown("---")
        colA, colB = st.columns(2)
        with colA:
            cat_totals = manager.spending_by_category()
            fig_pie = px.pie(
                names=list(cat_totals.keys()), values=list(cat_totals.values()),
                title="Spending by Category", hole=0.5,
                color=list(cat_totals.keys()),
                color_discrete_map=CATEGORY_COLORS,
            )
            fig_pie.update_traces(textposition="inside", textinfo="percent+label")
            fig_pie.update_layout(showlegend=False, margin=dict(t=50, b=10, l=10, r=10))
            st.plotly_chart(fig_pie, use_container_width=True)

        with colB:
            month_totals = manager.spending_by_month()
            fig_bar = px.bar(
                x=list(month_totals.keys()), y=list(month_totals.values()),
                labels={"x": "Month", "y": "Amount (₹)"}, title="Spending by Month",
            )
            fig_bar.update_traces(marker_color="#6C5CE7", marker_line_width=0)
            fig_bar.update_layout(margin=dict(t=50, b=10, l=10, r=10), plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("---")
        st.markdown("### 📅 Daily Totals")
        daily = manager.daily_totals()
        daily_df = pd.DataFrame(list(daily.items()), columns=["Date", "Total (₹)"])
        st.dataframe(daily_df, use_container_width=True, hide_index=True)
        st.markdown(f"**Grand total across all days: ₹{total:,.2f}**")

        st.markdown("---")
        st.markdown("### 🎯 Spending Limits")
        colB1, colB2 = st.columns(2)
        with colB1:
            budget = st.number_input("Monthly limit (₹)", min_value=0.0, step=500.0,
                                      key="monthly_limit", value=st.session_state.get("monthly_limit", 10000.0))
            if budget > 0:
                pct = min(this_month / budget, 1.0)
                st.progress(pct, text=f"₹{this_month:,.2f} / ₹{budget:,.2f} this month")
                if this_month > budget:
                    st.error("🚨 Monthly limit exceeded!")
                elif pct > 0.8:
                    st.warning("⚠️ Close to your monthly limit.")
        with colB2:
            today_str = date.today().strftime("%Y-%m-%d")
            today_total = manager.daily_total(today_str)
            daily_limit = st.number_input("Daily limit (₹)", min_value=0.0, step=100.0,
                                           key="daily_limit", value=st.session_state.get("daily_limit", 1000.0))
            if daily_limit > 0:
                pct_d = min(today_total / daily_limit, 1.0)
                st.progress(pct_d, text=f"₹{today_total:,.2f} / ₹{daily_limit:,.2f} today")
                if today_total > daily_limit:
                    st.error("🚨 Daily limit exceeded!")
                elif pct_d > 0.8:
                    st.warning("⚠️ Close to your daily limit.")

# ---------------------------------------------------------------
# ALL EXPENSES PAGE
# ---------------------------------------------------------------
elif st.session_state.page == "all":
    st.button("⬅ Back to menu", on_click=go_to, args=("home",))
    expenses = manager.get_all()
    if not expenses:
        st.info("No expenses recorded yet.")
    else:
        col1, col2, col3 = st.columns(3)
        with col1:
            filter_category = st.multiselect("Filter by category", VALID_CATEGORIES)
        with col2:
            search_text = st.text_input("🔍 Search description/category")
        with col3:
            sort_key = st.selectbox("Sort by", ["date", "amount", "category"])

        if search_text:
            result = manager.search(search_text)
        else:
            result = manager.get_all()

        if filter_category:
            result = [e for e in result if e.category in filter_category]

        result = sorted(result, key=lambda e: getattr(e, sort_key))

        if result:
            st.markdown(f"**{len(result)} expense(s) found — total: ₹{sum(e.amount for e in result):,.2f}**")
            for e in result:
                cols = st.columns([2, 2, 4, 2, 1])
                cols[0].write(e.date)
                cols[1].markdown(category_badge(e.category), unsafe_allow_html=True)
                cols[2].write(e.description or "—")
                cols[3].markdown(f"**₹{e.amount:,.2f}**")
                if cols[4].button("🗑️", key=f"del_{e.id}"):
                    try:
                        manager.delete_expense(e.id)
                        st.rerun()
                    except ExpenseError as err:
                        st.error(str(err))
            st.markdown("---")

            df = pd.DataFrame([e.to_dict() for e in result])
            st.download_button(
                "⬇️ Export as CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="expenses_export.csv",
                mime="text/csv"
            )
        else:
            st.warning("No expenses match your search/filter.")
