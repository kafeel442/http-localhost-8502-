from io import BytesIO
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


CSV_PATH = Path(__file__).resolve().parent / "Mall_Customers.csv"
REQUIRED_COLUMNS = [
    "CustomerID",
    "Gender",
    "Age",
    "Annual Income (k$)",
    "Spending Score (1-100)",
]
NUMERIC_COLUMNS = ["Age", "Annual Income (k$)", "Spending Score (1-100)"]
CHART_COLORS = ["#6C63FF", "#18A999", "#F4A261", "#E76F51", "#4C78A8"]
MAX_SCATTER_POINTS = 5000

st.set_page_config(
    page_title="Mall Customer Insights",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(
    """
    <style>
    .stApp { background: #f5f7fb; }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] { background: #10172a; }
    [data-testid="stSidebar"] * { color: #eef2ff; }
    .hero {
        padding: 1.7rem 2rem;
        margin: 0 0 1.4rem;
        border-radius: 20px;
        color: white;
        background: linear-gradient(115deg, #171d3b 0%, #5148c8 58%, #8b5cf6 100%);
        box-shadow: 0 14px 34px rgba(49, 46, 129, .18);
    }
    .hero h1 { margin: 0 0 .35rem; font-size: 2rem; }
    .hero p { margin: 0; color: #e5e7ff; }
    [data-testid="stMetric"] {
        padding: 1rem 1.1rem;
        background: white;
        border: 1px solid #e8ebf3;
        border-radius: 14px;
        box-shadow: 0 5px 16px rgba(20, 30, 60, .045);
    }
    .section-label {
        margin: .4rem 0 .8rem;
        color: #667085;
        font-size: .82rem;
        font-weight: 700;
        letter-spacing: .08em;
        text-transform: uppercase;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading customer data...")
def load_customers(uploaded_csv=None):
    if uploaded_csv is None:
        if not CSV_PATH.is_file():
            raise FileNotFoundError(f"Customer data file was not found: {CSV_PATH}")
        customers = pd.read_csv(CSV_PATH)
    else:
        customers = pd.read_csv(BytesIO(uploaded_csv))

    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(customers.columns))
    if missing_columns:
        raise ValueError(
            "CSV file is missing required columns: " + ", ".join(missing_columns)
        )

    customers = customers[REQUIRED_COLUMNS].copy()
    for column in NUMERIC_COLUMNS:
        customers[column] = pd.to_numeric(customers[column], errors="raise")
    if customers[REQUIRED_COLUMNS].isna().any().any():
        raise ValueError("CSV contains blank values in required columns.")
    return customers


st.sidebar.title("Customer insights")
st.sidebar.caption("Explore, filter, and export your customer data.")
uploaded_file = st.sidebar.file_uploader("Use another CSV", type="csv")
try:
    customers = load_customers(uploaded_file.getvalue() if uploaded_file else None)
except (FileNotFoundError, ValueError, pd.errors.ParserError, UnicodeDecodeError) as error:
    st.error(f"Unable to load customer data: {error}")
    st.stop()

st.markdown(
    """
    <div class="hero">
      <h1>Mall Customer Insights</h1>
      <p>Understand who your customers are, how they spend, and where opportunities live.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

genders = sorted(customers["Gender"].dropna().unique().tolist())
selected_genders = st.sidebar.multiselect("Gender", genders, default=genders)
age_min = int(customers["Age"].min())
age_max = int(customers["Age"].max())
if age_min < age_max:
    selected_age = st.sidebar.slider(
        "Age range", min_value=age_min, max_value=age_max, value=(age_min, age_max)
    )
else:
    selected_age = (age_min, age_max)
income_min = float(customers["Annual Income (k$)"].min())
income_max = float(customers["Annual Income (k$)"].max())
if income_min < income_max:
    selected_income = st.sidebar.slider(
        "Annual income range (k$)",
        min_value=income_min,
        max_value=income_max,
        value=(income_min, income_max),
    )
else:
    selected_income = (income_min, income_max)

filtered = customers[
    customers["Gender"].isin(selected_genders)
    & customers["Age"].between(*selected_age)
    & customers["Annual Income (k$)"].between(*selected_income)
].copy()

st.markdown('<div class="section-label">At a glance</div>', unsafe_allow_html=True)
metric_columns = st.columns(4)
metric_columns[0].metric("Customers in view", f"{len(filtered):,}")
metric_columns[1].metric(
    "Average age", f"{filtered['Age'].mean():.1f}" if not filtered.empty else "—"
)
metric_columns[2].metric(
    "Average income",
    f"${filtered['Annual Income (k$)'].mean():.1f}k" if not filtered.empty else "—",
)
metric_columns[3].metric(
    "Average spending score",
    f"{filtered['Spending Score (1-100)'].mean():.1f}" if not filtered.empty else "—",
)

if filtered.empty:
    st.info("No customers match these filters. Adjust the selections in the sidebar.")
else:
    st.markdown(
        '<div class="section-label">Customer patterns</div>', unsafe_allow_html=True
    )
    chart_left, chart_right = st.columns(2, gap="large")
    chart_template = "plotly_white"
    scatter_data = (
        filtered.sample(n=MAX_SCATTER_POINTS, random_state=42)
        if len(filtered) > MAX_SCATTER_POINTS
        else filtered
    )

    with chart_left:
        score_fig = px.scatter(
            scatter_data,
            x="Annual Income (k$)",
            y="Spending Score (1-100)",
            color="Gender",
            hover_data=["CustomerID", "Age"],
            color_discrete_sequence=CHART_COLORS,
            title="Income vs. spending",
            template=chart_template,
            opacity=0.78,
        )
        score_fig.update_layout(
            height=390,
            margin=dict(l=12, r=12, t=55, b=12),
            legend_title_text="Gender",
        )
        st.plotly_chart(score_fig, width="stretch")
        if len(filtered) > MAX_SCATTER_POINTS:
            st.caption(
                f"Scatter plot samples {MAX_SCATTER_POINTS:,} of {len(filtered):,} "
                "customers for responsiveness."
            )

    with chart_right:
        age_fig = px.histogram(
            filtered,
            x="Age",
            color="Gender",
            nbins=24,
            barmode="overlay",
            opacity=0.78,
            color_discrete_sequence=CHART_COLORS,
            title="Customer age distribution",
            template=chart_template,
        )
        age_fig.update_layout(
            height=390,
            margin=dict(l=12, r=12, t=55, b=12),
            legend_title_text="Gender",
            yaxis_title="Customers",
        )
        st.plotly_chart(age_fig, width="stretch")

    gender_left, gender_right = st.columns(2, gap="large")
    with gender_left:
        gender_summary = (
            filtered.groupby("Gender", as_index=False)
            .agg(
                Customers=("CustomerID", "count"),
                **{"Avg. spending score": ("Spending Score (1-100)", "mean")},
            )
            .sort_values("Customers", ascending=False)
        )
        gender_fig = px.bar(
            gender_summary,
            x="Gender",
            y="Customers",
            color="Gender",
            text_auto=True,
            color_discrete_sequence=CHART_COLORS,
            title="Customer mix by gender",
            template=chart_template,
        )
        gender_fig.update_layout(
            height=340,
            showlegend=False,
            margin=dict(l=12, r=12, t=55, b=12),
        )
        st.plotly_chart(gender_fig, width="stretch")

    with gender_right:
        score_fig_gender = px.bar(
            gender_summary,
            x="Gender",
            y="Avg. spending score",
            color="Gender",
            text_auto=".1f",
            color_discrete_sequence=CHART_COLORS,
            title="Average spending score by gender",
            template=chart_template,
        )
        score_fig_gender.update_layout(
            height=340,
            showlegend=False,
            margin=dict(l=12, r=12, t=55, b=12),
            yaxis_range=[0, 100],
        )
        st.plotly_chart(score_fig_gender, width="stretch")

    st.markdown(
        '<div class="section-label">Customer records</div>', unsafe_allow_html=True
    )
    search_query = st.text_input(
        "Search filtered customers",
        placeholder="Search ID, gender, age, income, or score...",
    )
    searched = filtered
    if search_query.strip():
        matches = filtered[REQUIRED_COLUMNS].astype(str).apply(
            lambda column: column.str.contains(
                search_query.strip(), case=False, na=False, regex=False
            )
        )
        searched = filtered[matches.any(axis=1)]

    results_left, results_right = st.columns([3, 1])
    with results_left:
        page_size = st.selectbox("Rows per page", [25, 50, 100, 250], index=1)
    page_count = max(1, (len(searched) + page_size - 1) // page_size)
    with results_right:
            if st.session_state.get("customer_table_page", 1) > page_count:
                st.session_state["customer_table_page"] = page_count
            page = st.number_input(
                "Page",
                min_value=1,
                max_value=page_count,
                value=1,
                key="customer_table_page",
            )
    start = (int(page) - 1) * page_size
    st.dataframe(
        searched.iloc[start : start + page_size],
        hide_index=True,
        width="stretch",
    )
    st.caption(f"Page {int(page)} of {page_count} · {len(searched):,} matching customers")
    st.download_button(
        "Download filtered data",
        data=searched.to_csv(index=False).encode("utf-8"),
        file_name="mall_customers_filtered.csv",
        mime="text/csv",
    )

st.sidebar.divider()
st.sidebar.caption(f"{len(customers):,} records loaded")
