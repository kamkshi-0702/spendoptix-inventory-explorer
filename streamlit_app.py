import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="SpendOptix | Inventory Explorer",
    page_icon="📡",
    layout="wide"
)

# ---------------- SPENDOPTIX DESIGN SYSTEM ----------------
st.markdown("""
<style>
.stApp {
    background: #F5F8FA;
    color: #153C3A;
    font-family: 'Inter', sans-serif;
}

.block-container {
    width: 100% !important;
    max-width: 1500px !important;
    padding: 2rem 1.5rem 3rem 1.5rem !important;
    margin: 0 auto !important;
    box-sizing: border-box !important;
}

[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #E5EDF0;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #003D36;
    font-weight: 700;
}

h1, h2, h3 {
    color: #003D36 !important;
    font-weight: 700 !important;
}

p, label {
    color: #365B58;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E4ECEF;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 3px 12px rgba(0, 61, 54, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #64817D !important;
    font-size: 14px;
}

[data-testid="stMetricValue"] {
    color: #003D36 !important;
    font-weight: 750;
}
/* Light inventory tables */
[data-testid="stDataFrame"] {
    background: #FFFFFF !important;
    border: 1px solid #E5EDF0 !important;
    border-radius: 12px !important;
}

[data-testid="stDataFrame"] [role="columnheader"] {
    background-color: #003D36 !important;
    color: #FFFFFF !important;
}

[data-testid="stDataFrame"] [role="gridcell"] {
    background-color: #FFFFFF !important;
    color: #365B58 !important;
}

.stButton > button {
    background: linear-gradient(110deg, #00B889, #168CF5);
    color: #FFFFFF !important;
    border: none;
    border-radius: 9px;
    padding: 0.55rem 1.2rem;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    box-shadow: 0 5px 15px rgba(0, 184, 137, 0.25);
    transform: translateY(-1px);
}

.stMultiSelect div[data-baseweb="select"],
.stSelectbox div[data-baseweb="select"] {
    background: #FFFFFF;
    border-radius: 9px;
}

.stSlider [data-baseweb="slider"] {
    color: #00B889;
}

[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #E5EDF0;
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E5EDF0;
    border-radius: 12px;
}

hr {
    border-color: #E5EDF0 !important;
}

[data-testid="stCaptionContainer"] {
    color: #718C88 !important;
}

[data-testid="stAlert"] {
    border-radius: 10px;
}

.stDownloadButton > button {
    background: #003D36;
    color: #FFFFFF !important;
    border-radius: 9px;
    border: none;
}

header[data-testid="stHeader"] {
    background: transparent;
}
/* SPENDOPTIX HERO HEADER */

.spendoptix-hero {
    background: linear-gradient(110deg, #003D36 0%, #075B50 100%);
    padding: 32px 38px;
    border-radius: 18px;
    margin-bottom: 28px;
    width: 100%;
    box-sizing: border-box;
}

.spendoptix-brand {
    color: #A8E9D7 !important;
    font-size: 17px !important;
    font-weight: 900 !important;
    letter-spacing: 3px !important;
    margin-bottom: 16px;
}

.spendoptix-title {
    color: #FFFFFF !important;
    font-size: 32px !important;
    font-weight: 750 !important;
    line-height: 1.2;
    margin-bottom: 10px;
}

.spendoptix-description {
    color: #C2DED8 !important;
    font-size: 12px !important;
    font-weight: 400 !important;
    line-height: 1.5;
}
</style>
""", unsafe_allow_html=True)


# -------------------- DATA + TRANSPARENT HEURISTIC MODEL --------------------

DATA_PATH = Path(__file__).parent / "inventory_sample_original.csv"

METROS = [
    "Mumbai", "Delhi NCR", "Bengaluru", "Hyderabad",
    "Chennai", "Pune", "Kolkata", "Ahmedabad"
]

LANGS = [
    "Hindi", "English", "Tamil", "Telugu", "Kannada",
    "Malayalam", "Bengali", "Marathi", "Gujarati",
    "Punjabi", "Odia"
]

CATEGORIES = [
    "Sports", "News", "Kids", "Entertainment", "Music",
    "Regional", "Finance", "Lifestyle", "Gaming",
    "Education", "Shopping", "Utilities"
]


@st.cache_data
def load_data():
    raw = pd.read_csv(DATA_PATH)
    raw.columns = [c.strip().lower() for c in raw.columns]

    raw["monthly_users"] = pd.to_numeric(
        raw["monthly_users"].astype(str).str.replace(",", "", regex=False),
        errors="coerce"
    )

    raw["cpm_inr"] = pd.to_numeric(
        raw["cpm_inr"],
        errors="coerce"
    )

    raw["users_was_missing"] = raw["monthly_users"].isna()
    raw["cpm_was_missing"] = raw["cpm_inr"].isna()

    raw["monthly_users"] = raw.groupby("type")["monthly_users"].transform(
        lambda col: col.fillna(col.median())
    )

    raw["cpm_inr"] = raw.groupby("type")["cpm_inr"].transform(
        lambda col: col.fillna(col.median())
    )

    raw["property_name"] = raw["property_name"].astype(str).str.strip()

    raw["type"] = (
        raw["type"]
        .astype(str)
        .str.strip()
        .str.upper()
        .replace({"WEB": "Web", "APP": "App"})
    )

    raw["canonical"] = (
        raw["property_name"]
        .str.lower()
        .str.replace(r"[^a-z0-9]", "", regex=True)
    )

    raw.loc[
        raw["canonical"].str.contains("jiohotstar"),
        "canonical"
    ] = "jiohotstar"

    raw.loc[
        raw["canonical"].str.contains("jiotv"),
        "canonical"
    ] = "jiotvplus"

    raw.loc[
        raw["canonical"].str.contains("zee5"),
        "canonical"
    ] = "zee5"

    raw["property_name"] = raw["canonical"].map({
        "jiohotstar": "JioHotstar",
        "jiotvplus": "JioTV+",
        "zee5": "ZEE5"
    }).fillna(raw["property_name"])

    raw = (
        raw.sort_values("monthly_users", ascending=False)
        .drop_duplicates(["canonical", "type"], keep="first")
    )

    return raw.reset_index(drop=True)


# Property-specific heuristic profiles.
# These are planning estimates, not audited publisher data.

PROFILE = {
    "jiohotstar": dict(
        cat=["Sports", "Entertainment", "Kids", "News"],
        lang=["Hindi", "English", "Tamil", "Telugu", "Kannada",
              "Malayalam", "Bengali", "Marathi"],
        plat=["Android", "iOS", "CTV/Smart TV"],
        media=["Video"],
        gender=[54, 43, 3],
        age=[24, 38, 22, 11, 5],
        income=[14, 26, 32, 19, 9],
        metro=.39,
        affinity=["Cricket fans", "Movie buffs", "Young families"]
    ),

    "dramaboxstreamdramashorts": dict(
        cat=["Entertainment", "Lifestyle"],
        lang=["Hindi", "English"],
        plat=["Android", "iOS"],
        media=["Video"],
        gender=[42, 54, 4],
        age=[38, 37, 15, 7, 3],
        income=[8, 20, 34, 25, 13],
        metro=.32,
        affinity=["Short-video viewers", "Drama fans"]
    ),

    "hindinewsaajtaklivetvapp": dict(
        cat=["News", "Regional"],
        lang=["Hindi"],
        plat=["Android", "iOS"],
        media=["Video", "Display"],
        gender=[67, 30, 3],
        age=[13, 29, 27, 18, 11],
        income=[9, 21, 34, 23, 11],
        metro=.30,
        affinity=["News readers", "Current affairs"]
    ),

    "zee5moviestvshowsseries": dict(
        cat=["Entertainment", "Regional", "Kids", "Music"],
        lang=["Hindi", "English", "Tamil", "Telugu", "Kannada",
              "Malayalam", "Bengali", "Marathi"],
        plat=["Android", "iOS", "CTV/Smart TV"],
        media=["Video"],
        gender=[55, 42, 3],
        age=[23, 37, 23, 12, 5],
        income=[12, 24, 34, 20, 10],
        metro=.34,
        affinity=["Movie buffs", "Regional entertainment"]
    ),

    "vikiasian dramasmovies": dict(
        cat=["Entertainment"],
        lang=["English", "Hindi"],
        plat=["Android", "iOS", "Web"],
        media=["Video", "Display"],
        gender=[30, 67, 3],
        age=[35, 39, 16, 7, 3],
        income=[20, 31, 28, 14, 7],
        metro=.58,
        affinity=["Drama fans", "K-drama fans"]
    ),

    "jiotvpluslivetvotts": dict(
        cat=["Entertainment", "News", "Sports", "Regional"],
        lang=["Hindi", "English", "Tamil", "Telugu", "Kannada",
              "Malayalam", "Bengali", "Marathi"],
        plat=["Android", "iOS", "CTV/Smart TV"],
        media=["Video"],
        gender=[58, 39, 3],
        age=[19, 34, 25, 15, 7],
        income=[10, 22, 34, 23, 11],
        metro=.32,
        affinity=["TV viewers", "Sports fans"]
    ),

    "sunnxtlivetvmovies": dict(
        cat=["Entertainment", "Regional", "Music"],
        lang=["Tamil", "Telugu", "Kannada", "Malayalam"],
        plat=["Android", "iOS", "CTV/Smart TV"],
        media=["Video"],
        gender=[53, 44, 3],
        age=[20, 36, 25, 13, 6],
        income=[11, 22, 33, 22, 12],
        metro=.35,
        affinity=["South Indian content", "Movie buffs"]
    ),

    "plexfindmovies tvshows": dict(
        cat=["Entertainment", "Lifestyle"],
        lang=["English", "Hindi"],
        plat=["Android", "iOS", "Web", "CTV/Smart TV"],
        media=["Video", "Display"],
        gender=[59, 38, 3],
        age=[20, 34, 25, 14, 7],
        income=[25, 32, 25, 12, 6],
        metro=.62,
        affinity=["Movie buffs", "Tech enthusiasts"]
    ),

    "sodareelsdramashow": dict(
        cat=["Entertainment"],
        lang=["Hindi", "English"],
        plat=["Android", "iOS"],
        media=["Video"],
        gender=[42, 54, 4],
        age=[40, 35, 15, 7, 3],
        income=[7, 19, 34, 26, 14],
        metro=.30,
        affinity=["Short drama viewers"]
    ),

    "fundramawatchshortdramas": dict(
        cat=["Entertainment"],
        lang=["Hindi", "English"],
        plat=["Android", "iOS"],
        media=["Video"],
        gender=[43, 53, 4],
        age=[39, 35, 16, 7, 3],
        income=[7, 19, 34, 26, 14],
        metro=.29,
        affinity=["Short drama viewers"]
    ),

    "moneycontrolcom": dict(
        cat=["Finance", "News"],
        lang=["English", "Hindi"],
        plat=["Web", "Android", "iOS"],
        media=["Display", "Video"],
        gender=[70, 27, 3],
        age=[12, 34, 29, 17, 8],
        income=[28, 32, 23, 11, 6],
        metro=.58,
        affinity=["Investors", "Business decision makers", "Auto intenders"]
    ),

    "newsbytesappcom": dict(
        cat=["News", "Lifestyle"],
        lang=["English", "Hindi"],
        plat=["Web", "Android", "iOS"],
        media=["Display", "Video"],
        gender=[58, 39, 3],
        age=[28, 38, 19, 10, 5],
        income=[14, 27, 31, 19, 9],
        metro=.43,
        affinity=["News readers", "Young professionals"]
    ),

    "cricbuzzcom": dict(
        cat=["Sports", "News"],
        lang=["English", "Hindi"],
        plat=["Web", "Android", "iOS"],
        media=["Display", "Video"],
        gender=[78, 19, 3],
        age=[29, 36, 20, 10, 5],
        income=[14, 27, 31, 19, 9],
        metro=.46,
        affinity=["Cricket fans", "Fantasy sports fans"]
    ),

    "navbharat timestimesofindia": dict(
        cat=["News", "Regional"],
        lang=["Hindi"],
        plat=["Web", "Android", "iOS"],
        media=["Display", "Video"],
        gender=[68, 29, 3],
        age=[14, 29, 27, 18, 10],
        income=[9, 21, 33, 24, 11],
        metro=.31,
        affinity=["Hindi news readers"]
    ),

    "learncbsein": dict(
        cat=["Education"],
        lang=["English", "Hindi"],
        plat=["Web", "Android"],
        media=["Display"],
        gender=[52, 45, 3],
        age=[35, 38, 17, 7, 3],
        income=[12, 25, 32, 20, 11],
        metro=.38,
        affinity=["Students", "Parents", "Exam preparation"]
    ),

    "hindustantimescom": dict(
        cat=["News", "Lifestyle"],
        lang=["English", "Hindi"],
        plat=["Web", "Android", "iOS"],
        media=["Display", "Video"],
        gender=[65, 32, 3],
        age=[17, 33, 26, 16, 8],
        income=[20, 30, 27, 15, 8],
        metro=.55,
        affinity=["News readers", "Urban professionals"]
    ),

    "livehindustancom": dict(
        cat=["News", "Regional"],
        lang=["Hindi"],
        plat=["Web", "Android", "iOS"],
        media=["Display", "Video"],
        gender=[69, 28, 3],
        age=[14, 29, 27, 18, 12],
        income=[8, 20, 33, 25, 12],
        metro=.30,
        affinity=["Hindi news readers"]
    ),

    "jagrancom": dict(
        cat=["News", "Regional"],
        lang=["Hindi"],
        plat=["Web", "Android", "iOS"],
        media=["Display", "Video"],
        gender=[70, 27, 3],
        age=[13, 28, 27, 19, 13],
        income=[8, 20, 33, 25, 14],
        metro=.29,
        affinity=["Hindi news readers"]
    ),

    "eenadunet": dict(
        cat=["News", "Regional"],
        lang=["Telugu"],
        plat=["Web", "Android", "iOS"],
        media=["Display", "Video"],
        gender=[67, 30, 3],
        age=[16, 30, 26, 17, 11],
        income=[9, 21, 33, 24, 13],
        metro=.34,
        affinity=["Telugu news readers"]
    ),

    "aajtak in": dict(
        cat=["News", "Regional"],
        lang=["Hindi"],
        plat=["Web", "Android", "iOS"],
        media=["Display", "Video"],
        gender=[67, 30, 3],
        age=[15, 30, 27, 17, 11],
        income=[9, 21, 34, 24, 12],
        metro=.32,
        affinity=["Hindi news readers", "Current affairs"]
    )
}

# -------------------- PROFILE FALLBACKS --------------------

def get_profile(row):
    key = row["canonical"]

    if key in PROFILE:
        return PROFILE[key]

    # Conservative fallback for properties without a defined profile.
    # Estimated values are explicitly marked as assumptions.
    media_type = str(row["type"]).lower()

    if "ctv" in media_type or "ott" in media_type:
        platforms = ["CTV/Smart TV", "Android", "iOS"]
        media = ["Video"]
    elif "web" in media_type:
        platforms = ["Web", "Android", "iOS"]
        media = ["Display", "Video"]
    else:
        platforms = ["Android", "iOS"]
        media = ["Display", "Video"]

    return {
        "cat": ["Entertainment", "Lifestyle"],
        "lang": ["Hindi", "English"],
        "plat": platforms,
        "media": media,
        "gender": [48, 49, 3],
        "age": [25, 35, 22, 12, 6],
        "income": [12, 24, 32, 21, 11],
        "metro": 0.35,
        "affinity": ["General digital audience"]
    }


def enrich_data(df):
    enriched = df.copy()

    profiles = enriched.apply(get_profile, axis=1)

    enriched["categories"] = profiles.apply(lambda p: p["cat"])
    enriched["languages"] = profiles.apply(lambda p: p["lang"])
    enriched["platforms"] = profiles.apply(lambda p: p["plat"])
    enriched["media_formats"] = profiles.apply(lambda p: p["media"])
    enriched["gender_split"] = profiles.apply(lambda p: p["gender"])
    enriched["age_split"] = profiles.apply(lambda p: p["age"])
    enriched["income_split"] = profiles.apply(lambda p: p["income"])
    enriched["metro_share"] = profiles.apply(lambda p: p["metro"])
    enriched["affinities"] = profiles.apply(lambda p: p["affinity"])

    enriched["women_share"] = enriched["gender_split"].apply(
        lambda x: x[1] / 100
    )

    enriched["age_25_34_share"] = enriched["age_split"].apply(
        lambda x: x[1] / 100
    )

    enriched["estimated_target_share"] = (
        enriched["women_share"] *
        enriched["age_25_34_share"] *
        enriched["metro_share"]
    )

    enriched["estimated_target_reach"] = (
        enriched["monthly_users"] *
        enriched["estimated_target_share"]
    )

    enriched["profile_confidence"] = enriched["canonical"].apply(
        lambda x: "Medium" if x in PROFILE else "Low"
    )

    enriched["data_quality"] = enriched.apply(
        lambda row: (
            "Review"
            if row["users_was_missing"] or row["cpm_was_missing"]
            else "Complete"
        ),
        axis=1
    )

    return enriched


# -------------------- LOAD APPLICATION DATA --------------------

try:
    base_df = load_data()
    df = enrich_data(base_df)

except FileNotFoundError:
    st.error(
        "Could not find inventory_sample_original.csv. "
        "Place the CSV file in the same folder as streamlit_app.py."
    )
    st.stop()

except Exception as exc:
    st.error(f"Unable to load inventory data: {exc}")
    st.stop()


# -------------------- HEADER --------------------

# -------------------- HEADER --------------------

st.markdown("""
<div class="spendoptix-hero">
    <div class="spendoptix-brand">
        SPENDOPTIX · INVENTORY INTELLIGENCE
    </div>
    <div class="spendoptix-title">
        Discover your next media opportunity.
    </div>
    <div class="spendoptix-description">
        Explore premium Indian digital inventory and build smarter audience-led media plans.
    </div>
</div>
""", unsafe_allow_html=True)


# -------------------- SIDEBAR FILTERS --------------------

st.sidebar.markdown(
    "## :material/filter_alt: Filters"
)

st.sidebar.caption(
    "Refine inventory to match your campaign objectives."
)

st.sidebar.divider()
with st.sidebar:
    selected_types = st.multiselect(
        "Inventory type",
        sorted(df["type"].dropna().unique()),
        default=sorted(df["type"].dropna().unique())
    )

    selected_categories = st.multiselect(
        "Content categories",
        CATEGORIES,
        default=[]
    )

    selected_languages = st.multiselect(
        "Languages",
        LANGS,
        default=[]
    )

    selected_formats = st.multiselect(
        "Media formats",
        ["Video", "Display", "Audio"],
        default=[]
    )

    selected_platforms = st.multiselect(
        "Platforms",
        ["Android", "iOS", "Web", "CTV/Smart TV"],
        default=[]
    )

    selected_metros = st.multiselect(
        "Geography",
        METROS,
        default=[]
    )

    cpm_range = st.slider(
        "Floor CPM (₹)",
        min_value=0,
        max_value=int(max(500, df["cpm_inr"].max() + 10)),
        value=(0, 250),
        step=5
    )

    min_reach = st.number_input(
        "Minimum monthly users",
        min_value=0,
        value=0,
        step=100000
    )

    st.divider()

    st.caption("Campaign planning assumptions")

    target_gender = st.selectbox(
        "Gender",
        ["All", "Women", "Men"]
    )

    target_age = st.selectbox(
        "Age group",
        ["All", "18–24", "25–34", "35–44", "45–54", "55+"]
    )

    st.caption(
        "Audience profile estimates are directional assumptions, "
        "not verified publisher-level audience measurements."
    )


# -------------------- APPLY FILTERS --------------------

filtered = df.copy()

if selected_types:
    filtered = filtered[filtered["type"].isin(selected_types)]
else:
    filtered = filtered.iloc[0:0]

if selected_categories:
    filtered = filtered[
        filtered["categories"].apply(
            lambda values: any(x in values for x in selected_categories)
        )
    ]

if selected_languages:
    filtered = filtered[
        filtered["languages"].apply(
            lambda values: any(x in values for x in selected_languages)
        )
    ]

if selected_formats:
    filtered = filtered[
        filtered["media_formats"].apply(
            lambda values: any(x in values for x in selected_formats)
        )
    ]

if selected_platforms:
    filtered = filtered[
        filtered["platforms"].apply(
            lambda values: any(x in values for x in selected_platforms)
        )
    ]

if selected_metros:
    # Metro availability is represented as an estimated metro share.
    # The selected cities are not individually measured in the sample CSV.
    filtered = filtered[filtered["metro_share"] > 0]

filtered = filtered[
    (filtered["cpm_inr"] >= cpm_range[0]) &
    (filtered["cpm_inr"] <= cpm_range[1]) &
    (filtered["monthly_users"] >= min_reach)
]


# -------------------- AUDIENCE TARGET ESTIMATION --------------------

def calculate_target_share(row):
    gender_share = 1.0
    age_share = 1.0

    if target_gender == "Women":
        gender_share = row["gender_split"][1] / 100

    elif target_gender == "Men":
        gender_share = row["gender_split"][0] / 100

    if target_age != "All":
        age_map = {
            "18–24": 0,
            "25–34": 1,
            "35–44": 2,
            "45–54": 3,
            "55+": 4
        }

        age_share = row["age_split"][age_map[target_age]] / 100

    return gender_share * age_share * row["metro_share"]


filtered["target_share"] = filtered.apply(
    calculate_target_share,
    axis=1
)

filtered["target_reach"] = (
    filtered["monthly_users"] *
    filtered["target_share"]
)


# -------------------- TOP-LEVEL METRICS --------------------

st.markdown("### INVENTORY OVERVIEW")

if filtered.empty:
    st.warning(
        "No inventory matches these filters. "
        "Try widening your CPM range or removing a filter."
    )

    st.stop()

total_properties = len(filtered)
total_monthly_users = filtered["monthly_users"].sum()
average_cpm = filtered["cpm_inr"].mean()
estimated_target_reach = filtered["target_reach"].sum()

m1, m2, m3, m4 = st.columns(4, gap="small")

m1.metric(
    "Available properties",
    f"{total_properties:,}"
)

m2.metric(
    "Combined monthly users",
    f"{total_monthly_users / 1_000_000:.2f}M"
)

m3.metric(
    "Average floor CPM",
    f"₹{average_cpm:.0f}"
)

m4.metric(
    "Estimated target reach",
    f"{estimated_target_reach / 1_000_000:.2f}M"
)

st.caption(
    "Combined monthly users and estimated target reach are summed "
    "across properties. Audiences may overlap, so these are not "
    "deduplicated unique-person reach figures."
)


# -------------------- INVENTORY TABLE --------------------

st.divider()

st.markdown("### EXPLORE INVENTORY")

st.caption(
    "Compare available properties, their monthly users, floor CPM "
    "and estimated audience fit."
)

table_df = filtered[
    [
        "property_name",
        "type",
        "monthly_users",
        "cpm_inr",
        "target_reach",
        "profile_confidence",
        "data_quality"
    ]
].copy()

table_df = table_df.rename(columns={
    "property_name": "Property",
    "type": "Inventory type",
    "monthly_users": "Monthly users",
    "cpm_inr": "Floor CPM (₹)",
    "target_reach": "Estimated target reach",
    "profile_confidence": "Profile confidence",
    "data_quality": "Data quality"
})

table_df["Monthly users"] = table_df["Monthly users"].round(0)
table_df["Estimated target reach"] = (
    table_df["Estimated target reach"].round(0)
)

styled_table = table_df.style.set_table_styles([
    {
        "selector": "th",
        "props": [
            ("background-color", "#003D36"),
            ("color", "white"),
            ("font-weight", "600"),
            ("padding", "12px"),
            ("text-align", "left")
        ]
    },
    {
        "selector": "td",
        "props": [
            ("padding", "11px"),
            ("color", "#365B58"),
            ("border-bottom", "1px solid #E5EDF0")
        ]
    }
])

st.dataframe(
    table_df,
    use_container_width=True,
    hide_index=True,
    height=430,
    column_config={
    "Property": st.column_config.TextColumn(
        "Property", width="medium"
    ),
    "Inventory type": st.column_config.TextColumn(
        "Inventory type", width="small"
    ),
    "Monthly users": st.column_config.NumberColumn(
        "Monthly users",
        format="localized",
        width="medium"
    ),
    "Floor CPM (₹)": st.column_config.NumberColumn(
        "Floor CPM (₹)",
        format="₹%.0f",
        width="small"
    ),
    "Estimated target reach": st.column_config.NumberColumn(
        "Estimated target reach",
        format="localized",
        width="medium"
    ),
    "Profile confidence": st.column_config.TextColumn(
        "Profile confidence", width="small"
    ),
    "Data quality": st.column_config.TextColumn(
        "Data quality", width="small"
    )
}
)

csv_export = filtered.drop(
    columns=[
        "gender_split",
        "age_split",
        "income_split"
    ],
    errors="ignore"
).to_csv(index=False).encode("utf-8")

st.download_button(
    "Export filtered inventory",
    data=csv_export,
    file_name="spendoptix_filtered_inventory.csv",
    mime="text/csv"
)


# -------------------- SORTED INVENTORY --------------------

st.markdown("### SORT INVENTORY")

sort_options = {
    "Highest monthly users": ("monthly_users", False),
    "Lowest floor CPM": ("cpm_inr", True),
    "Highest target reach": ("target_reach", False),
    "Lowest target reach": ("target_reach", True)
}

sort_choice = st.selectbox(
    "Sort by",
    list(sort_options.keys())
)

sort_column, ascending = sort_options[sort_choice]

sorted_df = filtered.sort_values(
    sort_column,
    ascending=ascending
)

st.dataframe(
    sorted_df[
        [
            "property_name",
            "type",
            "monthly_users",
            "cpm_inr",
            "target_reach"
        ]
    ].rename(columns={
        "property_name": "Property",
        "type": "Type",
        "monthly_users": "Monthly users",
        "cpm_inr": "Floor CPM (₹)",
        "target_reach": "Estimated target reach"
    }),
    use_container_width=True,
    hide_index=True
)

# -------------------- INVENTORY ANALYTICS --------------------

st.divider()
st.markdown("### INVENTORY INSIGHTS")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("#### Inventory by type")

    type_counts = (
        filtered.groupby("type")
        .size()
        .reset_index(name="Properties")
    )

    fig_type = px.pie(
        type_counts,
        names="type",
        values="Properties",
        hole=0.65,
        color_discrete_sequence=[
            "#003D36",
            "#00B889",
            "#168CF5",
            "#A8C5DF"
        ]
    )

    fig_type.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=15, b=15, l=15, r=15),
        legend_title_text=""
    )

    st.plotly_chart(fig_type, use_container_width=True)


with chart_col2:
    st.markdown("#### Floor CPM distribution")

    fig_cpm = px.histogram(
        filtered,
        x="cpm_inr",
        nbins=12,
        labels={"cpm_inr": "Floor CPM (₹)"},
        color_discrete_sequence=["#00B889"]
    )

    fig_cpm.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=15, b=15, l=15, r=15),
        xaxis_title="Floor CPM (₹)",
        yaxis_title="Number of properties"
    )

    st.plotly_chart(fig_cpm, use_container_width=True)


# -------------------- TOP INVENTORY --------------------

st.markdown("#### Highest estimated target reach")

top_reach = (
    filtered.sort_values(
        "target_reach",
        ascending=False
    )
    .head(10)
)

fig_reach = px.bar(
    top_reach,
    x="target_reach",
    y="property_name",
    orientation="h",
    labels={
        "target_reach": "Estimated target reach",
        "property_name": "Property"
    },
    color="target_reach",
    color_continuous_scale=[
        "#A8C5DF",
        "#168CF5",
        "#00B889"
    ]
)

fig_reach.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    yaxis={"categoryorder": "total ascending"},
    coloraxis_showscale=False,
    margin=dict(t=15, b=15, l=15, r=15)
)

st.plotly_chart(fig_reach, use_container_width=True)


# -------------------- PROPERTY DETAIL VIEW --------------------

st.divider()
st.markdown("### PROPERTY INTELLIGENCE")

selected_property = st.selectbox(
    "Select a property to explore",
    sorted(filtered["property_name"].unique())
)

property_rows = filtered[
    filtered["property_name"] == selected_property
]

if not property_rows.empty:

    property_row = property_rows.iloc[0]

    profile = get_profile(property_row)

    st.markdown(
        f"""
        <div style="
            background: white;
            border: 1px solid #E5EDF0;
            border-radius: 15px;
            padding: 22px;
            margin: 12px 0;
        ">
            <div style="
                color: #718C88;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1.5px;
            ">
                SELECTED INVENTORY
            </div>
            <div style="
                color: #003D36;
                font-size: 25px;
                font-weight: 750;
                margin-top: 6px;
            ">
                {property_row['property_name']}
            </div>
            <div style="
                color: #64817D;
                font-size: 13px;
                margin-top: 5px;
            ">
                {property_row['type']} ·
                {property_row['profile_confidence']} confidence profile
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    detail1, detail2, detail3 = st.columns(3)

    detail1.metric(
        "Monthly users",
        f"{property_row['monthly_users']:,.0f}"
    )

    detail2.metric(
        "Floor CPM",
        f"₹{property_row['cpm_inr']:.0f}"
    )

    detail3.metric(
        "Estimated target reach",
        f"{property_row['target_reach']:,.0f}"
    )

    st.markdown("#### INVENTORY CHARACTERISTICS")

    dcol1, dcol2 = st.columns(2)

    with dcol1:
        st.markdown("**Content categories**")
        st.write(", ".join(profile["cat"]))

        st.markdown("**Languages**")
        st.write(", ".join(profile["lang"]))

        st.markdown("**Platforms**")
        st.write(", ".join(profile["plat"]))

    with dcol2:
        st.markdown("**Media formats**")
        st.write(", ".join(profile["media"]))

        st.markdown("**Audience affinities**")
        st.write(", ".join(profile["affinity"]))

        st.markdown("**Estimated metro audience share**")
        st.write(f"{profile['metro'] * 100:.0f}%")

    st.markdown("#### AUDIENCE PROFILE ESTIMATES")

    gender_labels = ["Men", "Women", "Other"]
    age_labels = ["18–24", "25–34", "35–44", "45–54", "55+"]
    income_labels = [
        "Below ₹3L",
        "₹3L–₹6L",
        "₹6L–₹12L",
        "₹12L–₹25L",
        "Above ₹25L"
    ]

    audience_col1, audience_col2 = st.columns(2)

    with audience_col1:
        gender_df = pd.DataFrame({
            "Gender": gender_labels,
            "Share": profile["gender"]
        })

        fig_gender = px.pie(
            gender_df,
            names="Gender",
            values="Share",
            hole=0.55,
            color_discrete_sequence=[
                "#003D36",
                "#00B889",
                "#A8C5DF"
            ]
        )

        fig_gender.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, b=10, l=10, r=10)
        )

        st.plotly_chart(
            fig_gender,
            use_container_width=True
        )

    with audience_col2:
        age_df = pd.DataFrame({
            "Age group": age_labels,
            "Share": profile["age"]
        })

        fig_age = px.bar(
            age_df,
            x="Age group",
            y="Share",
            color_discrete_sequence=["#168CF5"]
        )

        fig_age.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, b=10, l=10, r=10),
            yaxis_title="Audience share (%)"
        )

        st.plotly_chart(
            fig_age,
            use_container_width=True
        )

    with st.expander("View income distribution estimate"):
        income_df = pd.DataFrame({
            "Income group": income_labels,
            "Share": profile["income"]
        })

        fig_income = px.bar(
            income_df,
            x="Income group",
            y="Share",
            color_discrete_sequence=["#00B889"]
        )

        fig_income.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="Audience share (%)"
        )

        st.plotly_chart(
            fig_income,
            use_container_width=True
        )


# -------------------- CAMPAIGN BUDGET ESTIMATOR --------------------

st.divider()
st.markdown("### CAMPAIGN BUDGET ESTIMATOR")

st.caption(
    "Estimate media cost using the selected inventory's floor CPM. "
    "This is a planning calculation, not a publisher quotation."
)

budget_col1, budget_col2 = st.columns(2)

with budget_col1:
    campaign_property = st.selectbox(
        "Choose inventory",
        sorted(filtered["property_name"].unique()),
        key="budget_property"
    )

    impressions = st.number_input(
        "Planned impressions",
        min_value=1000,
        max_value=100_000_000,
        value=1_000_000,
        step=100_000
    )

with budget_col2:
    selected_budget_row = filtered[
        filtered["property_name"] == campaign_property
    ].iloc[0]

    selected_cpm = float(selected_budget_row["cpm_inr"])

    st.metric(
        "Selected floor CPM",
        f"₹{selected_cpm:.0f}"
    )

    estimated_cost = (impressions / 1000) * selected_cpm

    st.metric(
        "Estimated media cost",
        f"₹{estimated_cost:,.0f}"
    )

    st.caption(
        "Actual campaign pricing may vary by deal, targeting, "
        "format, inventory availability and negotiation."
    )


# -------------------- DATA QUALITY & METHODOLOGY --------------------

st.divider()
st.markdown("### DATA QUALITY & METHODOLOGY")

quality_col1, quality_col2, quality_col3 = st.columns(3)

missing_users = int(base_df["users_was_missing"].sum())
missing_cpm = int(base_df["cpm_was_missing"].sum())
low_confidence = int(
    (filtered["profile_confidence"] == "Low").sum()
)

quality_col1.metric(
    "Missing user records",
    missing_users
)

quality_col2.metric(
    "Missing CPM records",
    missing_cpm
)

quality_col3.metric(
    "Low-confidence profiles",
    low_confidence
)

with st.expander("How audience reach is estimated"):

    st.markdown("""
    Audience reach is estimated using a transparent heuristic model.

    **Formula**

    `Estimated target reach = Monthly users × Gender share × Age share × Metro share`

    For example, a women aged 25–34 target uses the estimated women
    share, the estimated 25–34 age share and the estimated metro share.

    **Important assumptions**

    - Audience demographic splits are directional estimates.
    - Gender and age distributions are treated as independent.
    - Metro share is an estimated proportion, not city-level measured reach.
    - Monthly users may overlap across publishers and properties.
    - Combined reach is therefore not deduplicated unique-person reach.
    - Profile confidence is labelled Medium for mapped properties and
      Low for fallback profiles.
    """)

with st.expander("Data quality notes"):

    st.markdown("""
    - Missing monthly user and CPM values are imputed using the median
      of the corresponding inventory type.
    - Imputed records are flagged for review.
    - Property naming variations are normalised to reduce duplicate
      listings.
    - Audience profiles are planning assumptions and should be validated
      with publisher or platform data before campaign execution.
    """)

with st.expander("Interpretation and limitations"):

    st.markdown("""
    This explorer is a decision-support prototype built from the
    provided inventory sample.

    It is intended to help planners compare inventory options, understand
    relative pricing and explore estimated audience fit.

    It does not represent verified audience measurement, guaranteed
    campaign delivery, deduplicated reach or confirmed publisher pricing.
    """)


# -------------------- FOOTER --------------------

st.markdown("""
<hr>
<div style="
    text-align: center;
    padding: 15px 0 5px 0;
    color: #718C88;
    font-size: 12px;
">
    <strong style="color: #003D36;">SPENDOPTIX</strong>
    &nbsp;·&nbsp; Inventory Intelligence Prototype
    <br>
    Built for product evaluation · Audience estimates are directional
</div>
""", unsafe_allow_html=True)

