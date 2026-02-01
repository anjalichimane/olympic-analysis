import streamlit as st
import pandas as pd
import pickle
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.figure_factory as ff

# ================= LOAD PICKLE FILE =================
with open('athlete_df.pkl', 'rb') as file:
    df = pickle.load(file)

# Make sure Age column is numeric
df['Age'] = pd.to_numeric(df['Age'], errors='coerce')

# ================= SIDEBAR =================
st.sidebar.title("Olympics Analysis")
st.sidebar.image(
    'https://e7.pngegg.com/pngimages/1020/402/png-clipart-2024-summer-olympics-brand-circle-area-olympic-rings-olympics-logo-text-sport.png'
)

user_menu = st.sidebar.radio(
    'Select an Option',
    ('Medal Tally', 'Overall Analysis', 'Country-wise Analysis', 'Athlete wise Analysis')
)

# ===================== FUNCTIONS =====================
# Medal Tally
def fetch_medal_tally(df, year, country):
    medal_df = df.drop_duplicates(subset=['Team','NOC','Games','Year','City','Sport','Event','Medal'])
    
    if year == 'Overall' and country == 'Overall':
        temp_df = medal_df
    elif year == 'Overall':
        temp_df = medal_df[medal_df['region'] == country]
    elif country == 'Overall':
        temp_df = medal_df[medal_df['Year'] == int(year)]
    else:
        temp_df = medal_df[(medal_df['Year'] == int(year)) & (medal_df['region'] == country)]
    
    if country != 'Overall' and year == 'Overall':
        x = temp_df.groupby('Year')[['Gold','Silver','Bronze']].sum().reset_index()
    else:
        x = temp_df.groupby('region')[['Gold','Silver','Bronze']].sum().reset_index()
    
    x['Total'] = x['Gold'] + x['Silver'] + x['Bronze']
    return x

# Data over time
def data_over_time(df, col):
    temp = df.drop_duplicates(['Year', col])
    return temp.groupby('Year')[col].nunique().reset_index().rename(columns={col:'Count','Year':'Edition'})

# Top athletes
def most_successful(df, sport='Overall'):
    temp_df = df[df['Medal'].notna()]
    if sport != 'Overall':
        temp_df = temp_df[temp_df['Sport'] == sport]
    top_athletes = temp_df['Name'].value_counts().reset_index().head(10)
    top_athletes.columns = ['Name','Medals']
    return top_athletes

# ================= MEDAL TALLY =================
if user_menu == 'Medal Tally':
    st.sidebar.header("Medal Tally")
    
    years = ['Overall'] + sorted(df['Year'].dropna().unique().astype(int).tolist())
    countries = ['Overall'] + sorted(df['region'].dropna().unique().tolist())

    selected_year = st.sidebar.selectbox("Select Year", years)
    selected_country = st.sidebar.selectbox("Select Country", countries)

    medal_tally = fetch_medal_tally(df, selected_year, selected_country)

    if selected_year == 'Overall' and selected_country == 'Overall':
        st.title("Overall Medal Tally")
    elif selected_year != 'Overall' and selected_country == 'Overall':
        st.title(f"Medal Tally in {selected_year} Olympics")
    elif selected_year == 'Overall' and selected_country != 'Overall':
        st.title(f"{selected_country} Overall Performance")
    else:
        st.title(f"{selected_country} Performance in {selected_year} Olympics")

    st.table(medal_tally)

# ================= OVERALL ANALYSIS =================
if user_menu == 'Overall Analysis':
    editions = df['Year'].nunique()
    cities = df['City'].nunique()
    sports = df['Sport'].nunique()
    events = df['Event'].nunique()
    athletes = df['Name'].nunique()
    nations = df['region'].nunique()

    st.title("Top Statistics")
    col1, col2, col3 = st.columns(3)
    col1.metric("Editions", editions)
    col2.metric("Hosts", cities)
    col3.metric("Sports", sports)

    col1, col2, col3 = st.columns(3)
    col1.metric("Events", events)
    col2.metric("Nations", nations)
    col3.metric("Athletes", athletes)

    # Line plots
    st.plotly_chart(px.line(data_over_time(df,'region'), x='Edition', y='Count', title='Participating Nations over the Years'))
    st.plotly_chart(px.line(data_over_time(df,'Event'), x='Edition', y='Count', title='Events over the Years'))
    st.plotly_chart(px.line(data_over_time(df,'Name'), x='Edition', y='Count', title='Athletes over the Years'))

    # Heatmap of Events per Sport
    st.title("No. of Events over time (Every Sport)")
    fig, ax = plt.subplots(figsize=(20,20))
    temp = df.drop_duplicates(['Year','Sport','Event'])
    sns.heatmap(
        temp.pivot_table(index='Sport', columns='Year', values='Event', aggfunc='count')
        .fillna(0).astype(int),
        annot=True,
        ax=ax
    )
    st.pyplot(fig)

    # Most successful athletes
    st.title("Most Successful Athletes")
    sport_list = ['Overall'] + sorted(df['Sport'].unique().tolist())
    selected_sport = st.selectbox("Select a Sport", sport_list)
    st.table(most_successful(df, selected_sport))

# ================= ATHLETE WISE =================
if user_menu == 'Athlete wise Analysis':
    athlete_df = df.drop_duplicates(subset=['Name','region'])
    
    x1 = athlete_df['Age'].dropna()
    x2 = athlete_df[athlete_df['Medal']=='Gold']['Age'].dropna()
    x3 = athlete_df[athlete_df['Medal']=='Silver']['Age'].dropna()
    x4 = athlete_df[athlete_df['Medal']=='Bronze']['Age'].dropna()

    fig = ff.create_distplot(
        [x1,x2,x3,x4],
        ['Overall Age','Gold Medalist','Silver Medalist','Bronze Medalist'],
        show_hist=False, show_rug=False
    )
    st.plotly_chart(fig)
