import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── Page Config ───────────────────────────────────────────────────────
st.set_page_config(page_title='EduPro Dashboard', page_icon='📚', layout='wide')
st.title('📚 EduPro — Learner Demographics & Enrollment Analysis')
st.markdown('---')

# ── Load Data ─────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    FILE = r'C:\Users\khush\OneDrive\Desktop\edupro_project\EduPro_Online_Platform.xlsx'
    users        = pd.read_excel(FILE, sheet_name='Users')
    courses      = pd.read_excel(FILE, sheet_name='Courses')
    transactions = pd.read_excel(FILE, sheet_name='Transactions')

    df = transactions.merge(users[['UserID','UserName','Age','Gender']], on='UserID', how='left')
    df = df.merge(courses[['CourseID','CourseName','CourseCategory',
                            'CourseType','CourseLevel','CoursePrice','CourseRating']],
                  on='CourseID', how='left')

    bins   = [0, 17, 25, 35, 45, 100]
    labels = ['<18', '18-25', '26-35', '36-45', '45+']
    df['AgeGroup'] = pd.cut(df['Age'], bins=bins, labels=labels)
    users['AgeGroup'] = pd.cut(users['Age'], bins=bins, labels=labels)
    return df, users

df, users = load_data()

# ── Sidebar Filters ───────────────────────────────────────────────────
st.sidebar.header('🔍 Filters')

age_options = ['All'] + list(df['AgeGroup'].cat.categories)
sel_age = st.sidebar.selectbox('Age Group', age_options)

gender_options = ['All'] + list(df['Gender'].dropna().unique())
sel_gender = st.sidebar.selectbox('Gender', gender_options)

category_options = ['All'] + list(df['CourseCategory'].dropna().unique())
sel_category = st.sidebar.selectbox('Course Category', category_options)

level_options = ['All'] + list(df['CourseLevel'].dropna().unique())
sel_level = st.sidebar.selectbox('Course Level', level_options)

# ── Apply Filters ─────────────────────────────────────────────────────
filtered = df.copy()
if sel_age      != 'All': filtered = filtered[filtered['AgeGroup']      == sel_age]
if sel_gender   != 'All': filtered = filtered[filtered['Gender']         == sel_gender]
if sel_category != 'All': filtered = filtered[filtered['CourseCategory'] == sel_category]
if sel_level    != 'All': filtered = filtered[filtered['CourseLevel']    == sel_level]

# ── KPI Cards ─────────────────────────────────────────────────────────
st.subheader('📊 Key Metrics')
k1, k2, k3, k4 = st.columns(4)
k1.metric('Total Enrollments',   f"{len(filtered):,}")
k2.metric('Active Learners',     f"{filtered['UserID'].nunique():,}")
k3.metric('Top Category',        filtered['CourseCategory'].value_counts().idxmax() if len(filtered) > 0 else 'N/A')
k4.metric('Avg Courses/Learner', f"{round(len(filtered)/filtered['UserID'].nunique(), 2) if filtered['UserID'].nunique() > 0 else 0}")

st.markdown('---')

# ── Row 1: Age + Gender ───────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader('👥 Age Group Distribution')
    age_counts = filtered['AgeGroup'].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(6,3))
    sns.barplot(x=age_counts.index, y=age_counts.values, palette='Blues_d', ax=ax)
    ax.set_xlabel('Age Group'); ax.set_ylabel('Enrollments')
    st.pyplot(fig); plt.close()

with col2:
    st.subheader('⚧ Gender Distribution')
    gender_counts = filtered['Gender'].value_counts()
    fig, ax = plt.subplots(figsize=(5,3))
    ax.pie(gender_counts.values, labels=gender_counts.index, autopct='%1.1f%%',
           colors=['#4A90D9','#E87D7D'], startangle=90)
    st.pyplot(fig); plt.close()

# ── Row 2: Category + Level ───────────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader('📂 Enrollments by Category')
    cat_counts = filtered['CourseCategory'].value_counts()
    fig, ax = plt.subplots(figsize=(6,4))
    sns.barplot(x=cat_counts.values, y=cat_counts.index, palette='Greens_d', ax=ax)
    ax.set_xlabel('Enrollments')
    st.pyplot(fig); plt.close()

with col4:
    st.subheader('🎓 Course Level Popularity')
    level_counts = filtered['CourseLevel'].value_counts()
    fig, ax = plt.subplots(figsize=(6,3))
    sns.barplot(x=level_counts.index, y=level_counts.values, palette='Oranges_d', ax=ax)
    ax.set_xlabel('Level'); ax.set_ylabel('Enrollments')
    st.pyplot(fig); plt.close()

# ── Row 3: Heatmap ────────────────────────────────────────────────────
st.subheader('🔥 Age Group vs Course Category Heatmap')
pivot = filtered.groupby(['AgeGroup','CourseCategory']).size().unstack(fill_value=0)
fig, ax = plt.subplots(figsize=(12,4))
sns.heatmap(pivot, annot=True, fmt='d', cmap='YlOrRd', ax=ax)
st.pyplot(fig); plt.close()

# ── Row 4: Gender vs Level + Free vs Paid ────────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader('⚧ Gender vs Course Level')
    gender_level = filtered.groupby(['Gender','CourseLevel']).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(6,3))
    gender_level.plot(kind='bar', ax=ax, colormap='Set2', edgecolor='white')
    ax.set_xlabel(''); plt.xticks(rotation=0)
    st.pyplot(fig); plt.close()

with col6:
    st.subheader('💰 Free vs Paid Enrollments')
    type_counts = filtered['CourseType'].value_counts()
    fig, ax = plt.subplots(figsize=(5,3))
    ax.pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%',
           colors=['#58C9A0','#F4A261'], startangle=90)
    st.pyplot(fig); plt.close()
    # ── Monthly Enrollment Trend ──────────────────────────────────────────
st.subheader('📅 Monthly Enrollment Trend')
filtered['Month'] = pd.to_datetime(filtered['TransactionDate']).dt.to_period('M')
monthly = filtered.groupby('Month').size()
fig, ax = plt.subplots(figsize=(10,4))
monthly.plot(kind='line', marker='o', color='#4A90D9', linewidth=2, ax=ax)
ax.set_xlabel('Month')
ax.set_ylabel('Enrollments')
plt.xticks(rotation=45)
plt.tight_layout()
st.pyplot(fig); plt.close()

# ── Top 10 Most Enrolled Courses ──────────────────────────────────────
st.subheader('🏆 Top 10 Most Enrolled Courses')
top_courses = filtered['CourseName'].value_counts().head(10)
fig, ax = plt.subplots(figsize=(9,5))
sns.barplot(x=top_courses.values, y=top_courses.index, palette='Purples_d', ax=ax)
ax.set_xlabel('Number of Enrollments')
ax.set_ylabel('Course Name')
plt.tight_layout()
st.pyplot(fig); plt.close()

# ── Enrollment Concentration (Top 10% Learners) ───────────────────────
st.subheader('🎯 Enrollment Concentration — Top 10% Learners')
user_enrollments = filtered.groupby('UserID').size().sort_values(ascending=False)
top10_count = max(1, int(len(user_enrollments) * 0.10))
top10_enrollments = user_enrollments.head(top10_count).sum()
total_enrollments = user_enrollments.sum()
other_enrollments = total_enrollments - top10_enrollments

fig, ax = plt.subplots(figsize=(5,5))
ax.pie([top10_enrollments, other_enrollments],
       labels=[f'Top 10% Learners\n({top10_enrollments} enrollments)',
               f'Other 90%\n({other_enrollments} enrollments)'],
       autopct='%1.1f%%', colors=['#4A90D9','#E0E0E0'], startangle=90)
ax.set_title('Enrollment Concentration')
st.pyplot(fig); plt.close()

# ── Beginner vs Advanced Behavior ─────────────────────────────────────
st.subheader('🔍 Beginner vs Advanced Learner Behavior')
beg_adv = filtered[filtered['CourseLevel'].isin(['Beginner','Advanced'])]
behavior = beg_adv.groupby(['CourseLevel','CourseCategory']).size().unstack(fill_value=0)
fig, ax = plt.subplots(figsize=(10,4))
behavior.T.plot(kind='bar', ax=ax, colormap='coolwarm', edgecolor='white')
ax.set_xlabel('Course Category')
ax.set_ylabel('Enrollments')
plt.xticks(rotation=45, ha='right')
plt.legend(title='Course Level')
plt.tight_layout()
st.pyplot(fig); plt.close()

# ── Raw Data Table ────────────────────────────────────────────────────
st.markdown('---')
st.subheader('📋 Filtered Data Table')
st.dataframe(filtered[['UserName','Age','AgeGroup','Gender','CourseName',
                        'CourseCategory','CourseLevel','CourseType']].reset_index(drop=True),
             use_container_width=True)