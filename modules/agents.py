
from modules.persona import PersonaGenerator
from modules.behaviour import BehaviourAnalyzer
from modules.psychology import PsychologyGenerator
from modules.survey import SurveyEngine
from modules.product_testing import FeatureTestingEngine
from modules.journey import JourneySimulator
from modules.memory import UserMemory


class MultiAgentOrchestrator:

    def __init__(
        self,
        persona_generator=None,
        behaviour_analyzer=None,
        psychology_generator=None,
        survey_engine=None,
        feature_engine=None,
        journey_simulator=None,
        user_memory=None
    ):

        # Initialize or reuse existing modules
        self.persona_generator = (
            persona_generator or PersonaGenerator()
        )

        self.behaviour_analyzer = (
            behaviour_analyzer or BehaviourAnalyzer()
        )

        self.psychology_generator = (
            psychology_generator or PsychologyGenerator()
        )

        self.survey_engine = (
            survey_engine or SurveyEngine()
        )

        self.feature_engine = (
            feature_engine or FeatureTestingEngine()
        )

        self.journey_simulator = (
            journey_simulator or JourneySimulator(
                self.behaviour_analyzer
            )
        )

        self.user_memory = user_memory or UserMemory()

    def run_research(
        self,
        persona_count,
        product_category,
        product_price,
        product_features,
        num_questions=5,
        segment_by="occupation"
    ):

        if type(persona_count) is not int or persona_count <= 0:
            raise ValueError(
                "Persona count must be a positive integer."
            )

        if not product_category or not product_category.strip():
            raise ValueError("Product category is required.")

        if (
            isinstance(product_price, bool)
            or not isinstance(product_price, (int, float))
            or product_price < 0
        ):
            raise ValueError("Product price must be a non-negative number.")

        if not product_features:
            raise ValueError("At least one product feature is required.")

        print("\n========== MULTI-AGENT RESEARCH STARTED ==========")

        # 1. Generate synthetic personas
        print("\n[Agent 1] Generating synthetic personas...")

        personas = self.persona_generator.generate_multiple_personas(
            persona_count
        )

        # 2. Analyse behaviour and purchase intention
        print("\n[Agent 2] Analysing customer behaviour...")

        behaviour_results = []
        purchase_results = []

        for persona in personas:

            behaviour = self.behaviour_analyzer.identify_behaviour(
                persona
            )

            purchase = (
                self.behaviour_analyzer.predict_purchase_intention(
                    persona,
                    product_price,
                    product_category
                )
            )

            behaviour_results.append({
                "user_id": persona["user_id"],
                "name": persona["name"],
                "behaviour": behaviour
            })

            purchase_results.append(purchase)

            # Store persona and purchase interaction
            self.user_memory.save_user(persona)

            self.user_memory.save_interaction(
                persona["user_id"],
                purchase
            )

        # 3. Generate psychological profiles and motivations
        print("\n[Agent 3] Analysing customer psychology...")

        psychology_results = []

        for persona in personas:

            psychology = (
                self.psychology_generator.generate_psychology(
                    persona
                )
            )

            motivation = (
                self.psychology_generator.analyze_motivation(
                    persona,
                    product_category,
                    product_price,
                    psychology
                )
            )

            psychology_results.append({
                "user_id": persona["user_id"],
                "name": persona["name"],
                "psychology": psychology,
                "motivation": motivation
            })

        # 4. Generate survey questions and responses
        print("\n[Agent 4] Running synthetic survey...")

        questions = self.survey_engine.generate_survey_questions(
            product_category,
            num_questions
        )

        survey_responses = self.survey_engine.generate_responses(
            personas,
            questions,
            product_category
        )

        survey_comparison = self.survey_engine.compare_segments(
            survey_responses,
            segment_by
        )

        # 5. Evaluate product features
        print("\n[Agent 5] Evaluating product features...")

        feature_evaluations = self.feature_engine.evaluate_features(
            personas,
            product_category,
            product_features
        )

        feature_ranking = self.feature_engine.rank_features(
            feature_evaluations
        )

        segment_feature_ranking = (
            self.feature_engine.rank_features_by_segment(
                feature_evaluations,
                segment_by
            )
        )

        # 6. Simulate customer journeys
        print("\n[Agent 6] Simulating customer journeys...")

        journeys = (
            self.journey_simulator.simulate_multiple_journeys(
                personas,
                product_category
            )
        )

        # 7. Collect persistent memory summaries
        print("\n[Agent 7] Retrieving user memory...")

        memory_summaries = [
            self.user_memory.get_memory_summary(
                persona["user_id"]
            )
            for persona in personas
        ]

        # Combine all results
        research_results = {
            "product_category": product_category,
            "product_price": product_price,
            "personas": personas,
            "behaviour_results": behaviour_results,
            "purchase_results": purchase_results,
            "psychology_results": psychology_results,
            "survey_questions": questions,
            "survey_responses": survey_responses,
            "survey_comparison": survey_comparison,
            "feature_evaluations": feature_evaluations,
            "feature_ranking": feature_ranking,
            "segment_feature_ranking": segment_feature_ranking,
            "journeys": journeys,
            "memory_summaries": memory_summaries
        }

        print("\n========== RESEARCH COMPLETED ==========")

        return research_results


# Independent testing
if __name__ == "__main__":

    orchestrator = MultiAgentOrchestrator()

    product_features = [
        "Battery Life",
        "Camera Quality",
        "Display Quality",
        "Processing Speed",
        "Storage Capacity"
    ]

    results = orchestrator.run_research(
        persona_count=3,
        product_category="Smartphone",
        product_price=15000,
        product_features=product_features,
        num_questions=5,
        segment_by="occupation"
    )

    print("\n========== RESEARCH RESULTS ==========")

    print("\nTotal Personas:", len(results["personas"]))

    print("\nBehaviour Results:")
    for item in results["behaviour_results"]:
        print(item)

    print("\nFeature Ranking:")
    print(results["feature_ranking"].to_string(index=False))

    print("\nSurvey Segment Comparison:")
    print(results["survey_comparison"].to_string(index=False))

    print("\nCustomer Journeys:")
    for journey in results["journeys"]:
        print(
            journey["user"],
            "-",
            journey["behaviour"],
            "-",
            journey["total_steps"],
            "steps"
        )

    print("\n========== ALL AGENTS EXECUTED ==========")
