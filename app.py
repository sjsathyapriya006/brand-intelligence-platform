import streamlit as st
import pandas as pd
import re
from collections import Counter

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Brand Intelligence Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
h1, h2, h3 {
    color: #253858;
}
.stButton>button {
    border-radius: 8px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# TITLE
# ==========================================

st.title("📊 Multimodal AI Social Media Content")
st.subheader("Brand Intelligence Platform")

st.caption(
    "Analyze your brand, understand content performance "
    "and manage social media content."
)

st.divider()

# ==========================================
# SESSION STATE
# ==========================================

if "data" not in st.session_state:
    st.session_state["data"] = None

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🚀 Navigation")

page = st.sidebar.selectbox(
    "Select Module",
    [
        "Dashboard",
        "Brand Analysis",
        "Content Generation",
        "Image Analysis",
        "Video Analysis",
        "Performance Analytics"
    ]
)

st.sidebar.divider()

# ==========================================
# CSV DATASET UPLOAD
# ==========================================

st.sidebar.header("📂 Upload Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV File",
    type=["csv"],
    key="csv_upload"
)

if uploaded_file is not None:
    try:
        uploaded_file.seek(0)

        try:
            new_data = pd.read_csv(uploaded_file)
        except UnicodeDecodeError:
            uploaded_file.seek(0)
            new_data = pd.read_csv(
                uploaded_file,
                encoding="latin-1"
            )

        if new_data.empty:
            st.sidebar.error("The uploaded CSV file is empty.")
        else:
            new_data.columns = [
                str(col).strip() for col in new_data.columns
            ]

            st.session_state["data"] = new_data
            st.sidebar.success("CSV Uploaded Successfully!")

    except Exception as e:
        st.sidebar.error(f"CSV Error: {e}")

if st.sidebar.button("Clear Dataset"):
    st.session_state["data"] = None
    st.rerun()

df = st.session_state["data"]

if df is not None:
    st.sidebar.info(f"Total Records: {len(df)}")
    st.sidebar.info(f"Total Columns: {len(df.columns)}")

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def find_column(names):
    if df is None:
        return None

    for col in df.columns:
        if str(col).strip().lower() in names:
            return col

    return None


def engagement_columns():
    if df is None:
        return []

    names = [
        "likes",
        "comments",
        "shares",
        "saves",
        "clicks"
    ]

    return [
        col for col in df.columns
        if str(col).strip().lower() in names
    ]


def numeric_data(column):
    return pd.to_numeric(
        df[column],
        errors="coerce"
    ).fillna(0)


def total_engagement():
    columns = engagement_columns()

    if not columns:
        return pd.Series(0, index=df.index)

    result = pd.DataFrame({
        col: numeric_data(col)
        for col in columns
    })

    return result.sum(axis=1)


def show_no_data():
    st.info("📂 Please upload your CSV dataset from the sidebar.")


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.header("📊 Dashboard")

    if df is None:
        show_no_data()

    else:
        platform = find_column(["platform"])
        theme = find_column([
            "content_theme", "theme"
        ])
        content_format = find_column([
            "content_format", "format"
        ])
        date_col = find_column([
            "post_date", "date"
        ])

        engagement = engagement_columns()

        total_posts = len(df)

        total_platforms = (
            df[platform].nunique()
            if platform else 0
        )

        total_formats = (
            df[content_format].nunique()
            if content_format else 0
        )

        total_engagement_value = (
            total_engagement().sum()
            if engagement else 0
        )

        st.subheader("Key Performance Indicators")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Posts", f"{total_posts:,}")
        c2.metric("Platforms", total_platforms)
        c3.metric("Content Formats", total_formats)
        c4.metric(
            "Total Engagement",
            f"{total_engagement_value:,.0f}"
        )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            if platform:
                st.subheader("🌐 Platform Analysis")
                st.bar_chart(
                    df[platform].fillna("Unknown").value_counts()
                )

            if theme:
                st.subheader("🎯 Content Theme Analysis")
                st.bar_chart(
                    df[theme].fillna("Unknown").value_counts()
                )

        with col2:
            if content_format:
                st.subheader("📝 Content Format Analysis")
                st.bar_chart(
                    df[content_format].fillna("Unknown").value_counts()
                )

            if engagement:
                st.subheader("📈 Engagement Analysis")

                totals = {
                    col: numeric_data(col).sum()
                    for col in engagement
                }

                st.bar_chart(pd.Series(totals))

        if date_col:
            st.subheader("📅 Posting Trend")

            dates = pd.to_datetime(
                df[date_col],
                errors="coerce"
            )

            trend = (
                dates.dropna()
                .dt.date.value_counts()
                .sort_index()
            )

            if not trend.empty:
                st.line_chart(trend)
            else:
                st.info("No valid dates found.")

        st.divider()

        st.subheader("📋 Dataset Preview")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# BRAND ANALYSIS
# ==========================================

elif page == "Brand Analysis":

    st.header("🏷️ Brand Analysis")

    if df is None:
        show_no_data()

    else:
        caption = find_column([
            "caption", "content", "post_content"
        ])

        theme = find_column([
            "content_theme", "theme"
        ])

        platform = find_column(["platform"])

        engagement = engagement_columns()

        st.success("Brand Dataset Loaded Successfully!")

        st.subheader("Brand Overview")

        avg_words = 0

        if caption:
            word_counts = (
                df[caption]
                .fillna("")
                .astype(str)
                .str.split()
                .str.len()
            )

            avg_words = word_counts.mean()

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Posts", len(df))

        c2.metric(
            "Average Caption Words",
            round(avg_words, 1)
        )

        c3.metric(
            "Content Themes",
            df[theme].nunique() if theme else 0
        )

        st.divider()

        if caption:

            captions = (
                df[caption]
                .dropna()
                .astype(str)
            )

            st.subheader("📝 Caption Analysis")

            st.metric("Total Captions", len(captions))

            st.dataframe(
                df[[caption]].head(10),
                use_container_width=True
            )

            # BRAND VOICE ANALYSIS

            st.subheader("🎨 Brand Voice Indicators")

            words = {
                "Positive": [
                    "love", "happy", "great", "amazing"
                ],
                "Professional": [
                    "quality", "service", "trusted"
                ],
                "Friendly": [
                    "welcome", "thank", "together"
                ],
                "Promotional": [
                    "offer", "shop", "new", "buy"
                ]
            }

            full_text = " ".join(
                captions
            ).lower()

            scores = {}

            for tone, terms in words.items():

                scores[tone] = sum(
                    len(
                        re.findall(
                            r"\b" + re.escape(word) + r"\b",
                            full_text
                        )
                    )
                    for word in terms
                )

            st.bar_chart(pd.Series(scores))

            st.caption(
                "Keyword-based indicators, not AI predictions."
            )

            # HASHTAG ANALYSIS

            st.subheader("#️⃣ Hashtag Analysis")

            hashtags = []

            for item in captions:
                hashtags.extend(
                    re.findall(
                        r"#\w+",
                        item.lower()
                    )
                )

            if hashtags:

                hashtag_counts = (
                    pd.Series(hashtags)
                    .value_counts()
                    .head(10)
                )

                st.bar_chart(hashtag_counts)

                st.metric(
                    "Total Hashtags",
                    len(hashtags)
                )

            else:
                st.info("No hashtags found.")

        else:
            st.warning("Caption column not found in dataset.")

        st.divider()

        if theme:
            st.subheader("🎯 Content Theme Analysis")

            st.bar_chart(
                df[theme].fillna("Unknown").value_counts()
            )

        if platform:
            st.subheader("🌐 Platform-wise Analysis")

            st.bar_chart(
                df[platform].fillna("Unknown").value_counts()
            )

        # BEST PERFORMING CONTENT

        if engagement and caption:

            st.divider()

            st.subheader("🏆 Best Performing Content")

            result = df.copy()

            for col in engagement:
                result[col] = pd.to_numeric(
                    result[col],
                    errors="coerce"
                ).fillna(0)

            result["Total Engagement"] = (
                result[engagement].sum(axis=1)
            )

            columns = [
                caption,
                "Total Engagement"
            ]

            if platform:
                columns.insert(1, platform)

            st.dataframe(
                result.nlargest(
                    5,
                    "Total Engagement"
                )[columns],
                use_container_width=True,
                hide_index=True
            )


# ==========================================
# CONTENT GENERATION
# ==========================================

elif page == "Content Generation":

    st.header("✍️ Content Generation")

    st.write(
        "Create social media content drafts "
        "for different platforms."
    )

    platform = st.selectbox(
        "Select Platform",
        [
            "Instagram",
            "Facebook",
            "LinkedIn"
        ]
    )

    topic = st.text_input(
        "Enter Content Topic",
        placeholder="Example: New Product Launch"
    )

    tone = st.selectbox(
        "Select Tone",
        [
            "Professional",
            "Friendly",
            "Creative",
            "Informative"
        ]
    )

    if st.button("✨ Generate Content"):

        if topic.strip():

            st.subheader("Generated Content Draft")

            draft = (
                f"🌟 Discover something amazing!\n\n"
                f"We are excited to share our thoughts "
                f"about {topic.strip()}.\n\n"
                f"Stay connected with us for more updates!\n\n"
                f"#Brand #SocialMedia #{topic.strip().replace(' ', '')}"
            )

            if tone == "Professional":
                draft = (
                    f"We are pleased to share an update "
                    f"about {topic.strip()}.\n\n"
                    f"Our commitment is to provide quality "
                    f"and value to our audience.\n\n"
                    f"Follow us for more information."
                )

            elif tone == "Friendly":
                draft = (
                    f"Hey everyone! 👋\n\n"
                    f"We are excited to talk about "
                    f"{topic.strip()}!\n\n"
                    f"Thank you for being part of our journey! ❤️"
                )

            elif tone == "Informative":
                draft = (
                    f"📌 Topic: {topic.strip()}\n\n"
                    f"Learn more about {topic.strip()} "
                    f"and discover useful information.\n\n"
                    f"Follow us for more updates."
                )

            st.text_area(
                "Content Preview",
                value=draft,
                height=200
            )

            st.success(
                f"Draft prepared for {platform}!"
            )

            st.download_button(
                "⬇️ Download Content",
                data=draft,
                file_name="social_media_content.txt",
                mime="text/plain"
            )

            st.info(
                "This is a template-based sample draft. "
                "An external AI model is not connected."
            )

        else:
            st.warning("Please enter a content topic.")


# ==========================================
# IMAGE ANALYSIS
# ==========================================

elif page == "Image Analysis":

    st.header("🖼️ Image Analysis")

    st.write(
        "Upload and preview your social media images."
    )

    image = st.file_uploader(
        "Upload Image",
        type=["jpg", "jpeg", "png"],
        key="image_upload"
    )

    if image:

        st.subheader("Uploaded Image")

        st.image(
            image,
            caption=image.name,
            use_container_width=True
        )

        st.success("Image uploaded successfully!")

        st.write("Image File Details")

        st.write("File Name:", image.name)

        st.write(
            "File Size:",
            f"{image.size / 1024:.2f} KB"
        )

        st.info(
            "AI image recognition and object detection "
            "can be integrated as a future enhancement."
        )


# ==========================================
# VIDEO ANALYSIS
# ==========================================

elif page == "Video Analysis":

    st.header("🎬 Video Analysis")

    st.write(
        "Upload and preview your social media videos."
    )

    video = st.file_uploader(
        "Upload Video",
        type=["mp4", "mov", "avi"],
        key="video_upload"
    )

    if video:

        st.subheader("Uploaded Video")

        st.video(video)

        st.success("Video uploaded successfully!")

        st.write("Video File Details")

        st.write("File Name:", video.name)

        st.write(
            "File Size:",
            f"{video.size / (1024 * 1024):.2f} MB"
        )

        st.info(
            "AI video recognition and content analysis "
            "can be integrated as a future enhancement."
        )


# ==========================================
# PERFORMANCE ANALYTICS
# ==========================================

elif page == "Performance Analytics":

    st.header("📈 Performance Analytics")

    if df is None:
        show_no_data()

    else:

        engagement = engagement_columns()

        platform = find_column(["platform"])

        content_format = find_column([
            "content_format", "format"
        ])

        # ENGAGEMENT METRICS

        if engagement:

            st.subheader("📊 Engagement Metrics")

            totals = {
                col: numeric_data(col).sum()
                for col in engagement
            }

            st.bar_chart(pd.Series(totals))

            st.metric(
                "Overall Engagement",
                f"{sum(totals.values()):,.0f}"
            )

        else:
            st.warning(
                "No engagement columns found in the dataset."
            )

        st.divider()

        # PLATFORM PERFORMANCE

        if platform:

            st.subheader("🌐 Platform Performance")

            platform_data = (
                df[platform]
                .fillna("Unknown")
                .value_counts()
            )

            st.bar_chart(platform_data)

        # CONTENT FORMAT PERFORMANCE

        if content_format:

            st.subheader("📝 Content Format Performance")

            format_data = (
                df[content_format]
                .fillna("Unknown")
                .value_counts()
            )

            st.bar_chart(format_data)

        # TOP PERFORMING POSTS

        if engagement:

            st.divider()

            st.subheader("🏆 Top Performing Posts")

            result = df.copy()

            result["Total Engagement"] = (
                total_engagement()
            )

            st.dataframe(
                result.nlargest(
                    5,
                    "Total Engagement"
                ),
                use_container_width=True,
                hide_index=True
            )

        # DATASET

        st.divider()

        st.subheader("📋 Complete Dataset")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<center>📊 Brand Intelligence Platform | "
    "Multimodal AI Social Media Content</center>",
    unsafe_allow_html=True
)