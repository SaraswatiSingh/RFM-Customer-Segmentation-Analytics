import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Customer Segmentation Using RFM Analysis",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# DESIGN SYSTEM
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, #201b42 0%, transparent 35%),
        radial-gradient(ellipse at 90% 20%, #102d3c 0%, transparent 30%),
        #090d18;
    color: #f5f5f7;
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    padding: 2rem 3rem 3rem 3rem;
    max-width: 1600px;
}

[data-testid="stSidebar"] {
    background: #101525;
    border-right: 1px solid #242d43;
}

[data-testid="stSidebar"] * {
    color: #dce3f3;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
}

.hero {
    background: linear-gradient(115deg, #241d49 0%, #182b49 50%, #103d46 100%);
    border: 1px solid #39446c;
    border-radius: 24px;
    padding: 35px 38px;
    margin-bottom: 25px;
    position: relative;
    overflow: hidden;
}

.hero-tag {
    color: #8ee8d5;
    font-size: 11px;
    letter-spacing: 3px;
    font-weight: 800;
}

.hero-title {
    color: white;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 37px;
    font-weight: 800;
    margin-top: 13px;
    line-height: 1.2;
}

.hero-sub {
    color: #c0cce0;
    font-size: 14px;
    margin-top: 12px;
}

.hero-orb {
    position: absolute;
    right: 65px;
    top: -65px;
    width: 220px;
    height: 220px;
    border-radius: 50%;
    background: radial-gradient(circle, #8b5cf6 0%, #4f46e5 30%, transparent 70%);
    opacity: 0.35;
}

.section-label {
    color: #8ee8d5;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-top: 28px;
    margin-bottom: 12px;
}

.section-heading {
    color: #f5f5f7;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 23px;
    font-weight: 700;
    margin-bottom: 18px;
}

.metric-card {
    background: linear-gradient(145deg, #171f33, #111827);
    border: 1px solid #2a3650;
    border-radius: 18px;
    padding: 20px;
    min-height: 142px;
}

.metric-top {
    display: flex;
    justify-content: space-between;
    color: #aab7d0;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

.metric-icon {
    font-size: 22px;
}

.metric-number {
    color: white;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 29px;
    font-weight: 800;
    margin-top: 17px;
}

.metric-caption {
    color: #8291ad;
    font-size: 11px;
    margin-top: 5px;
}

.segment-card {
    padding: 17px;
    border-radius: 16px;
    background: #141d30;
    border: 1px solid #2b3852;
    margin-bottom: 8px;
}

.segment-name {
    font-size: 13px;
    color: #aebbd2;
    font-weight: 700;
}

.segment-number {
    font-size: 25px;
    font-weight: 800;
    color: white;
    margin-top: 7px;
    font-family: 'Space Grotesk', sans-serif;
}

.insight-card {
    background: linear-gradient(110deg, #1b2440, #152b38);
    border: 1px solid #354564;
    border-left: 4px solid #8b7cff;
    border-radius: 13px;
    padding: 18px;
    margin-bottom: 12px;
}

.insight-title {
    color: #a99bff;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
}

.insight-text {
    color: #e3e9f5;
    font-size: 14px;
    margin-top: 8px;
}

div[data-testid="stTabs"] button {
    color: #aebbd2;
    font-weight: 700;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #9d91ff;
}

.stDownloadButton button {
    background: linear-gradient(90deg, #7056e8, #287e9c);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
}

.stDownloadButton button:hover {
    color: white;
    border: 1px solid #a99bff;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #293650;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# LOAD DATABASE
# =====================================================

@st.cache_data
def load_data():
    conn = sqlite3.connect("customer_segmentation.db")

    try:
        data = pd.read_sql_query(
            "SELECT * FROM customer_segments",
            conn
        )
    finally:
        conn.close()

    return data


df = load_data()

if df.empty:
    st.error("No customer data found in the database.")
    st.stop()


# =====================================================
# COLOUR PALETTE
# =====================================================

segment_colors = {
    "Champions": "#A78BFA",
    "Loyal Customers": "#22D3EE",
    "New Customers": "#A3E635",
    "At Risk": "#FB7185",
    "Others": "#FBBF24"
}


# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.markdown("## ✦ RFM ANALYTICS")
st.sidebar.caption("CUSTOMER INTELLIGENCE PLATFORM")

st.sidebar.markdown("---")

st.sidebar.markdown("### FILTER YOUR DATA")

all_segments = sorted(df["Segment"].dropna().unique())

selected_segments = st.sidebar.multiselect(
    "Customer Segments",
    all_segments,
    default=all_segments
)

filtered_df = df[
    df["Segment"].isin(selected_segments)
].copy()

st.sidebar.markdown("---")

st.sidebar.markdown("### ABOUT THIS PROJECT")

st.sidebar.info(
    "An RFM-based customer segmentation system "
    "that transforms retail transaction data "
    "into actionable business insights."
)

st.sidebar.markdown("---")
st.sidebar.caption("TECH STACK")
st.sidebar.caption("Python  |  Streamlit  |  Plotly  |  SQLite")


# =====================================================
# MAIN HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <div class="hero-orb"></div>
    <div class="hero-tag">RETAIL ANALYTICS • CUSTOMER INTELLIGENCE</div>
    <div class="hero-title">
        Customer Segmentation<br>
        Using RFM Analysis
    </div>
    <div class="hero-sub">
        Discover customer behaviour. Understand value.
        Make smarter business decisions.
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# HANDLE EMPTY FILTER
# =====================================================

if filtered_df.empty:
    st.warning("Select at least one customer segment from the sidebar.")
    st.stop()


# =====================================================
# KPI CALCULATIONS
# =====================================================

total_customers = len(filtered_df)

total_revenue = filtered_df["Monetary"].sum()

avg_recency = filtered_df["Recency"].mean()

avg_frequency = filtered_df["Frequency"].mean()


# =====================================================
# KPI SECTION
# =====================================================

st.markdown(
    '<div class="section-label">01 / PERFORMANCE SNAPSHOT</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-heading">Business at a glance</div>',
    unsafe_allow_html=True
)

k1, k2, k3, k4 = st.columns(4)

metrics = [
    (k1, "TOTAL CUSTOMERS", f"{total_customers:,}", "👥", "Customers analysed"),
    (k2, "TOTAL REVENUE", f"£{total_revenue:,.0f}", "◈", "Customer monetary value"),
    (k3, "AVG. RECENCY", f"{avg_recency:.1f} days", "◷", "Days since last purchase"),
    (k4, "AVG. FREQUENCY", f"{avg_frequency:.1f}", "✦", "Average purchase frequency")
]

for col, title, value, icon, caption in metrics:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-top">
                <span>{title}</span>
                <span class="metric-icon">{icon}</span>
            </div>
            <div class="metric-number">{value}</div>
            <div class="metric-caption">{caption}</div>
        </div>
        """, unsafe_allow_html=True)


# =====================================================
# SEGMENT CARDS
# =====================================================

st.markdown(
    '<div class="section-label">02 / CUSTOMER LANDSCAPE</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-heading">Know your customer segments</div>',
    unsafe_allow_html=True
)

segment_counts = filtered_df["Segment"].value_counts()

segment_cols = st.columns(len(segment_counts))

for i, (segment, count) in enumerate(segment_counts.items()):

    colour = segment_colors.get(segment, "#A78BFA")

    with segment_cols[i]:
        st.markdown(f"""
        <div class="segment-card" style="border-top:3px solid {colour};">
            <div class="segment-name">{segment}</div>
            <div class="segment-number">{count:,}</div>
            <div class="metric-caption">CUSTOMERS</div>
        </div>
        """, unsafe_allow_html=True)


# =====================================================
# TABS
# =====================================================

tab1, tab2, tab3 = st.tabs([
    "◈  Analytics Overview",
    "✦  Segment Intelligence",
    "⌕  Customer Explorer"
])


# =====================================================
# TAB 1 : ANALYTICS OVERVIEW
# =====================================================

with tab1:

    st.markdown(
        '<div class="section-label">03 / DATA VISUALISATION</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-heading">The bigger picture</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    segment_data = (
        filtered_df.groupby("Segment")
        .size()
        .reset_index(name="Customers")
    )

    with left:

        fig = px.pie(
            segment_data,
            names="Segment",
            values="Customers",
            hole=0.68,
            color="Segment",
            color_discrete_map=segment_colors
        )

        fig.update_traces(
            textposition="outside",
            textinfo="percent",
            marker=dict(line=dict(color="#090d18", width=3))
        )

        fig.update_layout(
            title="CUSTOMER DISTRIBUTION",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e5e7eb"),
            legend=dict(orientation="h", y=-0.18),
            margin=dict(t=65, b=40, l=25, r=25)
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        revenue_data = (
            filtered_df.groupby("Segment")["Monetary"]
            .sum()
            .reset_index()
            .sort_values("Monetary", ascending=True)
        )

        fig = px.bar(
            revenue_data,
            x="Monetary",
            y="Segment",
            orientation="h",
            color="Segment",
            color_discrete_map=segment_colors
        )

        fig.update_traces(
            marker_line_width=0,
            hovertemplate="%{y}<br>Revenue: £%{x:,.2f}<extra></extra>"
        )

        fig.update_layout(
            title="REVENUE BY CUSTOMER SEGMENT",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            font=dict(color="#e5e7eb"),
            xaxis_title="Revenue (£)",
            yaxis_title="",
            margin=dict(t=65, b=40, l=25, r=25)
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        '<div class="section-label">CUSTOMER VALUE ANALYSIS</div>',
        unsafe_allow_html=True
    )

    fig = px.scatter(
        filtered_df,
        x="Frequency",
        y="Monetary",
        color="Segment",
        size="Monetary",
        hover_data=["CustomerID", "Recency"],
        color_discrete_map=segment_colors,
        opacity=0.75
    )

    fig.update_layout(
        title="PURCHASE FREQUENCY VS CUSTOMER VALUE",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e5e7eb"),
        xaxis_title="Purchase Frequency",
        yaxis_title="Monetary Value (£)"
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# TAB 2 : SEGMENT INTELLIGENCE
# =====================================================

with tab2:

    st.markdown(
        '<div class="section-label">04 / BUSINESS INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-heading">What is your data telling you?</div>',
        unsafe_allow_html=True
    )

    counts = filtered_df["Segment"].value_counts()

    revenues = filtered_df.groupby("Segment")["Monetary"].sum()

    top_customer_segment = counts.idxmax()

    top_revenue_segment = revenues.idxmax()

    st.markdown(f"""
    <div class="insight-card">
        <div class="insight-title">✦ CUSTOMER INSIGHT</div>
        <div class="insight-text">
            <b>{top_customer_segment}</b> is your largest customer group,
            with {counts[top_customer_segment]:,} customers.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="insight-card">
        <div class="insight-title">◈ REVENUE INSIGHT</div>
        <div class="insight-text">
            <b>{top_revenue_segment}</b> contributes the highest revenue,
            generating £{revenues[top_revenue_segment]:,.2f}.
        </div>
    </div>
    """, unsafe_allow_html=True)

    performance = filtered_df.groupby("Segment").agg(
        Customers=("CustomerID", "count"),
        Revenue=("Monetary", "sum"),
        Average_Recency=("Recency", "mean"),
        Average_Frequency=("Frequency", "mean")
    ).reset_index()

    performance["Revenue"] = performance["Revenue"].round(2)

    performance["Average_Recency"] = (
        performance["Average_Recency"].round(1)
    )

    performance["Average_Frequency"] = (
        performance["Average_Frequency"].round(1)
    )

    st.markdown("### Segment Performance")

    st.dataframe(
        performance,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### RFM Score Distribution")

    score_counts = (
        filtered_df["RFM_Score"]
        .astype(str)
        .value_counts()
        .head(15)
        .reset_index()
    )

    score_counts.columns = ["RFM Score", "Customers"]

    fig = px.bar(
        score_counts,
        x="RFM Score",
        y="Customers",
        color="Customers",
        color_continuous_scale=["#22D3EE", "#8B5CF6", "#FB7185"]
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e5e7eb"),
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# TAB 3 : CUSTOMER EXPLORER
# =====================================================

with tab3:

    st.markdown(
        '<div class="section-label">05 / CUSTOMER INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-heading">Explore individual customers</div>',
        unsafe_allow_html=True
    )

    search_id = st.text_input(
        "Search using Customer ID",
        placeholder="Enter Customer ID e.g. 12347"
    )

    if search_id:

        try:
            customer_id = float(search_id)

            customer = filtered_df[
                filtered_df["CustomerID"] == customer_id
            ]

            if not customer.empty:

                st.success("Customer profile found!")

                row = customer.iloc[0]

                a, b, c = st.columns(3)

                a.metric("Recency", f"{row['Recency']} days")

                b.metric("Frequency", f"{row['Frequency']} purchases")

                c.metric("Monetary", f"£{row['Monetary']:,.2f}")

                st.markdown("### Customer RFM Profile")

                st.dataframe(
                    customer,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.warning(
                    "Customer not found. Check the ID or selected filters."
                )

        except ValueError:
            st.error("Enter a valid numeric Customer ID.")

    st.markdown("---")

    st.markdown("### Customer Records")

    st.caption(
        f"Displaying {len(filtered_df):,} customer records"
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇ Download Customer Report",
        data=csv,
        file_name="customer_segments_report.csv",
        mime="text/csv"
    )


# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:20px; color:#7887a5;">
    <div style="font-size:12px; letter-spacing:3px; font-weight:800;">
        CUSTOMER SEGMENTATION USING RFM ANALYSIS
    </div>
    <div style="font-size:11px; margin-top:8px;">
        Built with Python • Streamlit • Plotly • SQLite
    </div>
</div>
""", unsafe_allow_html=True)