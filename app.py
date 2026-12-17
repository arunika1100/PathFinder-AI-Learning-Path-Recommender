import streamlit as st
import json
from dotenv import load_dotenv
from ai_engine import LearningPathEngine

load_dotenv()

st.set_page_config(page_title="PathFinder AI", page_icon="🎓", layout="wide")


@st.cache_resource
def get_engine():
    return LearningPathEngine()


if "profile_created" not in st.session_state:
    st.session_state.profile_created = False

if "user_profile" not in st.session_state:
    st.session_state.user_profile = {}

if "roadmap" not in st.session_state:
    st.session_state.roadmap = None

if "adapted_roadmap" not in st.session_state:
    st.session_state.adapted_roadmap = None


st.sidebar.title("🎓 PathFinder AI")
st.sidebar.caption("Your AI-powered learning companion")

page = st.sidebar.radio(
    "Navigation",
    [
        "Learner Profile",
        "Learning Dashboard",
        "Personalized Roadmap",
        "AI Mentor & Adaptation",
    ],
)


# 1. LEARNER PROFILE
if page == "Learner Profile":

    st.title("👤 Build Your Learning Profile")
    st.write(
        "Tell us about your career goal and current skills. "
        "PathFinder AI will generate a personalized learning journey."
    )

    with st.form("profile_form"):

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Your Name")
            goal = st.text_input(
                "Target Career Role", placeholder="e.g. AI Engineer, Data Scientist"
            )
            experience = st.selectbox(
                "Experience Level", ["Beginner", "Intermediate", "Advanced"]
            )

        with col2:
            weekly_hours = st.slider("Available Study Hours per Week", 5, 40, 15)
            current_skills = st.text_area(
                "Your Current Skills", placeholder="e.g. Python, SQL, Excel"
            )

        interests = st.multiselect(
            "Areas of Interest",
            [
                "Machine Learning",
                "Generative AI",
                "Natural Language Processing",
                "Computer Vision",
                "Data Science",
                "Deep Learning",
                "MLOps",
            ],
        )

        submitted = st.form_submit_button(
            "Generate My AI Learning Path 🚀", type="primary"
        )

    if submitted:

        if not name.strip() or not goal.strip():
            st.error("Please enter your name and target career role.")

        elif not interests:
            st.error("Please select at least one area of interest.")

        else:
            profile = {
                "name": name.strip(),
                "goal": goal.strip(),
                "experience": experience,
                "weekly_hours": weekly_hours,
                "current_skills": current_skills.strip(),
                "interests": interests,
            }

            try:
                with st.spinner(
                    "Gemini AI is analyzing your profile and building your roadmap..."
                ):
                    engine = get_engine()

                    roadmap = engine.analyze_profile_and_generate_path(
                        profile["goal"],
                        profile["experience"],
                        profile["interests"],
                        profile["weekly_hours"],
                        profile["current_skills"],
                    )

                st.session_state.user_profile = profile
                st.session_state.roadmap = roadmap
                st.session_state.adapted_roadmap = None
                st.session_state.profile_created = True

                st.success("Your personalized AI learning roadmap is ready!")
                st.info(
                    "Open Learning Dashboard or Personalized Roadmap "
                    "from the sidebar."
                )

            except Exception as e:
                st.error(f"Could not generate roadmap: {e}")


# 2. LEARNING DASHBOARD
elif page == "Learning Dashboard":

    st.title("📊 Your Learning Dashboard")

    if not st.session_state.profile_created:
        st.warning("Please create your learner profile first.")

    else:
        profile = st.session_state.user_profile
        roadmap = st.session_state.adapted_roadmap or st.session_state.roadmap

        st.subheader(f"Welcome, {profile['name']}!")

        col1, col2, col3 = st.columns(3)

        col1.metric("Target Role", roadmap["target_role"])
        col2.metric("Estimated Duration", roadmap["estimated_duration"])
        col3.metric("Weekly Study Hours", f"{profile['weekly_hours']} hrs")

        st.divider()

        st.subheader("🎯 Identified Skill Gaps")

        for gap in roadmap.get("skill_gaps", []):
            if isinstance(gap, dict):
                st.markdown(
                    f"**{gap.get('skill', 'Skill')}** — " f"{gap.get('reason', '')}"
                )
            else:
                st.write(f"• {gap}")

        st.divider()

        st.subheader("🗺️ Learning Journey Overview")

        milestones = roadmap.get("milestones", [])

        for milestone in milestones:
            st.write(
                f"**{milestone.get('id', '')}. "
                f"{milestone.get('title', 'Milestone')}**"
            )
            st.caption(f"Duration: {milestone.get('duration', 'Not specified')}")

        st.divider()

        st.subheader("Why this roadmap?")

        st.write(
            roadmap.get(
                "personalization_explanation",
                "Personalized using your learner profile.",
            )
        )


# 3. PERSONALIZED ROADMAP
elif page == "Personalized Roadmap":

    st.title("🗺️ Your Personalized Learning Roadmap")

    if not st.session_state.profile_created:
        st.warning("Please create your learner profile first.")

    else:
        roadmap = st.session_state.adapted_roadmap or st.session_state.roadmap

        for milestone in roadmap.get("milestones", []):

            title = milestone.get("title", "Learning Milestone")

            with st.expander(
                f"Milestone {milestone.get('id', '')}: {title}"
                f" | {milestone.get('duration', '')}",
                expanded=False,
            ):

                st.write("**Learning Objective**")
                st.write(milestone.get("objective", "Not specified"))

                st.write("**Skills to Develop**")
                for skill in milestone.get("skills", []):
                    st.write(f"• {skill}")

                st.write("**Recommended Courses**")
                for course in milestone.get("courses", []):
                    st.write(f"• {course}")

                st.write("**Practical Projects**")
                for project in milestone.get("projects", []):
                    st.write(f"• {project}")

                st.write("**Learning Resources**")
                for resource in milestone.get("resources", []):
                    st.write(f"• {resource}")


# 4. AI MENTOR AND ADAPTATION
elif page == "AI Mentor & Adaptation":

    st.title("🤖 AI Learning Mentor")
    st.write(
        "Get explanations for your learning milestones "
        "and adapt your roadmap based on your progress."
    )

    if not st.session_state.profile_created:
        st.warning("Please create your learner profile first.")

    else:
        profile = st.session_state.user_profile

        roadmap = st.session_state.adapted_roadmap or st.session_state.roadmap

        milestones = roadmap.get("milestones", [])

        st.subheader("Ask AI to explain a milestone")

        selected_title = st.selectbox(
            "Choose a learning milestone",
            [m.get("title", "Milestone") for m in milestones],
        )

        if st.button("Generate AI Explanation"):

            selected = next(m for m in milestones if m.get("title") == selected_title)

            try:
                with st.spinner("AI Mentor is preparing your explanation..."):
                    engine = get_engine()
                    explanation = engine.explain_recommendation(selected, profile)

                st.markdown(explanation)

            except Exception as e:
                st.error(f"Explanation failed: {e}")

        st.divider()

        st.subheader("🔄 Adaptive Learning")

        performance = st.selectbox(
            "How is your learning progress?",
            [
                "Struggling with concepts",
                "Making normal progress",
                "Learning faster than expected",
            ],
        )

        feedback = st.text_area(
            "Describe your progress or difficulty",
            placeholder="e.g. I am struggling with Python fundamentals...",
        )

        if st.button("Adapt My Learning Roadmap"):

            try:
                with st.spinner("Gemini AI is adapting your learning roadmap..."):
                    engine = get_engine()

                    revised = engine.dynamic_adaptive_adjustment(
                        roadmap, performance, feedback
                    )

                st.session_state.adapted_roadmap = revised

                st.success("Your roadmap has been updated!")

                st.write(
                    revised.get(
                        "adaptation_summary",
                        revised.get("personalization_explanation", ""),
                    )
                )

                st.info("Open Personalized Roadmap to view the revised milestones.")

            except Exception as e:
                st.error(f"Roadmap adaptation failed: {e}")

        st.divider()

        st.download_button(
            "Download My Learning Roadmap (JSON)",
            data=json.dumps(roadmap, indent=4),
            file_name="pathfinder_learning_roadmap.json",
            mime="application/json",
        )
