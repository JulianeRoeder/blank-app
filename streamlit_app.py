import pandas as pd
import matplotlib.pyplot as plt
import requests
import numpy as np
import streamlit as st

# Set page configuration
st.set_page_config(page_title="Global Temperature Anomalies", layout="wide")

# Title and description
st.title("🌍 Global Temperature Anomalies Interactive Dashboard")
st.markdown("""
This interactive dashboard shows global monthly temperature anomalies from the Berkeley Earth dataset.
Use the slider to adjust the rolling average window size and see how it affects the trend visualization.
""")

# Load the data from the URL
@st.cache_data
def load_data():
    url = 'https://storage.googleapis.com/berkeley-earth-temperature-hr/global/Global_TAVG_monthly.txt'
    
    # Download the content
    response = requests.get(url)
    content = response.text
    
    # Parse data starting from line 93, treating lines starting with % as comments
    lines = content.strip().split('\n')
    parsed_data = []
    
    for i in range(92, len(lines)):  # Start from index 92 (line 93)
        line = lines[i].strip()
        
        # Skip empty lines and comment lines (starting with %)
        if not line or line.startswith('%'):
            continue
            
        # Parse the line
        parts = line.split()
        if len(parts) >= 12:
            try:
                year = int(parts[0])
                month = int(parts[1])
                monthly_anomaly = float(parts[2])
                monthly_uncertainty = float(parts[3])
                
                parsed_data.append({
                    'Year': year,
                    'Month': month,
                    'Monthly_Anomaly': monthly_anomaly,
                    'Monthly_Uncertainty': monthly_uncertainty
                })
            except ValueError:
                continue
    
    return pd.DataFrame(parsed_data)

# Load data
df = load_data()

# Sidebar for controls
st.sidebar.header("Controls")
window_size = st.sidebar.slider(
    "Rolling Window Size (months)",
    min_value=12,
    max_value=480,
    value=60,
    step=12,
    help="Adjust the window size for the moving average"
)

# Display data info
st.sidebar.subheader("Dataset Info")
st.sidebar.write(f"Total records: {len(df)}")
st.sidebar.write(f"Time range: {df['Year'].min()} - {df['Year'].max()}")
st.sidebar.write(f"Average anomaly: {df['Monthly_Anomaly'].mean():.2f}°C")

# Create the plot
fig, ax = plt.subplots(figsize=(12, 6))

# Plot monthly anomalies in blue
line1, = ax.plot(df['Year'], df['Monthly_Anomaly'], linewidth=1, color='blue', alpha=0.7, label='Monthly Anomaly')

# Add monthly uncertainty as light blue background (confidence interval)
ax.fill_between(df['Year'], 
                df['Monthly_Anomaly'] - df['Monthly_Uncertainty'],
                df['Monthly_Anomaly'] + df['Monthly_Uncertainty'],
                color='lightblue', alpha=0.3, label='Monthly Uncertainty')

# Calculate and plot rolling mean
df['Rolling_Mean'] = df['Monthly_Anomaly'].rolling(window=window_size, center=True).mean()
line2, = ax.plot(df['Year'], df['Rolling_Mean'], linewidth=2, color='red', linestyle='--', 
                 label=f'{window_size}-month Rolling Mean')

# Customize the plot
ax.set_xlabel('Year')
ax.set_ylabel('Temperature Anomaly (°C)')
ax.set_title(f'Global Monthly Temperature Anomalies ({window_size}-month Rolling Average)')
ax.grid(True, alpha=0.3)
ax.legend()

# Format x-axis to show years nicely
ax.tick_params(axis='x', rotation=45)
plt.tight_layout()

# Display the plot in Streamlit
st.pyplot(fig)

# Display raw data table
st.subheader("Data Points")
st.dataframe(df[['Year', 'Month', 'Monthly_Anomaly', 'Monthly_Uncertainty']], height="auto")

# Add some insights
st.subheader("Key Insights")
st.markdown(f"""
- The global temperature anomaly shows a clear warming trend over time
- The {window_size}-month rolling average smooths out short-term fluctuations
- The uncertainty bands show the confidence in each monthly measurement
- Data covers the period from {df['Year'].min()} to {df['Year'].max()}
""")