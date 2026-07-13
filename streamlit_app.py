import streamlit as st
from pathlib import Path
import geopandas as gpd
import pandas as pd
import pydeck as pdk

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "processed"
GPKG_PATH = DATA_DIR / "spatial_aggregates.gpkg"
DISTRICT_CSV = DATA_DIR / "district_yearly.csv"
PROVINCE_CSV = DATA_DIR / "province_yearly.csv"


@st.cache_data
def load_geo_layer(layer_name: str) -> gpd.GeoDataFrame:
    return gpd.read_file(GPKG_PATH, layer=layer_name)


def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def spatial_explorer_page():
    st.title("🗺 Spatial Explorer")
    st.write(
        """
        Explore spatial patterns of economic estimates
        aggregated from grid cells to Sri Lankan
        administrative regions.
        """
    )
    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        year = st.selectbox(
            "Select Year",
            list(range(2012, 2023)),
            index=10,
        )
    with col2:
        level = st.selectbox(
            "Administrative Level",
            ["provinces", "districts"],
        )
    with col3:
        variable = st.selectbox(
            "Indicator",
            ["GDP_per_capita", "Population", "GDP"],
        )

    gdf = load_geo_layer(f"{level}_{year}")
    gdf = gdf.to_crs(4326)
    gdf["longitude"] = gdf.geometry.centroid.x
    gdf["latitude"] = gdf.geometry.centroid.y

    st.subheader(f"{variable.replace('_', ' ')} ({year})")
    layer = pdk.Layer(
        "GeoJsonLayer",
        data=gdf,
        opacity=0.7,
        stroked=True,
        filled=True,
        get_fill_color="[47, 128, 237, 160]",
        get_line_color=[200, 200, 200],
    )

    view = pdk.ViewState(latitude=7.8, longitude=80.7, zoom=7)
    deck = pdk.Deck(layers=[layer], initial_view_state=view, map_style="dark")
    st.pydeck_chart(deck, height=650)

    st.divider()
    st.subheader("Summary")
    c1, c2, c3 = st.columns(3)
    c1.metric("Regions", len(gdf))
    c2.metric("Average", round(gdf[variable].mean(), 2))
    c3.metric("Maximum", round(gdf[variable].max(), 2))

    st.divider()
    st.subheader("Regional Ranking")

    label_column = "name_1" if level == "districts" else "province"
    table = (
        gdf[[label_column, variable]]
        .sort_values(variable, ascending=False)
        .reset_index(drop=True)
    )

    st.dataframe(table, use_container_width=True)


def main():
    st.set_page_config(
        page_title="Sri Lanka Spatial Economic Analysis Platform",
        page_icon="🌏",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>

        .stApp {
            background-color: #0B1220;
            color: white;
        }

        h1 {
            color: white;
            font-weight: 700;
        }

        h2 {
            color: #F2C94C;
        }

        h3 {
            color: #2F80ED;
        }

        .metric-card {
            background: #162032;
            padding: 20px;
            border-radius: 15px;
            border: 1px solid #2B3A55;
        }

        .footer {
            font-size: 12px;
            color: #A9B4C5;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.title("Navigation")
    pages = [
        "🏠 Home",
        "🗺 Spatial Explorer",
        "📈 Validation Laboratory",
        "📊 Temporal Analysis",
        "📋 Province Profiles",
        "ℹ Methodology",
    ]

    if "page" not in st.session_state:
        st.session_state.page = "🏠 Home"

    page = st.sidebar.radio(
        "",
        pages,
        index=pages.index(st.session_state.page),
        key="page",
    )

    if page == "🏠 Home":
        st.title("Spatial Economic Analysis Platform for Sri Lanka")
        st.markdown(
            """
            Grid-based economic estimates, administrative aggregation, and validation
            using official Sri Lankan statistics.
            """
        )
        st.divider()

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                """
                <div class='metric-card'>
                <h3>🗺 Spatial Analysis</h3>
                Interactive maps of GDP,
                GDP per capita and population.
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Open Spatial Explorer", key="card_spatial"):
                st.session_state.page = "🗺 Spatial Explorer"
                st.experimental_rerun()

        with c2:
            st.markdown(
                """
                <div class='metric-card'>
                <h3>📈 Validation</h3>
                Compare estimates with
                official provincial GDP.
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Open Validation Laboratory", key="card_validation"):
                st.session_state.page = "📈 Validation Laboratory"
                st.experimental_rerun()

        with c3:
            st.markdown(
                """
                <div class='metric-card'>
                <h3>📊 Time Series</h3>
                Explore changes
                from 2012–2022.
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Open Temporal Analysis", key="card_temporal"):
                st.session_state.page = "📊 Temporal Analysis"
                st.experimental_rerun()

        st.divider()
        st.subheader("Project Overview")
        st.write(
            """
            This research platform enables interactive exploration of grid-based
            economic estimates for Sri Lanka.

            The application supports

            - Interactive mapping
            - Province and district aggregation
            - Validation against official statistics
            - Spatial comparison through time
            - Research-quality visualisation
            """
        )

        st.divider()
        st.subheader("Data Sources")
        st.write(
            """
            **Economic Grid Estimates**

            Research dataset provided under the academic supervision of
            Professor Carlos Mendez.

            **Official Provincial GDP**

            Central Bank of Sri Lanka
            """
        )

        st.divider()
        st.markdown(
            """
            <div class="footer">
            Developed by <b>Niromi Rajapaksha</b><br>
            Graduate School of International Development (GSID)<br>
            Nagoya University, Japan<br><br>
            Academic Supervision: Professor Carlos Mendez
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    if page == "🗺 Spatial Explorer":
        spatial_explorer_page()
        return

    st.title(page)
    st.info("This page will be implemented next.")


if __name__ == "__main__":
    main()
