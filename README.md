# SALTWISE
### From Salty Soil to Smarter Land Use

**Track:** Environment  
**Location:** Al Dhafra Region, Abu Dhabi, UAE

SALTWISE is a soil salinity intelligence and community action platform designed to help users understand soil conditions, explore possible land management approaches and participate in environmental awareness activities.

🌐 Live Demo

Try SALTWISE here: https://saltwise.streamlit.app

## 1. The Problem

Soil salinity is an environmental and agricultural challenge in arid regions such as Al Dhafra. High salt concentrations in soil and irrigation water can affect soil quality, reduce agricultural productivity and make land increasingly difficult to manage.

Understanding these conditions is an important step towards exploring suitable land management strategies and promoting environmental sustainability.

## 2. Our Solution

SALTWISE brings together regional soil information, field-level assessments, management pathways and community participation in one interactive platform.

The application includes seven main sections:

### A. Overview
Provides a regional introduction to soil salinity, key statistics and visual summaries to help users understand the broader environmental context.

### B. Regional Soil Salinity Map
Allows users to explore geographically distributed soil salinity information through an interactive map and salinity categories.

### C. Field Registry
Provides a searchable and filterable collection of field records, making it easier to explore available soil information.

### D. Digital Land Passport
Each selected field has a digital profile containing information such as:
- Soil electrical conductivity (ECe).
- Irrigation water salinity (ECw).
- Soil drainage conditions.
- Crop and land-use information.
- Assessment status and record completeness.

The Land Passport also provides downloadable field reports.

### E. Management Pathways
Explores three possible approaches to managing affected land:

- **REHABILITATE:** Explore suitable soil and water management approaches to improve affected agricultural land.
- **ADAPT:** Consider salt-tolerant crops and alternative agricultural practices.
- **RESTORE:** Explore restoration approaches for severely affected or unsuitable agricultural areas.

The pathways provide decision-support guidance based on available field information. They are intended to support exploration, not replace expert assessment.

### F. Progress Monitoring
Allows users to track field conditions across assessments, compare measurements over time and explore changes through interactive visualisations.

### G. Community Action
Encourages environmental awareness and participation through:
- Environmental observations.
- Sustainability missions.
- Participation points and ranks.
- Interactive quizzes.
- Collectible achievement badges.

Community observations are treated as unverified reports rather than confirmed environmental incidents.

## 3. Target Users

- Farmers and agricultural landowners.
- Agricultural extension officers.
- Environmental researchers and organisations.
- Residents and visitors interested in sustainability.

## 4. What Makes SALTWISE Different?

Rather than focusing only on identifying soil salinity, SALTWISE connects three important areas:

1. **Understand:** Explore regional soil information and individual field conditions.
2. **Act:** Investigate possible land management pathways.
3. **Participate:** Encourage environmental awareness and community involvement.

The platform also introduces the concept of a Digital Land Passport to organise field-level information and support ongoing monitoring.

## 5. Technology Stack

- **Python:** Application logic and data processing.
- **Pandas:** Data organisation and analysis.
- **Streamlit:** Interactive web application.
- **Plotly:** Interactive data visualisations.
- **Shapely:** Geographic data processing.
- **ReportLab:** PDF report generation.
- **Pillow:** Image processing and badge exports.
- **GitHub:** Version control and project collaboration.

## 6. Project Structure

```text
SALTWISE/
├── app.py
├── config.py
├── database.py
├── sample_data.py
├── sidebar_farm.py
├── styles.py
├── utils.py
├── requirements.txt
├── .streamlit/
├── data/
├── screenshots/
└── views/
    ├── overview.py
    ├── regional_map.py
    ├── land_passport.py
    ├── management_pathways.py
    ├── progress_monitoring.py
    ├── community_action.py
    ├── badge_export.py
    ├── badges.py
    ├── passport_report.py
    └── theme.py
```

## 7. Running the Application Locally

Clone the repository:

```bash
git clone https://github.com/Ayesha-sn/SALTWISE-.git
cd SALTWISE-
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## 8. Application Screenshots

### 1. Regional Overview
The dashboard introduces the regional soil salinity context through statistics and visual summaries.

![SALTWISE Overview](screenshots/01_overview.png)

### 2. Regional Soil Salinity Map
Explore the geographical distribution of soil salinity.

![Regional Soil Salinity Map](screenshots/02_regional_map.png)

### 3. Field Registry
Browse and filter available field records.

![Field Registry](screenshots/03_field_registry.png)

### 4. Digital Land Passport
An individual field profile containing soil information and assessment details.

![Land Passport - Page 1](screenshots/04_land_passport(1).png)

![Land Passport - Page 2](screenshots/04_land_passport(2).png)

### 5. Management Pathways
Explore the Rehabilitate, Adapt and Restore approaches.

![Management Pathways](screenshots/05_management_pathways.png)

### 6. Progress Monitoring
Visualise changes in field measurements across assessments.

![Progress Monitoring](screenshots/06_progress_monitoring.png)

### 7. Community Action
Explore environmental missions, participation and educational activities.

![Community Action](screenshots/07_community_action.png)

### 8. Collectible Badges
Achievement badges designed to encourage community participation.

![SALTWISE Badge Collection](screenshots/08_badge_collection.png)

## 9. Limitations and Future Development

SALTWISE is a prototype and its outputs depend on the availability, quality and coverage of the underlying data.

Future development could include:
- Integration of additional verified soil and irrigation-water datasets.
- Improved field-level data collection and validation.
- Collaboration with agricultural and environmental stakeholders.
- More advanced analytical and predictive capabilities.
- Expanded community participation and monitoring features.

Machine learning could be explored when sufficient reliable and representative data becomes available.

## 10. Expected Impact

SALTWISE aims to encourage informed land management, promote awareness of soil and water salinity, support environmental sustainability and make environmental participation more accessible.

**Our vision: Turning soil salinity information into practical decisions and collective environmental action.**
