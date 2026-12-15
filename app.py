
import os
import streamlit as st
import pandas as pd

from modules.persona import PersonaGenerator
from modules.behaviour import BehaviourAnalyzer
from modules.memory import UserMemory
from modules.psychology import PsychologyGenerator
from modules.survey import SurveyEngine
from modules.product_testing import FeatureTestingEngine
from modules.analytics import AnalyticsEngine
from modules.report import ResearchReportGenerator
from modules.journey import JourneySimulator
from modules.agents import MultiAgentOrchestrator


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Synthetic User Research",
    page_icon="",
    layout="wide"
)

st.title("Generation of Synthetic Users Using Gen-AI")

st.caption(
    "AI-powered synthetic customer generation and product research platform"
)


# ==================================================
# MODULE INITIALIZATION
# ==================================================

@st.cache_resource
def initialize_modules():

    behaviour = BehaviourAnalyzer()
    persona = PersonaGenerator()
    memory = UserMemory()
    psychology = PsychologyGenerator()
    survey = SurveyEngine()
    feature_testing = FeatureTestingEngine()

    journey = JourneySimulator(
        behaviour_analyzer=behaviour
    )

    analytics = AnalyticsEngine()
    report = ResearchReportGenerator()

    orchestrator = MultiAgentOrchestrator(
        persona_generator=persona,
        behaviour_analyzer=behaviour,
        psychology_generator=psychology,
        survey_engine=survey,
        feature_engine=feature_testing,
        journey_simulator=journey,
        user_memory=memory
    )

    return {
        "persona": persona,
        "behaviour": behaviour,
        "memory": memory,
        "psychology": psychology,
        "survey": survey,
        "feature_testing": feature_testing,
        "analytics": analytics,
        "report": report,
        "journey": journey,
        "orchestrator": orchestrator
    }


try:

    modules = initialize_modules()

except Exception as error:

    st.error(
        f"Unable to initialize the application: {error}"
    )

    st.stop()


persona_generator = modules["persona"]
behaviour_analyzer = modules["behaviour"]
memory = modules["memory"]
psychology_generator = modules["psychology"]
survey_engine = modules["survey"]
feature_engine = modules["feature_testing"]
analytics_engine = modules["analytics"]
report_generator = modules["report"]
journey_simulator = modules["journey"]
orchestrator = modules["orchestrator"]


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "personas": [],
    "behaviour_results": {},
    "psychology_results": {},
    "survey_questions": [],
    "survey_responses": None,
    "survey_comparison": None,
    "feature_evaluations": None,
    "feature_ranking": None,
    "feature_segment_ranking": None,
    "retrieved_memory": None,
    "journey_results": [],
    "multi_agent_results": None,
    "generated_report_bytes": None,
    "generated_report_name": None
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def get_persona_ids():

    return [
        persona["user_id"]
        for persona in st.session_state.personas
    ]


def show_persona_selector(key):

    personas = st.session_state.personas

    if not personas:

        st.warning(
            "Generate synthetic users first in Persona Generation."
        )

        return None

    persona_ids = get_persona_ids()

    selected_id = st.selectbox(
        "Select a synthetic user",
        persona_ids,
        format_func=lambda user_id: next(
            (
                f"{p['name']} ({p['occupation']})"
                for p in personas
                if p["user_id"] == user_id
            ),
            user_id
        ),
        key=key
    )

    return next(
        p for p in personas
        if p["user_id"] == selected_id
    )


def show_persona_details(persona):

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Age",
        persona["age"]
    )

    col2.metric(
        "Monthly Income",
        f"₹{persona['monthly_income']:,}"
    )

    col3.metric(
        "Shopping Budget",
        f"₹{persona['shopping_budget']:,}"
    )

    st.write("**Name:**", persona["name"])
    st.write("**Gender:**", persona["gender"])
    st.write("**Age Group:**", persona["age_group"])
    st.write("**Occupation:**", persona["occupation"])
    st.write("**Location:**", persona["location"])
    st.write(
        "**Interests:**",
        ", ".join(persona["interests"])
    )
    st.write("**User ID:**", persona["user_id"])


def invalidate_report():

    st.session_state.generated_report_bytes = None
    st.session_state.generated_report_name = None


# ==================================================
# PSYCHOLOGY DISPLAY HELPER
# ==================================================

def show_psychology_analysis(psychology, motivation):

    # --------------------------------------------------
    # PSYCHOLOGICAL PROFILE
    # --------------------------------------------------

    st.markdown("### Psychological Profile")

    trait_columns = st.columns(3)

    traits = [
        ("Risk Tolerance", "risk_tolerance"),
        ("Decision Style", "decision_style"),
        ("Brand Loyalty", "brand_loyalty")
    ]

    for column, (label, key) in zip(
        trait_columns,
        traits
    ):

        with column:

            column.metric(
                label,
                psychology.get(key, "Not available")
            )

    st.markdown("**Primary Buying Motivation**")

    st.write(
        psychology.get(
            "buying_motivation",
            "Not available"
        )
    )

    possible_motivations = psychology.get(
        "possible_motivations",
        []
    )

    if possible_motivations:

        with st.expander("View Other Possible Motivations"):

            for item in possible_motivations:

                st.write(f"- {item}")

    st.divider()

    # --------------------------------------------------
    # AI MOTIVATION ANALYSIS
    # --------------------------------------------------

    st.markdown("### AI-Powered Motivation Analysis")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Primary Motivation**")

        st.write(
            motivation.get(
                "primary_motivation",
                "Not available"
            )
        )

    with col2:

        st.markdown("**Secondary Motivation**")

        st.write(
            motivation.get(
                "secondary_motivation",
                "Not available"
            )
        )

    st.markdown("**Explanation**")

    st.write(
        motivation.get(
            "explanation",
            "Not available"
        )
    )

    # --------------------------------------------------
    # FINANCIAL AFFORDABILITY
    # --------------------------------------------------

    affordability_status = motivation.get(
        "affordability_status"
    )

    if affordability_status:

        st.divider()

        st.markdown("### Financial Affordability Analysis")

        if affordability_status == "Within Shopping Budget":

            st.success(
                "The product is within the consumer's allocated "
                "shopping budget."
            )

        else:

            st.warning(
                "The product exceeds the consumer's allocated "
                "shopping budget."
            )

        col1, col2, col3 = st.columns(3)

        budget_difference = motivation.get(
            "budget_difference"
        )

        price_percentage = motivation.get(
            "price_to_income_percentage"
        )

        col1.metric(
            "Affordability Status",
            affordability_status
        )

        if budget_difference is not None:

            if affordability_status == "Within Shopping Budget":

                col2.metric(
                    "Remaining Budget",
                    f"₹{budget_difference:,.2f}"
                )

            else:

                col2.metric(
                    "Budget Exceeded",
                    f"₹{budget_difference:,.2f}"
                )

        if price_percentage is not None:

            col3.metric(
                "Price / Monthly Income",
                f"{price_percentage:.2f}%"
            )

        explanation = motivation.get(
            "affordability_explanation"
        )

        if explanation:

            st.info(explanation)

    st.divider()

    # --------------------------------------------------
    # PURCHASE TRIGGERS AND POTENTIAL CONCERNS
    # --------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### Purchase Triggers")

        triggers = motivation.get(
            "purchase_triggers",
            []
        )

        if triggers:

            for item in triggers:

                st.write(f"- {item}")

        else:

            st.info("No purchase triggers available.")

    with col2:

        st.markdown("### Potential Concerns")

        concerns = motivation.get(
            "potential_concerns",
            []
        )

        if concerns:

            for item in concerns:

                st.write(f"- {item}")

        else:

            st.info("No potential concerns available.")

    st.caption(
        "Psychological attributes and motivations are simulated "
        "consumer-research outputs, not clinical or verified "
        "individual assessments."
    )


# ==================================================
# MULTI-AGENT RESULT SYNCHRONIZATION
# ==================================================

def synchronize_multi_agent_results(results):

    """
    Synchronize the completed multi-agent workflow with the
    existing application modules.
    """

    personas = results["personas"]

    st.session_state.personas = personas

    # Behaviour and purchase results

    behaviour_map = {}

    for persona, purchase, behaviour in zip(
        personas,
        results["purchase_results"],
        results["behaviour_results"]
    ):

        if isinstance(purchase, dict):

            combined_result = purchase.copy()

        else:

            combined_result = {
                "purchase_result": purchase
            }

        combined_result.setdefault(
            "user_id",
            persona["user_id"]
        )

        if isinstance(behaviour, dict):

            combined_result.setdefault(
                "behaviour",
                behaviour.get(
                    "behaviour",
                    "Not available"
                )
            )

        else:

            combined_result.setdefault(
                "behaviour",
                behaviour
            )

        behaviour_map[persona["user_id"]] = combined_result

    st.session_state.behaviour_results = behaviour_map

    # Psychology results

    psychology_map = {}

    for item in results["psychology_results"]:

        psychology_map[item["user_id"]] = {
            "psychology": item["psychology"],
            "motivation": item["motivation"]
        }

    st.session_state.psychology_results = psychology_map

    # Survey results

    st.session_state.survey_questions = (
        results["survey_questions"]
    )

    st.session_state.survey_responses = (
        results["survey_responses"]
    )

    st.session_state.survey_comparison = (
        results["survey_comparison"]
    )

    # Product feature results

    st.session_state.feature_evaluations = (
        results["feature_evaluations"]
    )

    st.session_state.feature_ranking = (
        results["feature_ranking"]
    )

    st.session_state.feature_segment_ranking = (
        results["segment_feature_ranking"]
    )

    # Customer journeys

    st.session_state.journey_results = results["journeys"]

    invalidate_report()


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a module",
    [
        "Dashboard",
        "1. Persona Generation",
        "2. Behaviour Analysis",
        "3. User Memory",
        "4. Psychology Analysis",
        "5. Survey Engine",
        "6. Product Feature Testing",
        "7. Analytics Dashboard",
        "8. Research Report Generation",
        "9. Customer Journey Simulation",
        "10. Multi-Agent Orchestration"
    ]
)


# ==================================================
# DASHBOARD
# ==================================================

if page == "Dashboard":

    st.header("Research Dashboard")

    personas = st.session_state.personas

    responses = st.session_state.survey_responses

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Generated Users",
        len(personas)
    )

    col2.metric(
        "Behaviour Analyses",
        len(st.session_state.behaviour_results)
    )

    col3.metric(
        "Survey Responses",
        len(responses)
        if responses is not None
        else 0
    )

    col4.metric(
        "Customer Journeys",
        len(st.session_state.journey_results)
    )

    st.divider()

    st.subheader("Project Modules")

    module_data = {
        "Module": [
            "Persona Generation",
            "Behaviour Analysis",
            "User Memory",
            "Psychology Analysis",
            "Survey Engine",
            "Product Feature Testing",
            "Analytics Dashboard",
            "Research Report Generation",
            "Customer Journey Simulation",
            "Multi-Agent Orchestration"
        ],
        "Purpose": [
            "Generate diverse synthetic customer profiles",
            "Analyse behaviour and estimate purchase intention",
            "Store customer profiles and interaction history",
            "Analyse simulated motivations and buying triggers",
            "Generate survey responses and compare segments",
            "Evaluate and rank product features",
            "Visualize synthetic research data and analytics",
            "Generate downloadable PDF research reports",
            "Simulate customer interactions across journey stages",
            "Coordinate all research agents into one workflow"
        ]
    }

    st.dataframe(
        pd.DataFrame(module_data),
        use_container_width=True,
        hide_index=True
    )

    if personas:

        st.subheader("Recently Generated Synthetic Users")

        st.dataframe(
            pd.DataFrame(personas),
            use_container_width=True,
            hide_index=True
        )

    if st.session_state.multi_agent_results:

        st.success(
            "Multi-agent research workflow has been completed."
        )

    st.info(
        "All generated profiles, predictions and research findings "
        "are synthetic simulations, not actual customer evidence."
    )


# ==================================================
# MODULE 1: PERSONA GENERATION
# ==================================================

elif page == "1. Persona Generation":

    st.header("Synthetic Persona Generation")

    st.write(
        "Generate diverse synthetic customers with different "
        "demographics, occupations and interests."
    )

    count = st.slider(
        "Number of synthetic users",
        min_value=1,
        max_value=50,
        value=10
    )

    age_groups = st.multiselect(
        "Select age groups",
        ["Young", "Adult", "Middle-aged", "Senior"],
        default=[
            "Young",
            "Adult",
            "Middle-aged",
            "Senior"
        ]
    )

    if st.button(
        "Generate Synthetic Users",
        type="primary"
    ):

        if not age_groups:

            st.warning("Select at least one age group.")

        else:

            try:

                with st.spinner("Generating synthetic users..."):

                    personas = (
                        persona_generator.generate_multiple_personas(
                            count=count,
                            selected_age_groups=age_groups
                        )
                    )

                    for persona in personas:

                        memory.save_user(persona)

                    st.session_state.personas = personas

                    st.session_state.behaviour_results = {}
                    st.session_state.psychology_results = {}

                    st.session_state.survey_questions = []
                    st.session_state.survey_responses = None
                    st.session_state.survey_comparison = None

                    st.session_state.feature_evaluations = None
                    st.session_state.feature_ranking = None
                    st.session_state.feature_segment_ranking = None

                    st.session_state.journey_results = []
                    st.session_state.multi_agent_results = None

                    st.session_state.retrieved_memory = None

                    invalidate_report()

                st.success(
                    f"Successfully generated and saved "
                    f"{len(personas)} users."
                )

            except Exception as error:

                st.error(
                    f"Persona generation failed: {error}"
                )

    if st.session_state.personas:

        st.divider()

        st.subheader("Generated Customer Profiles")

        st.dataframe(
            pd.DataFrame(st.session_state.personas),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Personas as CSV",
            data=pd.DataFrame(
                st.session_state.personas
            ).to_csv(index=False).encode("utf-8"),
            file_name="synthetic_personas.csv",
            mime="text/csv"
        )


# ==================================================
# MODULE 2: BEHAVIOUR ANALYSIS
# ==================================================

elif page == "2. Behaviour Analysis":

    st.header("Consumer Behaviour Analysis")

    persona = show_persona_selector("behaviour_user")

    if persona:

        show_persona_details(persona)

        st.divider()

        product_category = st.selectbox(
            "Product Category",
            list(behaviour_analyzer.category_interests.keys()),
            key="behaviour_category"
        )

        product_price = st.number_input(
            "Product Price (₹)",
            min_value=1,
            value=15000,
            step=500,
            key="behaviour_price"
        )

        if st.button(
            "Analyse Purchase Intention",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Analysing consumer behaviour..."
                ):

                    result = (
                        behaviour_analyzer.predict_purchase_intention(
                            persona,
                            product_price,
                            product_category
                        )
                    )

                    memory.save_interaction(
                        persona["user_id"],
                        result
                    )

                    st.session_state.behaviour_results[
                        persona["user_id"]
                    ] = result

                    invalidate_report()

                st.success("Behaviour analysis completed.")

            except Exception as error:

                st.error(f"Analysis failed: {error}")

        result = st.session_state.behaviour_results.get(
            persona["user_id"]
        )

        if result:

            st.divider()

            st.subheader("Purchase Intention Results")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Purchase Intention Score",
                f"{result['purchase_intention_score']}%"
            )

            col2.metric(
                "Purchase Likelihood",
                result["purchase_likelihood"]
            )

            col3.metric(
                "Consumer Behaviour",
                result["behaviour"]
            )

            st.write(
                "**Product:**",
                result["product_category"]
            )

            st.write(
                "**Price:**",
                f"₹{result['product_price']:,}"
            )

            st.write(
                "**Matching Interests:**",
                ", ".join(result["matching_interests"])
                if result["matching_interests"]
                else "None"
            )

            score_data = pd.DataFrame({
                "Factor": [
                    "Affordability",
                    "Interest Match",
                    "Income Suitability"
                ],
                "Score": [
                    result["affordability_score"],
                    result["interest_score"],
                    result["income_suitability_score"]
                ]
            })

            st.subheader("Score Breakdown")

            st.bar_chart(
                score_data.set_index("Factor")
            )

            st.caption(
                "Purchase intention is a heuristic simulated score, "
                "not a statistically validated probability."
            )


# ==================================================
# MODULE 3: USER MEMORY
# ==================================================

elif page == "3. User Memory":

    st.header("Persistent Synthetic User Memory")

    st.write(
        "Retrieve saved customer profiles and their previous "
        "product interactions from the SQLite database."
    )

    user_id = st.text_input(
        "Enter Synthetic User ID",
        placeholder="Example: memory_test_001"
    )

    if st.button(
        "Retrieve User Memory",
        type="primary"
    ):

        if not user_id.strip():

            st.warning("Please enter a user ID.")

        else:

            try:

                summary = memory.get_memory_summary(
                    user_id.strip()
                )

                if summary is None:

                    st.warning(
                        "No saved user found with this ID."
                    )

                else:

                    st.session_state.retrieved_memory = summary

            except Exception as error:

                st.error(
                    f"Memory retrieval failed: {error}"
                )

    summary = st.session_state.retrieved_memory

    if summary:

        st.divider()

        st.subheader("Saved User Profile")

        st.write("**Name:**", summary["name"])
        st.write("**Occupation:**", summary["occupation"])
        st.write("**Location:**", summary["location"])

        st.write(
            "**Interests:**",
            ", ".join(summary["interests"])
        )

        st.metric(
            "Total Previous Interactions",
            summary["total_interactions"]
        )

        st.subheader("Interaction History")

        if summary["previous_interactions"]:

            history = pd.DataFrame(
                summary["previous_interactions"]
            )

            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No previous interactions found.")


# ==================================================
# MODULE 4: PSYCHOLOGY ANALYSIS
# ==================================================

elif page == "4. Psychology Analysis":

    st.header("Consumer Psychology and Motivation Analysis")

    persona = show_persona_selector("psychology_user")

    if persona:

        show_persona_details(persona)

        st.divider()

        product_category = st.selectbox(
            "Product Category",
            list(behaviour_analyzer.category_interests.keys()),
            key="psychology_category"
        )

        product_price = st.number_input(
            "Product Price (₹)",
            min_value=1,
            value=15000,
            step=500,
            key="psychology_price"
        )

        if st.button(
            "Generate Psychology Analysis",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Generating motivation analysis..."
                ):

                    psychology = (
                        psychology_generator.generate_psychology(
                            persona
                        )
                    )

                    motivation = (
                        psychology_generator.analyze_motivation(
                            persona,
                            product_category,
                            product_price,
                            psychology
                        )
                    )

                    st.session_state.psychology_results[
                        persona["user_id"]
                    ] = {
                        "psychology": psychology,
                        "motivation": motivation
                    }

                    invalidate_report()

                st.success(
                    "Psychology analysis completed."
                )

            except Exception as error:

                st.error(
                    f"Psychology analysis failed: {error}"
                )

        result = st.session_state.psychology_results.get(
            persona["user_id"]
        )

        if result:

            st.divider()

            show_psychology_analysis(
                result["psychology"],
                result["motivation"]
            )


# ==================================================
# MODULE 5: SURVEY ENGINE
# ==================================================

elif page == "5. Survey Engine":

    st.header("Synthetic Interview and Survey Engine")

    if not st.session_state.personas:

        st.warning(
            "Generate synthetic users before running a survey."
        )

    else:

        product_category = st.selectbox(
            "Product Category",
            list(behaviour_analyzer.category_interests.keys()),
            key="survey_category"
        )

        num_questions = st.slider(
            "Number of survey questions",
            min_value=3,
            max_value=10,
            value=5
        )

        if st.button(
            "Generate Survey Questions",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Generating survey questions..."
                ):

                    questions = (
                        survey_engine.generate_survey_questions(
                            product_category,
                            num_questions
                        )
                    )

                    st.session_state.survey_questions = questions
                    st.session_state.survey_responses = None
                    st.session_state.survey_comparison = None

                    invalidate_report()

                st.success("Survey questions generated.")

            except Exception as error:

                st.error(
                    f"Question generation failed: {error}"
                )

        questions = st.session_state.survey_questions

        if questions:

            st.divider()

            st.subheader("Generated Survey Questions")

            for question in questions:

                st.write(
                    f"**{question['question_id']}.** "
                    f"{question['question']}"
                )

            if st.button("Generate Synthetic Responses"):

                try:

                    with st.spinner(
                        "Generating responses for all synthetic users..."
                    ):

                        responses = survey_engine.generate_responses(
                            st.session_state.personas,
                            questions,
                            product_category
                        )

                        st.session_state.survey_responses = responses
                        st.session_state.survey_comparison = None

                        invalidate_report()

                    st.success(
                        "Synthetic survey responses generated."
                    )

                except Exception as error:

                    st.error(
                        f"Response generation failed: {error}"
                    )

        responses = st.session_state.survey_responses

        if responses is not None:

            st.divider()

            st.subheader("Synthetic Survey Responses")

            st.metric(
                "Total Responses",
                len(responses)
            )

            st.dataframe(
                responses,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Survey Responses",
                data=responses.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="synthetic_survey_responses.csv",
                mime="text/csv"
            )

            st.subheader("Response Comparison Across Segments")

            segment_by = st.selectbox(
                "Compare by",
                ["occupation", "age_group", "gender"],
                key="survey_segment"
            )

            if st.button("Compare Customer Segments"):

                try:

                    comparison = survey_engine.compare_segments(
                        responses,
                        segment_by
                    )

                    st.session_state.survey_comparison = comparison

                except Exception as error:

                    st.error(
                        f"Segment comparison failed: {error}"
                    )

            comparison = st.session_state.survey_comparison

            if comparison is not None:

                st.dataframe(
                    comparison,
                    use_container_width=True,
                    hide_index=True
                )

                st.subheader("Average Rating by Segment")

                st.bar_chart(
                    comparison.set_index(segment_by)[
                        "average_rating"
                    ]
                )

                st.subheader("Positive Response Percentage")

                st.bar_chart(
                    comparison.set_index(segment_by)[
                        "positive_response_percentage"
                    ]
                )

                if not comparison.empty:

                    highest_rating = comparison.loc[
                        comparison["average_rating"].idxmax()
                    ]

                    highest_positive = comparison.loc[
                        comparison[
                            "positive_response_percentage"
                        ].idxmax()
                    ]

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Highest Average Rating",
                        str(highest_rating[segment_by]),
                        f"{highest_rating['average_rating']}/5"
                    )

                    col2.metric(
                        "Highest Positive Response",
                        str(highest_positive[segment_by]),
                        f"{highest_positive['positive_response_percentage']}%"
                    )

                st.caption(
                    "Survey findings represent simulated responses, "
                    "not actual customer feedback."
                )


# ==================================================
# MODULE 6: PRODUCT FEATURE TESTING
# ==================================================

elif page == "6. Product Feature Testing":

    st.header("Product Feature Testing and Preference Ranking")

    if not st.session_state.personas:

        st.warning(
            "Generate synthetic users before testing product features."
        )

    else:

        product_category = st.selectbox(
            "Product Category",
            list(behaviour_analyzer.category_interests.keys()),
            key="feature_category"
        )

        feature_text = st.text_area(
            "Enter product features separated by commas",
            value=(
                "Battery Life, Camera Quality, Display Quality, "
                "Processing Speed, Storage Capacity"
            )
        )

        segment_by = st.selectbox(
            "Compare preferences by",
            ["occupation", "age_group", "gender"],
            key="feature_segment"
        )

        if st.button(
            "Evaluate Product Features",
            type="primary"
        ):

            product_features = [
                feature.strip()
                for feature in feature_text.split(",")
                if feature.strip()
            ]

            if len(product_features) < 2:

                st.warning(
                    "Enter at least two features to compare preferences."
                )

            else:

                try:

                    with st.spinner(
                        "Evaluating features for synthetic customers..."
                    ):

                        evaluations = feature_engine.evaluate_features(
                            st.session_state.personas,
                            product_category,
                            product_features
                        )

                        ranking = feature_engine.rank_features(
                            evaluations
                        )

                        segment_ranking = (
                            feature_engine.rank_features_by_segment(
                                evaluations,
                                segment_by
                            )
                        )

                        st.session_state.feature_evaluations = evaluations
                        st.session_state.feature_ranking = ranking

                        st.session_state.feature_segment_ranking = (
                            segment_ranking
                        )

                        invalidate_report()

                    st.success(
                        "Product feature testing completed."
                    )

                except Exception as error:

                    st.error(
                        f"Feature testing failed: {error}"
                    )

        evaluations = st.session_state.feature_evaluations
        ranking = st.session_state.feature_ranking

        segment_ranking = (
            st.session_state.feature_segment_ranking
        )

        if evaluations is not None and ranking is not None:

            st.divider()

            st.subheader("Individual Feature Evaluations")

            st.dataframe(
                evaluations,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Overall Feature Preference Ranking")

            st.dataframe(
                ranking,
                use_container_width=True,
                hide_index=True
            )

            if not ranking.empty:

                st.bar_chart(
                    ranking.set_index("feature")[
                        "average_rating"
                    ]
                )

                best_feature = ranking.iloc[0]

                col1, col2 = st.columns(2)

                col1.metric(
                    "Most Preferred Feature",
                    best_feature["feature"]
                )

                col2.metric(
                    "Average Rating",
                    f"{best_feature['average_rating']}/5"
                )

            st.subheader(
                f"Feature Preferences by "
                f"{segment_by.replace('_', ' ').title()}"
            )

            if segment_ranking is not None:

                st.dataframe(
                    segment_ranking,
                    use_container_width=True,
                    hide_index=True
                )

                if not segment_ranking.empty:

                    winners = segment_ranking[
                        segment_ranking["segment_rank"] == 1
                    ]

                    st.markdown(
                        "**Most Preferred Feature in Each Segment**"
                    )

                    st.dataframe(
                        winners[
                            [
                                segment_by,
                                "feature",
                                "average_rating",
                                "respondent_count"
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True
                    )

            st.download_button(
                "Download Feature Evaluations",
                data=evaluations.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="feature_evaluations.csv",
                mime="text/csv"
            )

            st.download_button(
                "Download Feature Rankings",
                data=ranking.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="feature_rankings.csv",
                mime="text/csv"
            )

            st.caption(
                "All feature evaluations and rankings are based on "
                "simulated synthetic customer preferences."
            )


# ==================================================
# MODULE 7: ANALYTICS DASHBOARD
# ==================================================

elif page == "7. Analytics Dashboard":

    st.header("Synthetic User Research Analytics")

    st.write(
        "Explore demographic patterns, consumer behaviour, "
        "purchase intention, survey findings and product preferences."
    )

    personas = st.session_state.personas
    behaviour_results = st.session_state.behaviour_results

    survey_responses = st.session_state.survey_responses

    feature_evaluations = st.session_state.feature_evaluations
    feature_ranking = st.session_state.feature_ranking

    if not personas:

        st.info(
            "Generate synthetic users first to view research analytics."
        )

    else:

        st.subheader("Overall Research Summary")

        persona_data = analytics_engine.persona_summary(
            personas
        )

        purchase_data = analytics_engine.purchase_score_summary(
            behaviour_results
        )

        survey_data = analytics_engine.survey_summary(
            survey_responses
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Personas",
            persona_data["total_personas"]
        )

        col2.metric(
            "Behaviour Analyses",
            len(behaviour_results)
        )

        col3.metric(
            "Survey Responses",
            survey_data["total_responses"]
        )

        col4.metric(
            "Average Purchase Score",
            f"{purchase_data['average_score']}%"
        )

        st.divider()

        # Persona Analytics

        st.subheader("1. Persona Analytics")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Age",
            persona_data["average_age"]
        )

        col2.metric(
            "Average Monthly Income",
            f"₹{persona_data['average_income']:,.0f}"
        )

        col3.metric(
            "Average Shopping Budget",
            f"₹{persona_data['average_budget']:,.0f}"
        )

        persona_fields = [
            ("Age Group", "age_group"),
            ("Occupation", "occupation"),
            ("Gender", "gender"),
            ("Budget Category", "budget_category"),
            ("Risk Taking", "risk_taking"),
            ("Brand Loyalty", "brand_loyalty"),
            ("Shopping Preference", "shopping_preference")
        ]

        available_fields = [
            (label, field)
            for label, field in persona_fields
            if any(
                field in persona
                for persona in personas
            )
        ]

        for start in range(
            0,
            len(available_fields),
            2
        ):

            columns = st.columns(2)

            for column, (label, field) in zip(
                columns,
                available_fields[start:start + 2]
            ):

                with column:

                    distribution = (
                        analytics_engine.persona_distribution(
                            personas,
                            field
                        )
                    )

                    if not distribution.empty:

                        st.markdown(
                            f"**{label} Distribution**"
                        )

                        st.bar_chart(
                            distribution.set_index(field)
                        )

        st.divider()

        # Behaviour Analytics

        st.subheader("2. Consumer Behaviour Analytics")

        if behaviour_results:

            behaviour_distribution = (
                analytics_engine.behaviour_distribution(
                    behaviour_results
                )
            )

            if not behaviour_distribution.empty:

                st.bar_chart(
                    behaviour_distribution.set_index(
                        "behaviour"
                    )
                )

        else:

            st.info(
                "Run Behaviour Analysis to generate behaviour analytics."
            )

        st.divider()

        # Purchase Analytics

        st.subheader("3. Purchase Intention Analytics")

        if behaviour_results:

            likelihood_distribution = (
                analytics_engine.purchase_likelihood_distribution(
                    behaviour_results
                )
            )

            score_summary = (
                analytics_engine.purchase_score_summary(
                    behaviour_results
                )
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Average Purchase Score",
                f"{score_summary['average_score']}%"
            )

            col2.metric(
                "Highest Purchase Score",
                f"{score_summary['highest_score']}%"
            )

            col3.metric(
                "Lowest Purchase Score",
                f"{score_summary['lowest_score']}%"
            )

            if not likelihood_distribution.empty:

                st.bar_chart(
                    likelihood_distribution.set_index(
                        "purchase_likelihood"
                    )
                )

        else:

            st.info(
                "Run Behaviour Analysis to generate purchase analytics."
            )

        st.divider()

        # Survey Analytics

        st.subheader("4. Survey Analytics")

        if (
            survey_responses is not None
            and not survey_responses.empty
        ):

            survey_summary = analytics_engine.survey_summary(
                survey_responses
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Responses",
                survey_summary["total_responses"]
            )

            col2.metric(
                "Average Rating",
                survey_summary["average_rating"]
            )

            col3.metric(
                "Highest Rating",
                survey_summary["highest_rating"]
            )

            sentiment_distribution = (
                analytics_engine.survey_sentiment_distribution(
                    survey_responses
                )
            )

            rating_distribution = (
                analytics_engine.survey_rating_distribution(
                    survey_responses
                )
            )

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("**Sentiment Distribution**")

                if not sentiment_distribution.empty:

                    st.bar_chart(
                        sentiment_distribution.set_index(
                            "sentiment"
                        )
                    )

            with col2:

                st.markdown("**Survey Rating Distribution**")

                if not rating_distribution.empty:

                    st.bar_chart(
                        rating_distribution.set_index("rating")
                    )

        else:

            st.info(
                "Generate survey responses to view survey analytics."
            )

        st.divider()

        # Product Analytics

        st.subheader("5. Product Feature Analytics")

        if (
            feature_evaluations is not None
            and not feature_evaluations.empty
        ):

            product_summary = (
                analytics_engine.product_feature_summary(
                    feature_evaluations
                )
            )

            if not product_summary.empty:

                st.bar_chart(
                    product_summary.set_index("feature")[
                        "average_rating"
                    ]
                )

                st.dataframe(
                    product_summary,
                    use_container_width=True,
                    hide_index=True
                )

            if (
                feature_ranking is not None
                and not feature_ranking.empty
            ):

                st.dataframe(
                    feature_ranking,
                    use_container_width=True,
                    hide_index=True
                )

                best_feature = feature_ranking.iloc[0]

                st.metric(
                    "Most Preferred Product Feature",
                    best_feature["feature"],
                    f"{best_feature['average_rating']}/5"
                )

        else:

            st.info(
                "Run Product Feature Testing to view product analytics."
            )

        st.divider()

        st.caption(
            "All analytics are based on generated synthetic users "
            "and simulated research outputs."
        )


# ==================================================
# MODULE 8: RESEARCH REPORT GENERATION
# ==================================================

elif page == "8. Research Report Generation":

    st.header("Synthetic Research Report Generation")

    st.write(
        "Generate a downloadable PDF report containing synthetic "
        "personas, behaviour analysis, purchase intention, survey "
        "findings, product feature rankings and customer journeys."
    )

    personas = st.session_state.personas

    behaviour_results = st.session_state.behaviour_results

    survey_responses = st.session_state.survey_responses

    feature_evaluations = st.session_state.feature_evaluations
    feature_ranking = st.session_state.feature_ranking

    journey_results = st.session_state.journey_results

    st.subheader("Available Research Data")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Synthetic Personas",
        len(personas)
    )

    col2.metric(
        "Behaviour Analyses",
        len(behaviour_results)
    )

    col3.metric(
        "Survey Responses",
        len(survey_responses)
        if survey_responses is not None
        else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Feature Evaluations",
        len(feature_evaluations)
        if feature_evaluations is not None
        else 0
    )

    col2.metric(
        "Feature Rankings",
        len(feature_ranking)
        if feature_ranking is not None
        else 0
    )

    col3.metric(
        "Customer Journeys",
        len(journey_results)
    )

    st.divider()

    st.subheader("Report Contents")

    report_sections = [
        "Project Overview",
        "Synthetic Persona Analysis",
        "Consumer Behaviour Analysis",
        "Purchase Intention Analysis",
        "Synthetic Survey Analysis",
        "Product Feature Analysis",
        "Customer Journey Analysis",
        "Conclusion and Synthetic Data Disclaimer"
    ]

    for section in report_sections:

        st.write(f"✓ {section}")

    st.caption(
        "The report includes available research data. "
        "Sections without generated data may contain an unavailable-data note."
    )

    st.divider()

    if not personas:

        st.warning(
            "Generate synthetic users first before creating a research report."
        )

    else:

        if st.button(
            "Generate Research Report",
            type="primary",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Preparing your PDF research report..."
                ):

                    report_path = report_generator.generate_report(
                        personas=personas,
                        behaviour_results=behaviour_results,
                        survey_responses=survey_responses,
                        feature_evaluations=feature_evaluations,
                        feature_ranking=feature_ranking,
                        journeys=journey_results
                    )

                    with open(report_path, "rb") as pdf_file:

                        pdf_bytes = pdf_file.read()

                    st.session_state.generated_report_bytes = pdf_bytes

                    st.session_state.generated_report_name = (
                        os.path.basename(report_path)
                    )

                st.success(
                    "Research report generated successfully!"
                )

            except Exception as error:

                st.error(
                    f"Report generation failed: {error}"
                )

    if st.session_state.generated_report_bytes:

        st.divider()

        st.subheader("Your Research Report Is Ready")

        st.write(
            f"**File:** {st.session_state.generated_report_name}"
        )

        st.download_button(
            label="Download PDF Research Report",
            data=st.session_state.generated_report_bytes,
            file_name=st.session_state.generated_report_name,
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )


# ==================================================
# MODULE 9: CUSTOMER JOURNEY SIMULATION
# ==================================================

elif page == "9. Customer Journey Simulation":

    st.header("Customer Journey Simulation")

    st.write(
        "Simulate how synthetic customers discover, evaluate, "
        "purchase and interact with products across different "
        "stages of their customer journey."
    )

    personas = st.session_state.personas

    if not personas:

        st.warning(
            "Generate synthetic users first in Persona Generation."
        )

    else:

        product_category = st.selectbox(
            "Select Product Category",
            list(behaviour_analyzer.category_interests.keys()),
            key="journey_category"
        )

        st.write(
            "**Number of customers:**",
            len(personas)
        )

        if st.button(
            "Simulate Customer Journeys",
            type="primary",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Simulating customer journeys..."
                ):

                    journeys = (
                        journey_simulator.simulate_multiple_journeys(
                            personas,
                            product=product_category
                        )
                    )

                    st.session_state.journey_results = journeys

                    invalidate_report()

                st.success(
                    f"Successfully simulated {len(journeys)} customer journeys."
                )

            except Exception as error:

                st.error(
                    f"Customer journey simulation failed: {error}"
                )

        journeys = st.session_state.journey_results

        if journeys:

            st.divider()

            st.subheader("Customer Journey Summary")

            total_steps = sum(
                journey.get(
                    "total_steps",
                    len(journey.get("steps", []))
                )
                for journey in journeys
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Customers",
                len(journeys)
            )

            col2.metric(
                "Total Journey Steps",
                total_steps
            )

            col3.metric(
                "Product Category",
                product_category
            )

            st.divider()

            st.subheader("Individual Customer Journeys")

            for index, journey in enumerate(journeys):

                user = journey.get("user", {})

                if isinstance(user, dict):

                    customer_name = user.get(
                        "name",
                        f"Customer {index + 1}"
                    )

                else:

                    customer_name = str(user)

                with st.expander(
                    f"Customer {index + 1}: {customer_name}",
                    expanded=(index == 0)
                ):

                    st.write(
                        "**Product:**",
                        journey.get("product", product_category)
                    )

                    st.write(
                        "**Total Journey Steps:**",
                        journey.get(
                            "total_steps",
                            len(journey.get("steps", []))
                        )
                    )

                    st.write(
                        "**Behaviour:**",
                        journey.get(
                            "behaviour",
                            "Not available"
                        )
                    )

                    steps = journey.get("steps", [])

                    if steps:

                        st.markdown(
                            "**Journey Stages and Activities**"
                        )

                        if isinstance(steps, list):

                            if all(
                                isinstance(step, dict)
                                for step in steps
                            ):

                                st.dataframe(
                                    pd.DataFrame(steps),
                                    use_container_width=True,
                                    hide_index=True
                                )

                            else:

                                for step_number, step in enumerate(
                                    steps,
                                    start=1
                                ):

                                    st.write(
                                        f"**Step {step_number}:** {step}"
                                    )

                        else:

                            st.write(steps)

                    else:

                        st.info(
                            "No journey steps are available."
                        )

            st.divider()

            st.subheader("Download Journey Data")

            journey_export = []

            for journey in journeys:

                user = journey.get("user", {})

                if isinstance(user, dict):

                    customer_name = user.get(
                        "name",
                        "Unknown"
                    )

                else:

                    customer_name = str(user)

                steps = journey.get("steps", [])

                if isinstance(steps, list):

                    for step_number, step in enumerate(
                        steps,
                        start=1
                    ):

                        journey_export.append({
                            "user_id": journey.get("user_id"),
                            "customer_name": customer_name,
                            "product": journey.get("product"),
                            "step_number": step_number,
                            "journey_step": (
                                step
                                if isinstance(
                                    step,
                                    (str, int, float)
                                )
                                else str(step)
                            )
                        })

            if journey_export:

                journey_df = pd.DataFrame(journey_export)

                st.dataframe(
                    journey_df,
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    "Download Customer Journey Data",
                    data=journey_df.to_csv(
                        index=False
                    ).encode("utf-8"),
                    file_name="customer_journey_results.csv",
                    mime="text/csv"
                )

            st.caption(
                "Customer journeys are simulated representations "
                "of possible customer interactions."
            )

        else:

            st.info(
                "Click 'Simulate Customer Journeys' to generate "
                "journey results for your synthetic users."
            )


# ==================================================
# MODULE 10: MULTI-AGENT ORCHESTRATION
# ==================================================

elif page == "10. Multi-Agent Orchestration":

    st.header("Multi-Agent Research Orchestration")

    st.write(
        "Coordinate multiple specialized AI agents to perform "
        "a complete synthetic customer research workflow."
    )

    st.markdown(
        """
        **The orchestrator coordinates seven agents:**

        1. Persona Generation Agent
        2. Behaviour Analysis Agent
        3. Psychology Analysis Agent
        4. Survey Agent
        5. Product Feature Testing Agent
        6. Customer Journey Agent
        7. User Memory Agent
        """
    )

    st.divider()

    st.subheader("Research Configuration")

    col1, col2 = st.columns(2)

    with col1:

        persona_count = st.slider(
            "Number of synthetic personas",
            min_value=1,
            max_value=20,
            value=3,
            key="multi_persona_count"
        )

        product_category = st.selectbox(
            "Product Category",
            list(behaviour_analyzer.category_interests.keys()),
            key="multi_product_category"
        )

        product_price = st.number_input(
            "Product Price (₹)",
            min_value=0,
            value=15000,
            step=500,
            key="multi_product_price"
        )

    with col2:

        num_questions = st.slider(
            "Number of survey questions",
            min_value=3,
            max_value=10,
            value=5,
            key="multi_num_questions"
        )

        segment_by = st.selectbox(
            "Customer Segmentation",
            ["occupation", "age_group", "gender"],
            key="multi_segment"
        )

    feature_text = st.text_area(
        "Product Features (comma-separated)",
        value=(
            "Battery Life, Camera Quality, Display Quality, "
            "Processing Speed, Storage Capacity"
        ),
        key="multi_features"
    )

    product_features = [
        feature.strip()
        for feature in feature_text.split(",")
        if feature.strip()
    ]

    st.divider()

    st.subheader("Execution")

    st.warning(
        "This workflow runs multiple AI operations, including persona "
        "generation, psychology analysis and survey response generation. "
        "It may take time and consume Groq API usage. Run it only when "
        "you are ready to generate a complete research result."
    )

    if st.button(
        "Run Complete Multi-Agent Research",
        type="primary",
        use_container_width=True
    ):

        if not product_features:

            st.error(
                "Enter at least one product feature."
            )

        elif len(product_features) < 2:

            st.error(
                "Enter at least two product features for meaningful ranking."
            )

        else:

            try:

                with st.spinner(
                    "Multi-agent research is running. Please wait..."
                ):

                    results = orchestrator.run_research(
                        persona_count=persona_count,
                        product_category=product_category,
                        product_price=product_price,
                        product_features=product_features,
                        num_questions=num_questions,
                        segment_by=segment_by
                    )

                    st.session_state.multi_agent_results = results

                    synchronize_multi_agent_results(results)

                st.success(
                    "Complete multi-agent research workflow "
                    "finished successfully!"
                )

            except Exception as error:

                st.error(
                    f"Multi-agent research failed: {error}"
                )

    # --------------------------------------------------
    # DISPLAY ORCHESTRATION RESULTS
    # --------------------------------------------------

    results = st.session_state.multi_agent_results

    if results:

        st.divider()

        st.subheader("Research Execution Summary")

        personas = results["personas"]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Generated Personas",
            len(personas)
        )

        col2.metric(
            "Behaviour Results",
            len(results["behaviour_results"])
        )

        col3.metric(
            "Psychology Results",
            len(results["psychology_results"])
        )

        col4.metric(
            "Customer Journeys",
            len(results["journeys"])
        )

        st.divider()

        # --------------------------------------------------
        # PERSONA RESULTS
        # --------------------------------------------------

        st.subheader("1. Generated Synthetic Personas")

        st.dataframe(
            pd.DataFrame(results["personas"]),
            use_container_width=True,
            hide_index=True
        )

        # --------------------------------------------------
        # BEHAVIOUR RESULTS
        # --------------------------------------------------

        st.subheader("2. Customer Behaviour Analysis")

        st.dataframe(
            pd.DataFrame(results["behaviour_results"]),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Purchase Intention Results")

        purchase_df = pd.DataFrame(
            results["purchase_results"]
        )

        st.dataframe(
            purchase_df,
            use_container_width=True,
            hide_index=True
        )

        # --------------------------------------------------
        # PSYCHOLOGY RESULTS
        # --------------------------------------------------

        st.subheader("3. Customer Psychology Analysis")

        for index, item in enumerate(
            results["psychology_results"],
            start=1
        ):

            with st.expander(
                f"Customer {index}: {item['name']}"
            ):

                show_psychology_analysis(
                    item["psychology"],
                    item["motivation"]
                )

        # --------------------------------------------------
        # SURVEY RESULTS
        # --------------------------------------------------

        st.subheader("4. Synthetic Survey Analysis")

        st.markdown("**Generated Questions**")

        for question in results["survey_questions"]:

            st.write(
                f"**{question['question_id']}.** "
                f"{question['question']}"
            )

        st.markdown("**Survey Responses**")

        st.dataframe(
            results["survey_responses"],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("**Segment Comparison**")

        st.dataframe(
            results["survey_comparison"],
            use_container_width=True,
            hide_index=True
        )

        # --------------------------------------------------
        # FEATURE TESTING
        # --------------------------------------------------

        st.subheader("5. Product Feature Testing")

        st.markdown("**Feature Evaluations**")

        st.dataframe(
            results["feature_evaluations"],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("**Overall Feature Ranking**")

        st.dataframe(
            results["feature_ranking"],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("**Segment-wise Feature Ranking**")

        st.dataframe(
            results["segment_feature_ranking"],
            use_container_width=True,
            hide_index=True
        )

        # --------------------------------------------------
        # CUSTOMER JOURNEY
        # --------------------------------------------------

        st.subheader("6. Customer Journey Simulation")

        for index, journey in enumerate(
            results["journeys"]
        ):

            user = journey.get("user", {})

            if isinstance(user, dict):

                customer_name = user.get(
                    "name",
                    f"Customer {index + 1}"
                )

            else:

                customer_name = str(user)

            with st.expander(
                f"Journey: {customer_name}"
            ):

                st.write(
                    "**Product:**",
                    journey.get("product")
                )

                st.write(
                    "**Behaviour:**",
                    journey.get("behaviour")
                )

                st.write(
                    "**Total Steps:**",
                    journey.get("total_steps")
                )

                steps = journey.get("steps", [])

                if isinstance(steps, list):

                    if steps and all(
                        isinstance(step, dict)
                        for step in steps
                    ):

                        st.dataframe(
                            pd.DataFrame(steps),
                            use_container_width=True,
                            hide_index=True
                        )

                    else:

                        for step_number, step in enumerate(
                            steps,
                            start=1
                        ):

                            st.write(
                                f"**Step {step_number}:** {step}"
                            )

        # --------------------------------------------------
        # USER MEMORY
        # --------------------------------------------------

        st.subheader("7. Persistent User Memory")

        memory_summaries = results["memory_summaries"]

        valid_summaries = [
            summary
            for summary in memory_summaries
            if summary is not None
        ]

        if valid_summaries:

            memory_rows = []

            for summary in valid_summaries:

                memory_rows.append({
                    "Name": summary.get("name"),
                    "Occupation": summary.get("occupation"),
                    "Location": summary.get("location"),
                    "Total Interactions": summary.get(
                        "total_interactions"
                    )
                })

            st.dataframe(
                pd.DataFrame(memory_rows),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No memory summaries were returned."
            )

        # --------------------------------------------------
        # DOWNLOAD RESULTS
        # --------------------------------------------------

        st.divider()

        st.subheader("Download Multi-Agent Results")

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                "Download Generated Personas",
                data=pd.DataFrame(
                    results["personas"]
                ).to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="multi_agent_personas.csv",
                mime="text/csv",
                use_container_width=True
            )

        with col2:

            st.download_button(
                "Download Survey Responses",
                data=results["survey_responses"].to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="multi_agent_survey_responses.csv",
                mime="text/csv",
                use_container_width=True
            )

        st.success(
            "All seven agents completed their assigned research tasks. "
            "Their results are synchronized with the existing application "
            "modules, analytics and report generation."
        )

        st.caption(
            "The results are synthetic simulations and should not be "
            "interpreted as actual customer research evidence."
        )


# ==================================================
# FOOTER
# ==================================================

st.sidebar.divider()

st.sidebar.caption(
    "Generation of Synthetic Users Using Gen-AI"
)

st.sidebar.caption(
    "Powered by Python, Groq AI, SQLite and Streamlit"
)

st.sidebar.caption(
    "10 Integrated Research Modules"
)
