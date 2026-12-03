"""
Student Intelligence - Business Analytics Dashboard
Built with PySpark (data preparation), Streamlit (app) and Plotly (charts).

Run locally:   streamlit run app.py
The CSV files this app reads must be inside the "data" folder (see README.md).
"""
import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Student Intelligence",
    page_icon="🎓",
    layout="wide"
)


# ============================================================
# 2. PASTEL COLOUR PALETTE
# ============================================================

INK = "#3A4163"
BLUE = "#A8C5E8"
MINT = "#B5E2D2"
BLUSH = "#F7C6CF"
BUTTER = "#FBE6B5"
LAVENDER = "#D4C6EE"
PEACH = "#F8D2B3"
SKY = "#C6E3F5"
WHITE = "#FFFFFF"
MUTED = "#7C82A3"

PALETTE = [
    BLUE, MINT, BLUSH, BUTTER,
    LAVENDER, PEACH, SKY
]

CATEGORY_ORDER = [
    "Excellent",
    "Very Good",
    "Good",
    "Average",
    "Below Average"
]

CATEGORY_COLORS = {
    "Excellent": MINT,
    "Very Good": BLUE,
    "Good": LAVENDER,
    "Average": BUTTER,
    "Below Average": BLUSH
}


# ============================================================
# 3. CUSTOM CSS
# ============================================================

st.markdown("""
<style>

.stApp {
    background-color: #FBFAFF;
}

h1, h2, h3, h4 {
    color: #3A4163 !important;
    font-weight: 750 !important;
}

p, label {
    color: #3A4163;
}

[data-testid="stSidebar"] {
    background-color: #F1EEFA;
    border-right: 1px solid #E2DCEF;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #3A4163 !important;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E8E4F3;
    border-radius: 15px;
    padding: 16px;
    box-shadow: 0 3px 12px rgba(80,75,120,0.04);
}

[data-testid="stMetricLabel"] p {
    color: #7C82A3 !important;
}

[data-testid="stMetricValue"] {
    color: #625B8B !important;
    font-weight: 800;
}

div[data-testid="stPlotlyChart"] {
    background-color: #FFFFFF;
    border: 1px solid #E8E4F3;
    border-radius: 16px;
    padding: 6px;
}

.stButton > button {
    background-color: #DCE7F8;
    color: #3A4163;
    border: 1px solid #C5D5F0;
    border-radius: 10px;
    font-weight: 700;
}

[data-baseweb="select"] > div {
    background-color: #FFFFFF;
}

hr {
    border-color: #E8E4F3;
}

[data-testid="stExpander"] {
    border: 1px solid #E5DFF1;
    border-radius: 12px;
    background-color: #FFFFFF;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 4. LOAD PYSPARK DATA (CSV files in the "data" folder)
# ============================================================

# The "data" folder sits next to this file (works on your laptop and on Streamlit Cloud)
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

REQUIRED_FILES = ["kpi", "perf", "degree", "spec", "uni", "country", "course", "meta"]

missing_files = [f"{n}.csv" for n in REQUIRED_FILES
                 if not os.path.exists(os.path.join(DATA, f"{n}.csv"))]

if missing_files:
    st.error("The dashboard cannot start because these data files are missing "
             "from the 'data' folder: " + ", ".join(missing_files))
    st.info("Run the export cell in Google Colab, download streamlit_data.zip, "
            "unzip it and put the CSV files inside the 'data' folder.")
    st.stop()


@st.cache_data
def load(name):
    # keep_default_na=False keeps the real text "N/A" (a genuine value in the
    # specialization column) instead of turning it into an empty cell.
    return pd.read_csv(os.path.join(DATA, f"{name}.csv"),
                       keep_default_na=False, na_values=[""])


try:

    kpi = load("kpi").iloc[0]
    perf = load("perf")
    degree = load("degree")
    spec = load("spec")
    uni = load("uni")
    country = load("country")
    course = load("course")

    MIN_COUNT = int(load("meta").iloc[0]["MIN_COUNT"])

except Exception as e:
    st.error(f"Unable to load data: {e}")
    st.stop()

overall = float(kpi["Overall_Average_Marks"])


# ============================================================
# 5. COMMON CHART STYLING
# ============================================================

def style(fig):

    fig.update_layout(
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(color=INK, family="Arial"),
        margin=dict(l=15, r=25, t=65, b=20),
        title_font=dict(size=16, color=INK),
        legend_title_text=""
    )

    fig.update_xaxes(
        gridcolor="#EEF0F7",
        zeroline=False
    )

    fig.update_yaxes(
        gridcolor="#EEF0F7",
        zeroline=False
    )

    return fig


def show(fig):

    try:
        st.plotly_chart(style(fig), width="stretch")
    except TypeError:
        st.plotly_chart(style(fig), use_container_width=True)


# ============================================================
# 6. NATIVE BUSINESS INSIGHT PANEL
# No HTML - prevents code appearing on pages
# ============================================================

def insight(title, message):

    with st.container(border=True):

        st.markdown(f"### ✦ {title}")

        st.markdown(message)


# ============================================================
# 7. ENROLMENT FILTERS
# ============================================================

def enrolment_filters(
    df, dimension, count_col, key, title
):

    st.markdown(f"**FILTERS | {title.upper()}**")

    with st.expander(
        "⚙️ Customise chart filters",
        expanded=True
    ):

        options = sorted(
            df[dimension].dropna().astype(str).unique().tolist()
        )

        c1, c2 = st.columns(2)

        with c1:
            selected = st.multiselect(
                "Select categories",
                options,
                default=options,
                key=f"{key}_categories"
            )

        with c2:
            minimum = st.number_input(
                "Minimum enrolment",
                min_value=0,
                value=0,
                step=100,
                key=f"{key}_minimum"
            )

        c3, c4 = st.columns(2)

        with c3:
            top = st.selectbox(
                "Number of results",
                [5, 10, 15, 20],
                index=1,
                key=f"{key}_top"
            )

        with c4:
            sorting = st.selectbox(
                "Sort by",
                ["Student enrolment", "Average marks"],
                key=f"{key}_sort"
            )

    result = df[
        df[dimension].astype(str).isin(selected)
    ].copy()

    result[count_col] = pd.to_numeric(
        result[count_col],
        errors="coerce"
    )

    result = result.dropna(subset=[count_col])
    result = result[result[count_col] >= minimum]

    sort_column = count_col

    if sorting == "Average marks" and "Avg_Marks" in result.columns:

        result["Avg_Marks"] = pd.to_numeric(
            result["Avg_Marks"],
            errors="coerce"
        )

        sort_column = "Avg_Marks"

    result = result.sort_values(
        sort_column,
        ascending=False
    ).head(top)

    st.caption(
        f"{len(result)} results displayed after filtering."
    )

    return result


# ============================================================
# 8. PERFORMANCE FILTERS
# ============================================================

def performance_filters(
    df, dimension, key, title
):

    st.markdown(f"**FILTERS | {title.upper()}**")

    with st.expander(
        "⚙️ Customise performance filters",
        expanded=True
    ):

        options = sorted(
            df[dimension].dropna().astype(str).unique().tolist()
        )

        c1, c2 = st.columns(2)

        with c1:
            selected = st.multiselect(
                "Select categories",
                options,
                default=options,
                key=f"{key}_categories"
            )

        with c2:
            minimum = st.number_input(
                "Minimum student records",
                min_value=0,
                value=0,
                step=100,
                key=f"{key}_minimum"
            )

        marks = pd.to_numeric(
            df["Avg_Marks"],
            errors="coerce"
        ).dropna()

        low = float(marks.min()) if not marks.empty else 0.0
        high = float(marks.max()) if not marks.empty else 100.0

        c3, c4 = st.columns(2)

        with c3:
            lower = st.number_input(
                "Minimum average marks",
                min_value=low,
                max_value=high,
                value=low,
                key=f"{key}_lower"
            )

        with c4:
            upper = st.number_input(
                "Maximum average marks",
                min_value=low,
                max_value=high,
                value=high,
                key=f"{key}_upper"
            )

        c5, c6 = st.columns(2)

        with c5:
            top = st.selectbox(
                "Number of results",
                [5, 10, 15, 20],
                index=1,
                key=f"{key}_top"
            )

        with c6:
            ranking = st.selectbox(
                "Ranking order",
                ["Highest marks first", "Lowest marks first"],
                key=f"{key}_ranking"
            )

    result = df[
        df[dimension].astype(str).isin(selected)
    ].copy()

    result["Students"] = pd.to_numeric(
        result["Students"],
        errors="coerce"
    )

    result["Avg_Marks"] = pd.to_numeric(
        result["Avg_Marks"],
        errors="coerce"
    )

    result = result.dropna(
        subset=["Students", "Avg_Marks"]
    )

    result = result[
        (result["Students"] >= minimum)
        & (result["Avg_Marks"] >= lower)
        & (result["Avg_Marks"] <= upper)
    ]

    result = result.sort_values(
        "Avg_Marks",
        ascending=(ranking == "Lowest marks first")
    ).head(top)

    st.caption(
        f"{len(result)} results displayed after filtering."
    )

    return result


# ============================================================
# 9. STANDARD BAR CHART
# ============================================================

def bar_h(df, x, y, title, color):

    d = df.sort_values(x, ascending=True)

    fig = px.bar(
        d,
        x=x,
        y=y,
        orientation="h",
        title=title,
        text=x,
        color_discrete_sequence=[color]
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(
        xaxis_title="Number of students",
        yaxis_title=""
    )

    return fig


# ============================================================
# 10. DOT CHART
# ============================================================

def dot_h(df, y, title, color, ref=None):

    d = df.sort_values(
        "Avg_Marks",
        ascending=True
    )

    fig = go.Figure(
        go.Scatter(
            x=d["Avg_Marks"],
            y=d[y].astype(str),
            mode="markers+text",
            text=d["Avg_Marks"].map("{:.2f}".format),
            textposition="middle right",
            marker=dict(
                size=13,
                color=color,
                line=dict(color=INK, width=1)
            ),
            customdata=d["Students"],
            hovertemplate=(
                "%{y}<br>"
                "Average marks: %{x:.2f}<br>"
                "Students: %{customdata:,}"
                "<extra></extra>"
            )
        )
    )

    if ref is not None:

        fig.add_vline(
            x=ref,
            line_dash="dash",
            line_color=PEACH,
            annotation_text=f"Overall {ref:.2f}"
        )

    fig.update_layout(
        title=title,
        xaxis_title="Average Marks",
        yaxis_title=""
    )

    return fig


# ============================================================
# 11. NATIVE HERO HEADER
# NO HTML OR CODE BOX
# ============================================================

with st.container(border=True):

    st.markdown(
        "### 🎓 STUDENT INTELLIGENCE"
    )

    st.caption(
        "GLOBAL ACADEMIC & BUSINESS ANALYTICS"
    )

    st.markdown(
        "Transforming academic data into business insights."
    )

    st.write(
        "Explore student demand, institutional benchmarking, "
        "geographical concentration and academic outcomes."
    )


# ============================================================
# 12. SIDEBAR NAVIGATION
# ============================================================

st.sidebar.markdown("## 🎓 CONTROL CENTRE")

st.sidebar.caption(
    "Navigate through business intelligence reports"
)

st.sidebar.divider()

pages = {
    "Overview": "🌐 Overview",
    "01 | Degrees": "01 | Degree Market",
    "02 | Specializations": "02 | Specialization Trends",
    "03 | Universities": "03 | Institutional Analysis",
    "04 | Countries": "04 | Geographical Markets",
    "05 | Courses": "05 | Course Portfolio"
}

selected_page = st.sidebar.radio(
    "SELECT ANALYTICS PAGE",
    list(pages.keys()),
    format_func=lambda x: pages[x]
)

# No global filters in sidebar

st.sidebar.divider()

st.sidebar.markdown("### REPORT INFORMATION")

st.sidebar.metric(
    "Total Student Records",
    f"{int(kpi['Total_Students']):,}"
)

st.sidebar.caption(
    "Powered by PySpark | Streamlit | Plotly"
)


# ============================================================
# PAGE 0: OVERVIEW
# ============================================================

if selected_page == "Overview":

    st.markdown(
        "#### EXECUTIVE DASHBOARD"
    )

    st.title(
        "What does the global student market look like?"
    )

    st.caption(
        "A consolidated view of student population, "
        "academic performance and institutional reach."
    )

    st.divider()

    st.subheader("Global Education at a Glance")

    a1, a2, a3 = st.columns(3)

    a1.metric(
        "Total Students",
        f"{int(kpi['Total_Students']):,}"
    )

    a2.metric(
        "Universities",
        f"{int(kpi['Total_Universities']):,}"
    )

    a3.metric(
        "Countries",
        f"{int(kpi['Total_Countries']):,}"
    )

    b1, b2, b3 = st.columns(3)

    b1.metric(
        "Academic Degrees",
        f"{int(kpi['Total_Degrees']):,}"
    )

    b2.metric(
        "Specializations",
        f"{int(kpi['Total_Specializations']):,}"
    )

    b3.metric(
        "Average Academic Marks",
        f"{overall:.2f}"
    )

    st.divider()

    # CHART 1

    st.subheader(
        "How is the student population performing?"
    )

    st.markdown("**FILTERS | ACADEMIC PERFORMANCE**")

    with st.expander(
        "⚙️ Customise performance chart",
        expanded=True
    ):

        c1, c2 = st.columns(2)

        with c1:
            selected_perf = st.multiselect(
                "Performance categories",
                CATEGORY_ORDER,
                default=CATEGORY_ORDER,
                key="overview_perf_categories"
            )

        with c2:
            perf_min = st.number_input(
                "Minimum students per category",
                min_value=0,
                value=0,
                step=100,
                key="overview_perf_min"
            )

        c3, c4 = st.columns(2)

        with c3:
            perf_top = st.selectbox(
                "Maximum categories",
                [5, 10],
                index=0,
                key="overview_perf_top"
            )

        with c4:
            perf_type = st.selectbox(
                "Chart type",
                ["Donut chart", "Bar chart"],
                key="overview_perf_type"
            )

    p = perf.copy()

    p["Students"] = pd.to_numeric(
        p["Students"],
        errors="coerce"
    )

    p = p[
        p["Performance_Category"].isin(selected_perf)
        & (p["Students"] >= perf_min)
    ]

    p = p.sort_values(
        "Students",
        ascending=False
    ).head(perf_top)

    if not p.empty:

        if perf_type == "Donut chart":

            fig = px.pie(
                p,
                names="Performance_Category",
                values="Students",
                hole=0.60,
                title="Academic Performance Composition",
                color="Performance_Category",
                color_discrete_map=CATEGORY_COLORS
            )

            fig.update_traces(
                textinfo="percent",
                marker=dict(
                    line=dict(color=WHITE, width=2)
                )
            )

        else:

            fig = px.bar(
                p,
                x="Performance_Category",
                y="Students",
                color="Performance_Category",
                title="Student Performance Categories",
                color_discrete_map=CATEGORY_COLORS
            )

        show(fig)

    else:
        st.info("No performance data matches these filters.")

    st.divider()

    # CHART 2

    st.subheader(
        "Which academic programmes attract the most students?"
    )

    degree_view = enrolment_filters(
        degree,
        "degree",
        "Students",
        "overview_degree",
        "Academic degrees"
    )

    if not degree_view.empty:

        show(
            bar_h(
                degree_view,
                "Students",
                "degree",
                "Academic Programme Enrolment",
                BLUE
            )
        )

    else:
        st.info("No degree data matches these filters.")

    if not p.empty and p["Students"].sum() > 0:

        leader = p.sort_values(
            "Students",
            ascending=False
        ).iloc[0]

        share = (
            p[
                p["Performance_Category"].isin(
                    ["Very Good", "Good"]
                )
            ]["Students"].sum()
            / p["Students"].sum() * 100
        )

        insight(
            "EXECUTIVE BUSINESS INSIGHT",
            f"""
            The largest performance category in the selected
            view is **{leader['Performance_Category']}**,
            representing **{leader['Students']:,.0f}** students.

            Very Good and Good categories together represent
            **{share:.1f}%** of the displayed records.
            """
        )


# ============================================================
# PAGE 1: DEGREE MARKET
# ============================================================

elif selected_page == "01 | Degrees":

    st.markdown("#### 01 | PROGRAMME MARKET ANALYSIS")

    st.title(
        "Which academic programmes attract the most students?"
    )

    st.caption(
        "Analyse programme popularity, student concentration "
        "and comparative academic outcomes."
    )

    st.divider()

    st.subheader(
        "Where is student enrolment concentrated?"
    )

    degree_view = enrolment_filters(
        degree,
        "degree",
        "Students",
        "degree_enrolment",
        "Degree enrolment"
    )

    if not degree_view.empty:

        fig = px.treemap(
            degree_view,
            path=["degree"],
            values="Students",
            title="Academic Programme Market Share",
            color="Students",
            color_continuous_scale=[
                "#EAE5F8",
                "#B8C9EA",
                "#A9DDCF",
                "#F5D6DC"
            ]
        )

        fig.update_traces(
            textinfo="label+value+percent root"
        )

        fig.update_layout(
            coloraxis_showscale=False
        )

        show(fig)

        leader = degree_view.sort_values(
            "Students",
            ascending=False
        ).iloc[0]

        insight(
            "PROGRAMME DEMAND INSIGHT",
            f"""
            **{leader['degree']}** has the highest student
            representation among the selected degrees,
            with **{leader['Students']:,.0f}** students.
            """
        )

    else:
        st.info("No degree data matches the selected filters.")

    st.divider()

    st.subheader(
        "Do the most popular degrees also perform well?"
    )

    if "Avg_Marks" in degree.columns:

        degree_perf_view = performance_filters(
            degree,
            "degree",
            "degree_performance",
            "Degree performance"
        )

        if not degree_perf_view.empty:

            show(
                dot_h(
                    degree_perf_view,
                    "degree",
                    "Average Marks Across Selected Degrees",
                    LAVENDER,
                    overall
                )
            )

        else:
            st.info("No degree performance data matches these filters.")

    insight(
        "MANAGEMENT TAKEAWAY",
        """
        Degree distribution helps identify academic programmes
        with stronger student representation.

        Comparing programme enrolment with average marks
        provides a broader perspective on programme positioning.
        """
    )


# ============================================================
# PAGE 2: SPECIALIZATION TRENDS
# ============================================================

elif selected_page == "02 | Specializations":

    st.markdown("#### 02 | SPECIALIZATION MARKET ANALYSIS")

    st.title(
        "Where are students concentrating their academic interests?"
    )

    st.caption(
        "Understand specialization preferences and identify "
        "the most represented fields of study."
    )

    st.divider()

    st.subheader(
        "Which specializations attract the highest enrolment?"
    )

    with st.expander(
        "⚙️ Specialization filters",
        expanded=True
    ):

        options = sorted(
            spec["specialization"].dropna().astype(str).unique().tolist()
        )

        c1, c2 = st.columns(2)

        with c1:
            selected_spec = st.multiselect(
                "Select specializations",
                options,
                default=options,
                key="spec_selected"
            )

        with c2:
            include_na = st.checkbox(
                "Include N/A specializations",
                value=True,
                key="spec_na"
            )

        c3, c4 = st.columns(2)

        with c3:
            spec_min = st.number_input(
                "Minimum enrolment",
                min_value=0,
                value=0,
                step=100,
                key="spec_min"
            )

        with c4:
            spec_top = st.selectbox(
                "Number of results",
                [5, 8, 10, 15, 20],
                index=1,
                key="spec_top"
            )

        spec_sort = st.selectbox(
            "Sort by",
            ["Student enrolment", "Alphabetical order"],
            key="spec_sort"
        )

    sp = spec[
        spec["specialization"].astype(str).isin(selected_spec)
    ].copy()

    if not include_na:

        sp = sp[
            sp["specialization"].astype(str) != "N/A"
        ]

    sp["Students"] = pd.to_numeric(
        sp["Students"],
        errors="coerce"
    )

    sp = sp.dropna(subset=["Students"])
    sp = sp[sp["Students"] >= spec_min]

    if spec_sort == "Alphabetical order":
        sp = sp.sort_values("specialization")
    else:
        sp = sp.sort_values("Students", ascending=False)

    sp = sp.head(spec_top)

    if not sp.empty:

        fig = px.pie(
            sp,
            names="specialization",
            values="Students",
            hole=0.58,
            title="Specialization Market Composition",
            color_discrete_sequence=PALETTE
        )

        fig.update_traces(
            textinfo="label+percent",
            textposition="outside",
            marker=dict(
                line=dict(color=WHITE, width=2)
            )
        )

        show(fig)

        leader = sp.sort_values(
            "Students",
            ascending=False
        ).iloc[0]

        share = (
            leader["Students"] / sp["Students"].sum() * 100
        )

        insight(
            "SPECIALIZATION INSIGHT",
            f"""
            **{leader['specialization']}** has the highest
            student representation among the displayed
            specializations, with **{leader['Students']:,.0f}**
            students.

            It represents **{share:.2f}%** of the displayed
            specialization enrolment.
            """
        )

    else:
        st.info("No specialization data matches these filters.")

    st.divider()

    st.subheader(
        "What does specialization distribution indicate?"
    )

    if not sp.empty:

        st.metric(
            "Specializations Displayed",
            f"{len(sp):,}"
        )

    insight(
        "MANAGEMENT TAKEAWAY",
        """
        Specialization data helps institutions identify
        areas of stronger academic interest.

        These insights can support programme planning,
        portfolio evaluation and academic positioning.
        """
    )


# ============================================================
# PAGE 3: INSTITUTIONAL ANALYSIS
# ============================================================

elif selected_page == "03 | Universities":

    st.markdown("#### 03 | INSTITUTIONAL BENCHMARKING")

    st.title(
        "Which institutions lead in enrolment and academic performance?"
    )

    st.caption(
        "Compare institutional student representation "
        "and benchmark academic results."
    )

    st.divider()

    st.subheader(
        "Which universities have the largest student populations?"
    )

    uni_view = enrolment_filters(
        uni,
        "university_name",
        "Students",
        "uni_enrolment",
        "University enrolment"
    )

    if not uni_view.empty:

        show(
            bar_h(
                uni_view,
                "Students",
                "university_name",
                "University Enrolment Distribution",
                PEACH
            )
        )

    else:
        st.info("No university data matches these filters.")

    st.divider()

    st.subheader(
        "Which universities demonstrate stronger academic performance?"
    )

    uni_perf_view = performance_filters(
        uni,
        "university_name",
        "university_performance",
        "University performance"
    )

    if not uni_perf_view.empty:

        radar_data = uni_perf_view.sort_values(
            "Avg_Marks",
            ascending=False
        ).head(10)

        fig = go.Figure()

        fig.add_trace(
            go.Scatterpolar(
                r=radar_data["Avg_Marks"].tolist(),
                theta=radar_data["university_name"].tolist(),
                fill="toself",
                fillcolor="rgba(168,197,232,0.35)",
                line=dict(
                    color="#9BADD9",
                    width=3
                ),
                marker=dict(
                    color="#B5E2D2",
                    size=9
                ),
                name="Average Marks"
            )
        )

        fig.update_layout(
            title="University Academic Performance Radar",
            polar=dict(
                bgcolor=WHITE,
                radialaxis=dict(
                    visible=True,
                    gridcolor="#E8E4F3"
                ),
                angularaxis=dict(
                    gridcolor="#E8E4F3"
                )
            ),
            showlegend=False
        )

        show(fig)

    else:
        st.info("No university performance data matches these filters.")

    st.divider()

    st.subheader(
        "How does a selected university compare with its peers?"
    )

    names = sorted(
        uni["university_name"].dropna().astype(str).unique().tolist()
    )

    if names:

        choice = st.selectbox(
            "Select a university",
            names,
            key="selected_university"
        )

        row = uni[
            uni["university_name"].astype(str) == choice
        ].iloc[0]

        row_avg = float(row["Avg_Marks"])

        eligible_uni = uni.copy()

        eligible_uni["Students"] = pd.to_numeric(
            eligible_uni["Students"],
            errors="coerce"
        )

        eligible_uni["Avg_Marks"] = pd.to_numeric(
            eligible_uni["Avg_Marks"],
            errors="coerce"
        )

        eligible_uni = eligible_uni[
            eligible_uni["Students"] >= MIN_COUNT
        ].dropna(subset=["Avg_Marks"])

        peer_avg = (
            eligible_uni["Avg_Marks"].mean()
            if not eligible_uni.empty else np.nan
        )

        percentile = (
            np.mean(eligible_uni["Avg_Marks"] < row_avg) * 100
            if not eligible_uni.empty else np.nan
        )

        m1, m2, m3 = st.columns(3)

        m1.metric(
            "Selected University Average",
            f"{row_avg:.2f}"
        )

        m2.metric(
            "Eligible University Average",
            f"{peer_avg:.2f}" if pd.notna(peer_avg) else "N/A"
        )

        m3.metric(
            "Performance Percentile",
            f"{percentile:.1f}%" if pd.notna(percentile) else "N/A"
        )

        if not eligible_uni.empty:

            fig = px.histogram(
                eligible_uni,
                x="Avg_Marks",
                nbins=15,
                title="Average Marks Across Eligible Universities",
                color_discrete_sequence=[BLUE]
            )

            fig.add_vline(
                x=row_avg,
                line_color=BLUSH,
                line_width=4,
                annotation_text="Selected University"
            )

            show(fig)

            insight(
                "INSTITUTIONAL BENCHMARKING INSIGHT",
                f"""
                **{choice}** has **{int(row['Students']):,}**
                student records.

                Its average academic score is **{row_avg:.2f}**,
                compared with **{peer_avg:.2f}** for eligible
                universities.

                Its score is higher than **{percentile:.1f}%**
                of the eligible university comparison group.
                """
            )

    insight(
        "MANAGEMENT TAKEAWAY",
        """
        Institutional benchmarking helps identify differences
        in student representation and academic outcomes.
        """
    )


# ============================================================
# PAGE 4: GEOGRAPHICAL MARKETS
# ============================================================

elif selected_page == "04 | Countries":

    st.markdown("#### 04 | GEOGRAPHICAL MARKET ANALYSIS")

    st.title(
        "Which countries represent the largest student markets?"
    )

    st.caption(
        "Explore geographical student concentration "
        "and compare academic outcomes across countries."
    )

    st.divider()

    st.subheader(
        "Where is the highest concentration of students?"
    )

    country_view = enrolment_filters(
        country,
        "country",
        "Students",
        "country_enrolment",
        "Country enrolment"
    )

    if not country_view.empty:

        show(
            bar_h(
                country_view,
                "Students",
                "country",
                "Country Student Enrolment",
                BUTTER
            )
        )

    else:
        st.info("No country data matches these filters.")

    st.divider()

    st.subheader(
        "How do academic outcomes differ across countries?"
    )

    country_perf_view = performance_filters(
        country,
        "country",
        "country_performance",
        "Country performance"
    )

    if not country_perf_view.empty:

        area_data = country_perf_view.sort_values(
            "Avg_Marks",
            ascending=True
        ).copy()

        fig = px.area(
            area_data,
            x="country",
            y="Avg_Marks",
            title="Academic Performance Across Countries",
            markers=True,
            color_discrete_sequence=[BLUE]
        )

        fig.update_traces(
            fill="tozeroy",
            line=dict(width=3),
            fillcolor="rgba(168,197,232,0.35)"
        )

        fig.update_layout(
            xaxis_title="Country",
            yaxis_title="Average Academic Marks"
        )

        show(fig)

        min_avg = area_data["Avg_Marks"].min()
        max_avg = area_data["Avg_Marks"].max()

        m1, m2, m3 = st.columns(3)

        m1.metric(
            "Countries Compared",
            f"{len(area_data):,}"
        )

        m2.metric(
            "Highest Average",
            f"{max_avg:.2f}"
        )

        m3.metric(
            "Average Score Gap",
            f"{max_avg-min_avg:.2f}"
        )

        insight(
            "GEOGRAPHICAL INSIGHT",
            f"""
            Among the selected countries, average marks range
            from **{min_avg:.2f}** to **{max_avg:.2f}**.

            This represents a difference of
            **{max_avg-min_avg:.2f}** marks.
            """
        )

    else:
        st.info("No country performance data matches these filters.")

    insight(
        "MANAGEMENT TAKEAWAY",
        """
        Geographical student concentration helps identify
        markets with stronger representation.

        Academic score comparisons provide additional context
        when evaluating country-level differences.
        """
    )


# ============================================================
# PAGE 5: COURSE PORTFOLIO
# ============================================================

elif selected_page == "05 | Courses":

    st.markdown("#### 05 | COURSE PORTFOLIO ANALYSIS")

    st.title(
        "Which courses drive enrolment and academic outcomes?"
    )

    st.caption(
        "Identify popular courses and compare their "
        "academic performance."
    )

    st.divider()

    st.subheader(
        "Which courses attract the highest enrolment?"
    )

    course_view = enrolment_filters(
        course,
        "course_name",
        "Enrolments",
        "course_enrolment",
        "Course enrolment"
    )

    if not course_view.empty:

        fig = px.bar(
            course_view.sort_values(
                "Enrolments",
                ascending=False
            ),
            x="course_name",
            y="Enrolments",
            text="Enrolments",
            title="Course Enrolment Distribution",
            color_discrete_sequence=[LAVENDER]
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(
            xaxis_title="",
            yaxis_title="Course Enrolments"
        )

        show(fig)

    else:
        st.info("No course enrolment data matches these filters.")

    st.divider()

    st.subheader(
        "Which courses demonstrate stronger academic outcomes?"
    )

    # Support either original average-mark column name

    avg_col = (
        "Avg_Mark"
        if "Avg_Mark" in course.columns
        else "Avg_Marks"
    )

    with st.expander(
        "⚙️ Course performance filters",
        expanded=True
    ):

        course_options = sorted(
            course["course_name"].dropna().astype(str).unique().tolist()
        )

        c1, c2 = st.columns(2)

        with c1:
            selected_courses = st.multiselect(
                "Select courses",
                course_options,
                default=course_options,
                key="course_perf_selected"
            )

        with c2:
            course_min = st.number_input(
                "Minimum course enrolments",
                min_value=0,
                value=0,
                step=100,
                key="course_perf_min"
            )

        c3, c4 = st.columns(2)

        with c3:
            course_top = st.selectbox(
                "Number of results",
                [5, 10, 15, 20],
                index=1,
                key="course_perf_top"
            )

        with c4:
            course_ranking = st.selectbox(
                "Performance ranking",
                ["Highest marks first", "Lowest marks first"],
                key="course_perf_ranking"
            )

        marks = pd.to_numeric(
            course[avg_col],
            errors="coerce"
        ).dropna()

        low = float(marks.min()) if not marks.empty else 0.0
        high = float(marks.max()) if not marks.empty else 100.0

        course_range = st.slider(
            "Average marks range",
            min_value=low,
            max_value=high,
            value=(low, high),
            key="course_perf_range"
        )

    course_perf = course[
        course["course_name"].astype(str).isin(selected_courses)
    ].copy()

    course_perf["Enrolments"] = pd.to_numeric(
        course_perf["Enrolments"],
        errors="coerce"
    )

    course_perf["Avg_Mark"] = pd.to_numeric(
        course_perf[avg_col],
        errors="coerce"
    )

    course_perf = course_perf.dropna(
        subset=["Enrolments", "Avg_Mark"]
    )

    course_perf = course_perf[
        (course_perf["Enrolments"] >= course_min)
        & (course_perf["Avg_Mark"] >= course_range[0])
        & (course_perf["Avg_Mark"] <= course_range[1])
    ]

    course_perf = course_perf.sort_values(
        "Avg_Mark",
        ascending=(course_ranking == "Lowest marks first")
    ).head(course_top)

    if not course_perf.empty:

        fig = px.scatter(
            course_perf,
            x="Avg_Mark",
            y="Enrolments",
            size="Enrolments",
            color="Avg_Mark",
            hover_name="course_name",
            size_max=55,
            title="Course Performance vs Student Enrolment",
            color_continuous_scale=[
                "#D4C6EE",
                "#A8C5E8",
                "#B5E2D2"
            ],
            labels={
                "Avg_Mark": "Average Marks",
                "Enrolments": "Student Enrolment"
            }
        )

        fig.update_traces(
            marker=dict(
                opacity=0.75,
                line=dict(color=WHITE, width=1)
            )
        )

        show(fig)

        highest = course_perf.sort_values(
            "Avg_Mark",
            ascending=False
        ).iloc[0]

        lowest = course_perf.sort_values(
            "Avg_Mark",
            ascending=True
        ).iloc[0]

        insight(
            "COURSE PORTFOLIO INSIGHT",
            f"""
            Highest average score among the displayed courses:
            **{highest['course_name']}**
            ({highest['Avg_Mark']:.2f}).

            Lowest average score among the displayed courses:
            **{lowest['course_name']}**
            ({lowest['Avg_Mark']:.2f}).
            """
        )

    else:
        st.info("No course performance data matches these filters.")

    st.divider()

    insight(
        "MANAGEMENT TAKEAWAY",
        """
        Course enrolment provides an indication of course
        representation in the dataset.

        Comparing enrolment with average marks helps
        distinguish course popularity from academic outcomes.
        """
    )


# ============================================================
# 13. NATIVE STREAMLIT FOOTER
# NO HTML - NO CODE BOX
# ============================================================

st.divider()

with st.container(border=True):

    st.markdown(
        "### STUDENT INTELLIGENCE"
    )

    st.caption(
        "GLOBAL ACADEMIC & BUSINESS ANALYTICS"
    )

    st.caption(
        "Powered by PySpark | Streamlit | Plotly"
    )

    st.caption(
        "All figures are based on aggregated results "
        "from the original PySpark analysis."
    )
