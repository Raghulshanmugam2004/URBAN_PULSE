# 🏙️ URBAN_PULSE

### NYC 311 Service Requests -- Analytics & Intelligence Dashboard

**URBAN_PULSE** is an interactive data analytics project that explores
New York City 311 service requests to understand citizen complaints,
identify geographic and time-based patterns, and evaluate service
resolution performance.

The project uses Python for data processing and analysis, MySQL for data
storage, and Streamlit with Plotly to build an interactive dashboard.

------------------------------------------------------------------------

## 🎯 Project Objectives

-   Analyze NYC 311 service request patterns.
-   Identify the most common complaint categories.
-   Understand agency workload distribution.
-   Explore complaint trends across boroughs and time periods.
-   Evaluate request closure and resolution performance.
-   Identify requests taking longer than 72 hours to resolve.
-   Present insights through an interactive dashboard.

## 🛠️ Technologies Used

  Technology         Purpose
  ------------------ ------------------------------------
  Python             Programming and data processing
  Pandas             Data cleaning and analysis
  NumPy              Numerical operations
  MySQL              Database storage and SQL analytics
  MySQL Connector    Python--MySQL connectivity
  Streamlit          Interactive dashboard
  Plotly             Interactive charts and maps
  Jupyter Notebook   Data exploration and analysis
  Git & GitHub       Version control

## 📊 Dashboard Features

### 1. Key Performance Indicators (KPIs)

-   Total Service Requests
-   Recorded Closure Percentage
-   Open Requests
-   Median Resolution Time
-   Requests Resolved Above 72 Hours

### 2. Interactive Filters

-   Date range
-   Borough
-   Complaint type

### 3. Complaint Analysis

-   Top complaint categories
-   Complaint distribution
-   Most frequent complaints

### 4. Agency Analysis

-   Agency workload distribution
-   Agency-wise closure rate
-   Resolution performance by agency

### 5. Time-Based Analysis

-   Monthly request trends
-   Weekday distribution
-   Hourly request patterns
-   Weekday vs. hour analysis

### 6. Geographic Analysis

-   Borough-wise request distribution
-   Geographic visualization of service requests
-   Latitude and longitude-based mapping

### 7. Resolution Analysis

-   Resolution time distribution
-   Median resolution by agency
-   Median resolution by complaint category
-   Resolution outlier analysis

### 8. Status and Closure Analysis

-   Request status distribution
-   Closure performance
-   Requests exceeding 72 hours
-   Complaint volume vs. resolution time

### 9. Data Quality Analysis

-   Missing value analysis
-   Duplicate request identification
-   Invalid date checks
-   Geographic coordinate validation

### 10. Automated Insights

The dashboard highlights findings such as the busiest borough, most
common complaint, agency workload, busiest time period, and resolution
performance.

## 📈 Key Project Metrics

  -----------------------------------------------------------------------
  Metric                              Definition
  ----------------------------------- -----------------------------------
  Total Requests                      Distinct service request
                                      identifiers in the filtered data

  Recorded Closure                    Percentage of filtered requests
                                      marked as closed

  Open Requests                       Filtered requests not marked as
                                      closed

  Median Resolution                   Median valid resolution duration in
                                      hours

  Over 72 Hours                       Percentage of valid resolution
                                      durations exceeding 72 hours
  -----------------------------------------------------------------------

## 📸 Dashboard Screenshots

Create a folder named `screenshots/` in the project root and add your
actual dashboard screenshots using these filenames.

### Dashboard Overview

![Dashboard Overview](screenshots/dashboard-overview.png)

### Complaint Analysis

![Complaint Analysis](screenshots/complaint-analysis.png)

### Geographic Analysis

![Geographic Analysis](screenshots/geographic-analysis.png)

### Resolution Analysis

![Resolution Analysis](screenshots/resolution-analysis.png)

> Replace these image files with screenshots captured from your
> completed Streamlit dashboard. Until the files are added and pushed,
> the images will not display on GitHub.

## ⚙️ Installation and Setup

### Prerequisites

-   Python 3.10 or later
-   MySQL Server
-   MySQL Workbench (recommended)
-   Visual Studio Code
-   Git

### Step 1: Clone the Repository

``` bash
git clone https://github.com/Raghulshanmugam2004/URBAN_PULSE.git
cd URBAN_PULSE
```

### Step 2: Create a Virtual Environment

``` bash
python -m venv .venv
```

Activate it on Windows PowerShell:

``` powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

``` bash
pip install -r requirements.txt
```

### Step 4: Create the MySQL Database

Open MySQL Workbench and run:

``` sql
CREATE DATABASE urban_pulse_db;
```

Load the NYC 311 dataset into the `service_requests` table using the
project's data-loading workflow. The dashboard expects the database and
table to be populated before it can display the request data.

### Step 5: Configure Environment Variables

Create a `.env` file in the project root:

``` env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=urban_pulse_db
DB_PORT=3306
```

Replace `your_mysql_password` with your local MySQL password.

**Security:** Never commit your `.env` file, database password, or other
credentials to GitHub. The repository's `.gitignore` should exclude
`.env`.

### Step 6: Run the Application

``` bash
streamlit run app.py
```

Open the local URL displayed in the terminal. It is usually:

``` text
http://localhost:8501
```

## 📁 Project Structure

``` text
URBAN_PULSE/
│
├── Notebook/
│   └── project1.ipynb
│
├── app.py
├── db_connection.py
├── requirements.txt
├── .gitignore
├── .env                 # Local only; not committed to GitHub
└── README.md
```

The `screenshots/` folder can also be added to store dashboard images
referenced in this README.

## 📂 Dataset Source

**NYC Open Data -- 311 Service Requests from 2020 to Present**

Dataset page:\
https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9

The dataset includes service request information such as complaint type,
agency, borough, status, created date, closed date, and geographic
coordinates.

## 💡 Learning Outcomes

Through this project, I developed practical experience in:

-   Data extraction and preprocessing
-   Exploratory Data Analysis (EDA)
-   Python and Pandas
-   MySQL database integration
-   Interactive dashboard development
-   Data visualization
-   KPI development and analytical insights
-   Version control using Git and GitHub

## 👨‍💻 Author

**Raghul S**\
B.E. Computer Science Engineering \| 2026 Graduate

-   GitHub: https://github.com/Raghulshanmugam2004
-   LinkedIn: https://www.linkedin.com/in/raghul2004-s

------------------------------------------------------------------------

*URBAN_PULSE -- Turning citizen service request data into meaningful
insights.*
