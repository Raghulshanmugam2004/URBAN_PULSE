
import streamlit as st
import pandas as pd
import plotly.express as px
from db_connection import get_connection

st.set_page_config(
    page_title="URBAN PULSE",
    page_icon="🏙️",
    layout="wide"
)

st.title("🏙️ URBAN PULSE")

st.markdown(
    "**NYC 311 SERVICE REQUESTS | ANALYTICS & INTELLIGENCE**"
)

st.caption(
    "An interactive data analytics platform "
    "for understanding citizen complaints, "
    "geographic patterns and resolution performance."
)

st.divider()


@st.cache_data(ttl=300)
def load_data():

    connection = get_connection()

    try:
        df = pd.read_sql(
            "SELECT * FROM service_requests",
            connection
        )
    finally:
        connection.close()

    df["created_date"] = pd.to_datetime(
        df["created_date"], errors="coerce"
    )

    df["closed_date"] = pd.to_datetime(
        df["closed_date"], errors="coerce"
    )

    df["is_closed"] = df["closed_date"].notna().astype(int)

    df["resolution_hours"] = (
        df["closed_date"] - df["created_date"]
    ).dt.total_seconds() / 3600

    df.loc[df["resolution_hours"] < 0, "resolution_hours"] = None

    return df


try:

    df = load_data()

    st.success("MySQL Connected Successfully!")

    # SIDEBAR FILTERS

    st.sidebar.title("Dashboard Filters")

    min_date = df["created_date"].min().date()
    max_date = df["created_date"].max().date()

    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    borough_options = sorted(
        df["borough"].dropna().unique().tolist()
    )

    selected_borough = st.sidebar.multiselect(
        "Select Borough",
        borough_options,
        default=borough_options
    )

    complaint_options = sorted(
        df["complaint_type"].dropna().unique().tolist()
    )

    selected_complaints = st.sidebar.multiselect(
        "Select Complaint Type",
        complaint_options,
        default=complaint_options
    )

    # APPLY FILTERS

    if len(date_range) == 2:

        start_date, end_date = date_range

        filtered_df = df[
            (df["created_date"] >= pd.Timestamp(start_date)) &
            (df["created_date"] < pd.Timestamp(end_date) + pd.Timedelta(days=1))
        ]

    else:
        filtered_df = df.copy()

    filtered_df = filtered_df[
        filtered_df["borough"].isin(selected_borough) &
        filtered_df["complaint_type"].isin(selected_complaints)
    ]

    # KPI CALCULATIONS

    total_requests = filtered_df["unique_key"].nunique()

    total_rows = len(filtered_df)

    closed_requests = filtered_df["is_closed"].sum()

    open_requests = total_rows - closed_requests

    closure_rate = (
        closed_requests / total_rows * 100
        if total_rows > 0 else 0
    )

    valid_resolution = filtered_df[
        "resolution_hours"
    ].dropna()

    median_resolution = (
        valid_resolution.median()
        if not valid_resolution.empty else 0
    )

    over_72 = (
        (valid_resolution > 72).sum() /
        len(valid_resolution) * 100
        if len(valid_resolution) > 0 else 0
    )

    # DASHBOARD

    st.header("📊 Dashboard Overview")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Requests", f"{total_requests:,}")
    col2.metric("Recorded Closure", f"{closure_rate:.2f}%")
    col3.metric("Open Requests", f"{open_requests:,}")
    col4.metric("Median Resolution", f"{median_resolution:.2f} hrs")
    col5.metric("Over 72 Hours", f"{over_72:.2f}%")
    # =====================================
    # COMPLAINT TYPE ANALYSIS
    # =====================================

    st.header("📋 Complaint Analysis")

    complaint_analysis = (
        filtered_df.groupby("complaint_type")["unique_key"]
        .nunique()
        .reset_index(name="total_requests")
        .sort_values("total_requests", ascending=False)
        .head(10)
    )

    fig_complaints = px.bar(
        complaint_analysis,
        x="total_requests",
        y="complaint_type",
        orientation="h",
        title="Top 10 Complaint Categories",
        labels={
            "total_requests": "Total Requests",
            "complaint_type": "Complaint Type"
        },
        text="total_requests"
    )

    fig_complaints.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        fig_complaints,
        use_container_width=True
    )


    # =====================================
    # AGENCY WORKLOAD ANALYSIS
    # =====================================

    st.header("🏢 Agency Analysis")

    agency_analysis = (
        filtered_df.groupby("agency")["unique_key"]
        .nunique()
        .reset_index(name="total_requests")
        .sort_values("total_requests", ascending=False)
    )

    fig_agency = px.bar(
        agency_analysis,
        x="agency",
        y="total_requests",
        title="Agency Workload Distribution",
        labels={
            "agency": "Agency",
            "total_requests": "Total Requests"
        },
        text="total_requests"
    )

    st.plotly_chart(
        fig_agency,
        use_container_width=True
    )

    # =====================================
    # TIME-BASED ANALYSIS
    # =====================================

    st.header("⏰ Time-Based Analysis")

    # Create time features
    time_df = filtered_df.dropna(
        subset=["created_date"]
    ).copy()

    time_df["month"] = (
        time_df["created_date"].dt.to_period("M").astype(str)
    )

    time_df["weekday"] = time_df["created_date"].dt.day_name()

    time_df["hour"] = time_df["created_date"].dt.hour


    # 1. MONTHLY REQUEST TREND

    st.subheader("Monthly Request Trend")

    monthly_data = (
        time_df.groupby("month")["unique_key"]
        .nunique()
        .reset_index(name="total_requests")
    )

    fig_monthly = px.line(
        monthly_data,
        x="month",
        y="total_requests",
        markers=True,
        title="Monthly Service Request Trend"
    )

    st.plotly_chart(
        fig_monthly,
        use_container_width=True
    )


    # 2. WEEKDAY ANALYSIS

    st.subheader("Requests by Weekday")

    weekday_order = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    weekday_data = (
        time_df.groupby("weekday")["unique_key"]
        .nunique()
        .reindex(weekday_order)
        .reset_index(name="total_requests")
    )

    fig_weekday = px.bar(
        weekday_data,
        x="weekday",
        y="total_requests",
        title="Service Requests by Weekday"
    )

    st.plotly_chart(
        fig_weekday,
        use_container_width=True
    )


    # 3. HOURLY ANALYSIS

    st.subheader("Requests by Hour")

    hourly_data = (
        time_df.groupby("hour")["unique_key"]
        .nunique()
        .reindex(range(24), fill_value=0)
        .reset_index(name="total_requests")
    )

    fig_hourly = px.bar(
        hourly_data,
        x="hour",
        y="total_requests",
        title="Hourly Service Request Distribution"
    )

    fig_hourly.update_xaxes(
        tickmode="linear",
        dtick=1
    )

    st.plotly_chart(
        fig_hourly,
        use_container_width=True
    )


    # 4. WEEKDAY VS HOUR HEATMAP

    st.subheader("Weekday vs Hour Demand Heatmap")

    heatmap_data = time_df.pivot_table(
        index="weekday",
        columns="hour",
        values="unique_key",
        aggfunc="nunique",
        fill_value=0
    )

    heatmap_data = heatmap_data.reindex(weekday_order)

    heatmap_data = heatmap_data.reindex(
        columns=range(24),
        fill_value=0
    )

    fig_heatmap = px.imshow(
        heatmap_data,
        labels={
            "x": "Hour of Day",
            "y": "Weekday",
            "color": "Request Count"
        },
        x=list(range(24)),
        y=weekday_order,
        title="Request Demand by Weekday and Hour",
        aspect="auto",
        color_continuous_scale="Blues"
    )

    st.plotly_chart(
        fig_heatmap,
        use_container_width=True
    )

    
    # =====================================
    # GEOGRAPHIC ANALYSIS
    # =====================================

    st.header("🗺️ Geographic Analysis")


    # 1. BOROUGH-WISE REQUEST DISTRIBUTION

    st.subheader("Requests by Borough")

    borough_data = (
        filtered_df.dropna(subset=["borough"])
        .groupby("borough")["unique_key"]
        .nunique()
        .reset_index(name="total_requests")
        .sort_values("total_requests", ascending=False)
    )

    fig_borough = px.bar(
        borough_data,
        x="borough",
        y="total_requests",
        color="borough",
        text="total_requests",
        title="Service Requests Across NYC Boroughs",
        labels={
            "borough": "Borough",
            "total_requests": "Total Requests"
        }
    )

    st.plotly_chart(
        fig_borough,
        use_container_width=True
    )


    # 2. GEOGRAPHIC COMPLAINT CONCENTRATION

    st.subheader("NYC Complaint Location Map")

    geo_df = filtered_df.dropna(
        subset=["latitude", "longitude"]
    ).copy()

    # Convert coordinates to numeric
    geo_df["latitude"] = pd.to_numeric(
        geo_df["latitude"], errors="coerce"
    )

    geo_df["longitude"] = pd.to_numeric(
        geo_df["longitude"], errors="coerce"
    )

    geo_df = geo_df.dropna(
        subset=["latitude", "longitude"]
    )

    # Keep coordinates within the NYC region
    geo_df = geo_df[
        geo_df["latitude"].between(40.4, 41.0) &
        geo_df["longitude"].between(-74.3, -73.6)
    ]

    st.write("Valid mapped requests:", len(geo_df))

    # Limit map points for performance
    map_df = geo_df.sample(
        n=min(10000, len(geo_df)),
        random_state=42
    ) if not geo_df.empty else geo_df

        
    # Geographic Complaint Map

    st.subheader("NYC Complaint Location Map")

    geo_df = filtered_df.dropna(
        subset=["latitude", "longitude"]
    ).copy()

    geo_df["latitude"] = pd.to_numeric(
        geo_df["latitude"], errors="coerce"
    )

    geo_df["longitude"] = pd.to_numeric(
        geo_df["longitude"], errors="coerce"
    )

    geo_df = geo_df.dropna(
        subset=["latitude", "longitude"]
    )

    geo_df = geo_df[
        geo_df["latitude"].between(40.4, 41.0) &
        geo_df["longitude"].between(-74.3, -73.6)
    ]

    st.write("Valid mapped requests:", len(geo_df))

    map_df = geo_df.sample(
        n=min(10000, len(geo_df)),
        random_state=42
    ) if not geo_df.empty else geo_df

    if not map_df.empty:

        fig_map = px.scatter_map(
            map_df,
            lat="latitude",
            lon="longitude",
            color="borough",
            hover_name="complaint_type",
            hover_data=[
                "agency",
                "status",
                "created_date"
            ],
            zoom=9,
            center={
                "lat": 40.7128,
                "lon": -74.0060
            },
            map_style="open-street-map",
            title="Geographic Distribution of NYC 311 Requests",
            height=650
        )

        fig_map.update_layout(
            margin={"r": 0, "t": 50, "l": 0, "b": 0}
        )

        st.plotly_chart(
            fig_map,
            use_container_width=True
        )

    else:
        st.warning("No valid geographic coordinates available.")

    
    # =====================================
    # RESOLUTION TIME ANALYSIS
    # =====================================

    st.header("⏱️ Resolution Time Analysis")

    # Keep only valid resolution durations
    resolution_df = filtered_df.dropna(
        subset=["resolution_hours"]
    ).copy()

    resolution_df = resolution_df[
        resolution_df["resolution_hours"] >= 0
    ]

    st.write(
        "Valid resolution records:",
        len(resolution_df)
    )


    # 1. RESOLUTION TIME DISTRIBUTION

    st.subheader("Resolution Time Distribution")

    fig_resolution = px.histogram(
        resolution_df,
        x="resolution_hours",
        nbins=50,
        title="Distribution of Resolution Time",
        labels={
            "resolution_hours": "Resolution Hours"
        }
    )

    st.plotly_chart(
        fig_resolution,
        use_container_width=True
    )


    # 2. MEDIAN RESOLUTION BY AGENCY

    st.subheader("Median Resolution by Agency")

    agency_resolution = (
        resolution_df.groupby("agency")["resolution_hours"]
        .median()
        .reset_index(name="median_hours")
        .sort_values("median_hours", ascending=False)
    )

    fig_agency_resolution = px.bar(
        agency_resolution,
        x="agency",
        y="median_hours",
        text="median_hours",
        title="Agency-wise Median Resolution Time"
    )

    st.plotly_chart(
        fig_agency_resolution,
        use_container_width=True
    )


    # 3. MEDIAN RESOLUTION BY COMPLAINT TYPE

    st.subheader("Median Resolution by Complaint Type")

    complaint_resolution = (
        resolution_df.groupby("complaint_type")["resolution_hours"]
        .median()
        .reset_index(name="median_hours")
        .sort_values("median_hours", ascending=False)
        .head(10)
    )

    fig_complaint_resolution = px.bar(
        complaint_resolution,
        x="median_hours",
        y="complaint_type",
        orientation="h",
        title="Top 10 Complaint Types by Median Resolution Time"
    )

    fig_complaint_resolution.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        fig_complaint_resolution,
        use_container_width=True
    )


    # 4. IQR OUTLIER DETECTION

    st.subheader("Resolution Time Outlier Detection")

    if not resolution_df.empty:

        q1 = resolution_df["resolution_hours"].quantile(0.25)

        q3 = resolution_df["resolution_hours"].quantile(0.75)

        iqr = q3 - q1

        lower_limit = q1 - 1.5 * iqr

        upper_limit = q3 + 1.5 * iqr

        outliers = resolution_df[
            (resolution_df["resolution_hours"] < lower_limit) |
            (resolution_df["resolution_hours"] > upper_limit)
        ]

        st.metric("Q1", f"{q1:.2f} hours")
        st.metric("Q3", f"{q3:.2f} hours")
        st.metric("IQR Upper Limit", f"{upper_limit:.2f} hours")
        st.metric("Outlier Records", f"{len(outliers):,}")

        fig_box = px.box(
            resolution_df,
            y="resolution_hours",
            title="Resolution Time Boxplot"
        )

        st.plotly_chart(
            fig_box,
            use_container_width=True
        )


    # 5. SKEWNESS ANALYSIS

    st.subheader("Resolution Time Skewness")

    if len(resolution_df) > 2:

        skewness = resolution_df[
            "resolution_hours"
        ].skew()

        st.metric(
            "Resolution Time Skewness",
            f"{skewness:.3f}"
        )

        if skewness > 0:
            st.info("Right-skewed distribution")

        elif skewness < 0:
            st.info("Left-skewed distribution")

        else:
            st.info("Approximately symmetric distribution")

    else:
        st.warning("Insufficient records for skewness analysis.")

    
    # =====================================
    # STATUS AND CLOSURE ANALYSIS
    # =====================================

    st.header("📌 Status & Closure Analysis")


    # 1. REQUEST STATUS DISTRIBUTION

    st.subheader("Request Status Distribution")

    status_data = (
        filtered_df.groupby("status")["unique_key"]
        .nunique()
        .reset_index(name="total_requests")
        .sort_values("total_requests", ascending=False)
    )

    fig_status = px.pie(
        status_data,
        names="status",
        values="total_requests",
        hole=0.45,
        title="Distribution of Service Request Status"
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )


    # 2. REQUESTS ABOVE 72 HOURS

    st.subheader("Requests Taking More Than 72 Hours")

    valid_resolution = filtered_df[
        "resolution_hours"
    ].dropna()

    over_72_count = (valid_resolution > 72).sum()

    within_72_count = (valid_resolution <= 72).sum()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Above 72 Hours",
        f"{over_72_count:,}"
    )

    col2.metric(
        "Within 72 Hours",
        f"{within_72_count:,}"
    )

    col3.metric(
        "Above 72 Hours %",
        f"{over_72_count / len(valid_resolution) * 100:.2f}%"
        if len(valid_resolution) > 0 else "0%"
    )

    resolution_category = pd.cut(
        valid_resolution,
        bins=[-0.001, 24, 48, 72, float("inf")],
        labels=[
            "Within 24 Hours",
            "24-48 Hours",
            "48-72 Hours",
            "Above 72 Hours"
        ]
    )

    category_data = (
        resolution_category.value_counts()
        .reindex([
            "Within 24 Hours",
            "24-48 Hours",
            "48-72 Hours",
            "Above 72 Hours"
        ], fill_value=0)
        .reset_index()
    )

    category_data.columns = [
        "resolution_category",
        "total_requests"
    ]

    fig_category = px.bar(
        category_data,
        x="resolution_category",
        y="total_requests",
        color="resolution_category",
        title="Resolution Time Categories",
        text="total_requests"
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )


    # 3. AGENCY-WISE CLOSURE RATE

    st.subheader("Agency-wise Closure Rate")

    agency_closure = (
        filtered_df.groupby("agency")
        .agg(
            total_requests=("unique_key", "nunique"),
            closed_requests=("is_closed", "sum")
        )
        .reset_index()
    )

    agency_closure["closure_rate"] = (
        agency_closure["closed_requests"] /
        agency_closure["total_requests"] * 100
    )

    fig_closure = px.bar(
        agency_closure.sort_values(
            "closure_rate", ascending=False
        ),
        x="agency",
        y="closure_rate",
        color="closure_rate",
        text="closure_rate",
        title="Closure Rate by Agency",
        labels={
            "closure_rate": "Closure Rate (%)"
        }
    )

    st.plotly_chart(
        fig_closure,
        use_container_width=True
    )


    # 4. HIGH VOLUME COMPLAINTS VS RESOLUTION TIME

    st.subheader(
        "Complaint Volume vs Median Resolution Time"
    )

    complaint_performance = (
        filtered_df.groupby("complaint_type")
        .agg(
            total_requests=("unique_key", "nunique"),
            median_resolution=("resolution_hours", "median")
        )
        .reset_index()
        .dropna(subset=["median_resolution"])
    )

    fig_performance = px.scatter(
        complaint_performance,
        x="total_requests",
        y="median_resolution",
        size="total_requests",
        hover_name="complaint_type",
        title="Complaint Volume vs Resolution Time",
        labels={
            "total_requests": "Total Requests",
            "median_resolution": "Median Resolution Hours"
        }
    )

    st.plotly_chart(
        fig_performance,
        use_container_width=True
    )

    # =====================================
    # DATA QUALITY ANALYSIS
    # =====================================

    st.header("🔍 Data Quality Analysis")

    # 1. MISSING VALUES

    st.subheader("Missing Value Analysis")

    missing_data = pd.DataFrame({
        "Column": filtered_df.columns,
        "Missing Values": filtered_df.isna().sum().values,
        "Missing Percentage": (
            filtered_df.isna().mean().values * 100
        ).round(2)
    })

    missing_data = missing_data.sort_values(
        "Missing Percentage",
        ascending=False
    )

    st.dataframe(
        missing_data,
        use_container_width=True,
        hide_index=True
    )

    fig_missing = px.bar(
        missing_data,
        x="Column",
        y="Missing Percentage",
        title="Missing Values by Column",
        text="Missing Percentage"
    )

    st.plotly_chart(
        fig_missing,
        use_container_width=True
    )


    # 2. DUPLICATE REQUESTS

    st.subheader("Duplicate Request Analysis")

    duplicate_count = filtered_df.duplicated(
        subset=["unique_key"]
    ).sum()

    unique_count = filtered_df["unique_key"].nunique()

    col1, col2 = st.columns(2)

    col1.metric(
        "Unique Requests",
        f"{unique_count:,}"
    )

    col2.metric(
        "Duplicate Request IDs",
        f"{duplicate_count:,}"
    )


    # 3. INVALID DATE CHECKS

    st.subheader("Date Validation")

    invalid_created = filtered_df["created_date"].isna().sum()

    invalid_closed = (
        filtered_df["closed_date"].notna() &
        (filtered_df["closed_date"] < filtered_df["created_date"])
    ).sum()

    col1, col2 = st.columns(2)

    col1.metric(
        "Missing Created Dates",
        f"{invalid_created:,}"
    )

    col2.metric(
        "Invalid Closure Dates",
        f"{invalid_closed:,}"
    )


    # 4. INVALID COORDINATE CHECKS

    st.subheader("Geographic Data Validation")

    invalid_coordinates = (
        filtered_df["latitude"].isna() |
        filtered_df["longitude"].isna() |
        ~pd.to_numeric(
            filtered_df["latitude"], errors="coerce"
        ).between(40.4, 41.0) |
        ~pd.to_numeric(
            filtered_df["longitude"], errors="coerce"
        ).between(-74.3, -73.6)
    ).sum()

    st.metric(
        "Missing or Out-of-Range Coordinates",
        f"{invalid_coordinates:,}"
    )


    # =====================================
    # DATA EXPLORER
    # =====================================

    st.header("📂 Data Explorer")

    st.write(
        "Explore the service requests based on your selected filters."
    )

    st.write(
        "Filtered Records:",
        f"{len(filtered_df):,}"
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    # CSV DOWNLOAD

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Dataset",
        data=csv_data,
        file_name="urban_pulse_filtered_data.csv",
        mime="text/csv"
    )

    # =====================================
    # AUTOMATED INSIGHTS AND FINDINGS
    # =====================================

    st.header("💡 Automated Insights & Findings")

    if not filtered_df.empty:

        # 1. BOROUGH WITH HIGHEST REQUESTS

        borough_counts = (
            filtered_df.groupby("borough")["unique_key"]
            .nunique()
            .sort_values(ascending=False)
        )

        # 2. MOST COMMON COMPLAINT

        complaint_counts = (
            filtered_df.groupby("complaint_type")["unique_key"]
            .nunique()
            .sort_values(ascending=False)
        )

        # 3. BUSIEST AGENCY

        agency_counts = (
            filtered_df.groupby("agency")["unique_key"]
            .nunique()
            .sort_values(ascending=False)
        )

        # 4. BUSIEST WEEKDAY

        insight_df = filtered_df.dropna(
            subset=["created_date"]
        ).copy()

        insight_df["weekday"] = (
            insight_df["created_date"].dt.day_name()
        )

        weekday_order = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]

        weekday_counts = (
            insight_df.groupby("weekday")["unique_key"]
            .nunique()
            .reindex(weekday_order)
        )

        # 5. BUSIEST HOUR

        insight_df["hour"] = (
            insight_df["created_date"].dt.hour
        )

        hour_counts = (
            insight_df.groupby("hour")["unique_key"]
            .nunique()
        )

        # 6. SLOWEST AGENCY

        agency_resolution = (
            filtered_df.groupby("agency")["resolution_hours"]
            .median()
            .dropna()
            .sort_values(ascending=False)
        )

        # 7. REQUESTS ABOVE 72 HOURS

        valid_hours = filtered_df[
            "resolution_hours"
        ].dropna()

        over_72_percentage = (
            (valid_hours > 72).mean() * 100
            if not valid_hours.empty else 0
        )

        # 8. CLOSURE PERFORMANCE

        closure_percentage = (
            filtered_df["is_closed"].mean() * 100
        )

        # DISPLAY INSIGHTS

        st.subheader("📊 Key Findings")

        if not borough_counts.empty:
            st.info(
                f"🏙️ Highest complaint volume: "
                f"{borough_counts.index[0]} "
                f"({borough_counts.iloc[0]:,} requests)."
            )

        if not complaint_counts.empty:
            st.info(
                f"📋 Most common complaint: "
                f"{complaint_counts.index[0]} "
                f"({complaint_counts.iloc[0]:,} requests)."
            )

        if not agency_counts.empty:
            st.info(
                f"🏢 Highest workload agency: "
                f"{agency_counts.index[0]} "
                f"({agency_counts.iloc[0]:,} requests)."
            )

        if not weekday_counts.dropna().empty:
            st.info(
                f"📅 Busiest weekday: "
                f"{weekday_counts.idxmax()}."
            )

        if not hour_counts.empty:
            busiest_hour = hour_counts.idxmax()

            st.info(
                f"⏰ Busiest hour: {busiest_hour:02d}:00 "
                f"({hour_counts.max():,} requests)."
            )

        if not agency_resolution.empty:
            st.warning(
                f"⌛ Highest agency median resolution: "
                f"{agency_resolution.index[0]} "
                f"({agency_resolution.iloc[0]:.2f} hours)."
            )

        if not valid_hours.empty:
            st.warning(
                f"⚠️ Requests exceeding 72 hours: "
                f"{over_72_percentage:.2f}% "
                f"of valid resolution records."
            )

        st.success(
            f"✅ Recorded closure percentage: "
            f"{closure_percentage:.2f}%."
        )

    else:
        st.warning(
            "No records available for generating insights."
        )





    st.divider()

    st.subheader("Filtered Dataset")

    st.write("Records available:", len(filtered_df))

    st.dataframe(
        filtered_df.head(20),
        use_container_width=True
    )

except Exception as e:

    st.error(f"Dashboard Error: {e}")
