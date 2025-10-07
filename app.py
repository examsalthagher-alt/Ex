import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="داشبورد نتائج الطلاب", layout="wide")

try:
    df = pd.read_excel('درجات الطلاب في الكمي المحاكي ١.xlsx', sheet_name='ورقة1')
    df.columns = ['اسم الطالب', 'الصف', 'الدرجة']
except FileNotFoundError:
    st.error("ملف Excel غير موجود!")
    st.stop()

def classify_student(grade):
    if grade < 15:
        return 'منخفضة (علاج مكثف)'
    elif 15 <= grade <= 25:
        return 'متوسطة (تعزيز مهارات)'
    else:
        return 'عالية (دعم متقدم)'

df['المجموعة العلاجية'] = df['الدرجة'].apply(classify_student)

st.title('🏫 داشبورد تحليل نتائج الطلاب وخطة علاجية')
st.markdown("تحليل نتائج اختبار الكمي المحاكي 1 مع خطة علاجية.")

col1, col2 = st.columns(2)
with col1:
    selected_classes = st.multiselect('اختر الصف', options=df['الصف'].unique(), default=None)
with col2:
    selected_groups = st.multiselect('اختر المجموعة العلاجية', options=df['المجموعة العلاجية'].unique(), default=None)

filtered_df = df
if selected_classes:
    filtered_df = filtered_df[filtered_df['الصف'].isin(selected_classes)]
if selected_groups:
    filtered_df = filtered_df[filtered_df['المجموعة العلاجية'].isin(selected_groups)]

st.header('📈 الرسوم البيانية')

col_bar, col_pie = st.columns(2)
with col_bar:
    st.subheader('متوسط الدرجات حسب الصف')
    stats = df.groupby('الصف')['الدرجة'].mean().reset_index()
    if selected_classes:
        stats = stats[stats['الصف'].isin(selected_classes)]
    fig_bar = px.bar(stats, x='الصف', y='الدرجة', title='',
                     labels={'الدرجة': 'الدرجة', 'الصف': 'الصف'},
                     color='الصف', color_discrete_sequence=['#36A2EB', '#FF6384', '#FFCE56'])
    st.plotly_chart(fig_bar, use_container_width=True)

with col_pie:
    st.subheader('توزيع الطلاب حسب الصف')
    class_counts = filtered_df['الصف'].value_counts().reset_index()
    class_counts.columns = ['الصف', 'عدد الطلاب']
    fig_pie = px.pie(class_counts, names='الصف', values='عدد الطلاب', title='',
                     color_discrete_sequence=['#36A2EB', '#FF6384', '#FFCE56'])
    st.plotly_chart(fig_pie, use_container_width=True)

st.subheader('توزيع الدرجات')
fig_hist = px.histogram(filtered_df, x='الدرجة', color='الصف', title='',
                        labels={'الدرجة': 'الدرجة', 'count': 'عدد الطلاب'},
                        nbins=4, range_x=[0, 40],
                        color_discrete_sequence=['#36A2EB', '#FF6384', '#FFCE56'])
st.plotly_chart(fig_hist, use_container_width=True)

st.header('📋 جدول الطلاب')
st.dataframe(filtered_df, use_container_width=True)
st.download_button(
    label="📥 تحميل البيانات كـ CSV",
    data=filtered_df.to_csv(index=False).encode('utf-8'),
    file_name='نتائج_الطلاب.csv',
    mime='text/csv'
)

st.header('📝 ملخص الخطة العلاجية')
st.markdown("""
- **المجموعة المنخفضة (12 طالبًا)**: دروس مكثفة أسبوعية.
- **المجموعة المتوسطة (23 طالبًا)**: ورش عمل لتحسين المهارات.
- **المجموعة العالية (16 طالبًا)**: تحديات متقدمة.
- **الهدف**: رفع المتوسط إلى 25 خلال 3 أشهر.
""")