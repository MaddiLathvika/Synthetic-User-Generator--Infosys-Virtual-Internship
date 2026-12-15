
import os
import json
import pandas as pd

from groq import Groq
from dotenv import load_dotenv


load_dotenv()


class FeatureTestingEngine:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "Groq API key not found. Check your .env file."
            )

        self.client = Groq(api_key=api_key)

        self.model = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        )

    # Evaluate product features for synthetic users
    def evaluate_features(
        self, personas, product_category, product_features
    ):

        if not personas:
            raise ValueError("At least one persona is required.")

        if not product_features:
            raise ValueError("At least one product feature is required.")

        if len(set(feature.lower() for feature in product_features)) != len(product_features):
            raise ValueError("Duplicate product features are not allowed.")

        records = []

        feature_lookup = {
            feature.strip().lower(): feature
            for feature in product_features
        }

        for persona in personas:

            print(
                f"Evaluating features for {persona['name']}..."
            )

            user_profile = {
                "age": persona["age"],
                "age_group": persona["age_group"],
                "gender": persona["gender"],
                "occupation": persona["occupation"],
                "monthly_income": persona["monthly_income"],
                "shopping_budget": persona["shopping_budget"],
                "interests": persona["interests"],
                "location": persona["location"]
            }

            prompt = f"""
            You are simulating a synthetic customer
            participating in product feature research.

            Product category: {product_category}

            Customer profile:
            {json.dumps(user_profile)}

            Product features to evaluate:
            {json.dumps(product_features)}

            Evaluate every supplied feature from this customer's
            perspective.

            Return ONLY valid JSON in this format:

            {{
                "evaluations": [
                    {{
                        "feature": "Exact feature name",
                        "rating": 5,
                        "preference_rank": 1,
                        "reason": "Short explanation"
                    }}
                ]
            }}

            Rules:
            1. Evaluate every supplied feature exactly once.
            2. Use the exact feature names provided.
            3. Rating must be an integer from 1 to 5.
            4. Rank 1 means the most preferred feature.
            5. Give every feature a unique rank.
            6. Ranks must be consecutive, starting from 1.
            7. Consider the customer's interests and occupation.
            8. Consider income and shopping budget where relevant.
            9. Give realistic and varied preferences.
            10. Explain each rating briefly.
            11. Do not invent personal experiences.
            12. These are simulated product research results.
            13. Return JSON only, without Markdown.
            """

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a synthetic product research "
                            "analyst. Evaluate product features "
                            "and return valid JSON only."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_completion_tokens=2048,
                response_format={"type": "json_object"}
            )

            content = response.choices[0].message.content

            if not content:
                raise ValueError(
                    f"Empty AI response for {persona['user_id']}"
                )

            result = json.loads(content)

            evaluations = result.get("evaluations")

            if not isinstance(evaluations, list):
                raise ValueError(
                    f"Invalid feature evaluations for "
                    f"{persona['user_id']}"
                )

            # Validate that every feature appears exactly once
            returned_features = [
                item.get("feature", "").strip().lower()
                for item in evaluations
                if isinstance(item.get("feature"), str)
            ]

            if (
                len(evaluations) != len(product_features)
                or len(set(returned_features)) != len(product_features)
                or set(returned_features) != set(feature_lookup)
            ):
                raise ValueError(
                    f"Missing, duplicate or unexpected features "
                    f"for {persona['user_id']}"
                )

            # Validate preference ranks
            ranks = [
                item.get("preference_rank")
                for item in evaluations
            ]

            expected_ranks = list(
                range(1, len(product_features) + 1)
            )

            if (
                any(type(rank) is not int for rank in ranks)
                or sorted(ranks) != expected_ranks
            ):
                raise ValueError(
                    f"Invalid preference ranking for "
                    f"{persona['user_id']}"
                )

            # Store validated feature evaluations
            for item in evaluations:

                rating = item.get("rating")
                reason = item.get("reason")

                if type(rating) is not int or not 1 <= rating <= 5:
                    raise ValueError(
                        f"Invalid rating for {persona['user_id']}"
                    )

                if (
                    not isinstance(reason, str)
                    or not reason.strip()
                ):
                    raise ValueError(
                        f"Invalid reason for {persona['user_id']}"
                    )

                feature_key = item["feature"].strip().lower()

                records.append({
                    "user_id": persona["user_id"],
                    "name": persona["name"],
                    "age_group": persona["age_group"],
                    "occupation": persona["occupation"],
                    "gender": persona["gender"],
                    "feature": feature_lookup[feature_key],
                    "rating": rating,
                    "preference_rank": item["preference_rank"],
                    "reason": reason
                })

        return pd.DataFrame(records)

    # Rank product features based on all synthetic users
    def rank_features(self, evaluations):

        if evaluations.empty:
            raise ValueError(
                "No feature evaluation data available."
            )

        ranking = (
            evaluations.groupby("feature")
            .agg(
                average_rating=("rating", "mean"),
                average_preference_rank=(
                    "preference_rank", "mean"
                ),
                top_choice_count=(
                    "preference_rank",
                    lambda values: (values == 1).sum()
                ),
                respondent_count=("user_id", "nunique")
            )
            .reset_index()
        )

        ranking["average_rating"] = (
            ranking["average_rating"].round(2)
        )

        ranking["average_preference_rank"] = (
            ranking["average_preference_rank"].round(2)
        )

        ranking = ranking.sort_values(
            by=[
                "average_preference_rank",
                "average_rating"
            ],
            ascending=[True, False]
        ).reset_index(drop=True)

        ranking.insert(
            0,
            "overall_rank",
            range(1, len(ranking) + 1)
        )

        return ranking

    # Compare feature preferences across customer segments
    def rank_features_by_segment(
        self, evaluations, segment_by="occupation"
    ):

        allowed_segments = [
            "age_group", "occupation", "gender"
        ]

        if segment_by not in allowed_segments:
            raise ValueError(
                "Invalid segment. Choose age_group, occupation or gender."
            )

        if evaluations.empty:
            raise ValueError(
                "No feature evaluation data available."
            )

        comparison = (
            evaluations.groupby([segment_by, "feature"])
            .agg(
                average_rating=("rating", "mean"),
                average_preference_rank=(
                    "preference_rank", "mean"
                ),
                top_choice_count=(
                    "preference_rank",
                    lambda values: (values == 1).sum()
                ),
                respondent_count=("user_id", "nunique")
            )
            .reset_index()
        )

        comparison["average_rating"] = (
            comparison["average_rating"].round(2)
        )

        comparison["average_preference_rank"] = (
            comparison["average_preference_rank"].round(2)
        )

        comparison = comparison.sort_values(
            by=[
                segment_by,
                "average_preference_rank",
                "average_rating"
            ],
            ascending=[True, True, False]
        ).reset_index(drop=True)

        comparison["segment_rank"] = (
            comparison.groupby(segment_by)
            .cumcount() + 1
        )

        return comparison

    # Display feature research summary
    def generate_feature_summary(
        self, ranking, segment_by_ranking, segment_by="occupation"
    ):

        print("\n========== FEATURE RESEARCH SUMMARY ==========")

        if ranking.empty:
            print("No feature ranking available.")
            return

        best_feature = ranking.iloc[0]

        print(
            "\nMost preferred product feature:",
            best_feature["feature"]
        )

        print(
            "Average rating:",
            best_feature["average_rating"],
            "/ 5"
        )

        print(
            "Number of users ranking it first:",
            best_feature["top_choice_count"]
        )

        print("\n========== SEGMENT PREFERENCE SUMMARY ==========")

        if segment_by_ranking.empty:
            print("No segment comparison available.")
            return

        top_features = segment_by_ranking[
            segment_by_ranking["segment_rank"] == 1
        ]

        for segment in top_features.itertuples(index=False):

            segment_value = getattr(segment, segment_by)

            print(f"\n{segment_value}")

            print(
                f"Most preferred feature: {segment.feature}"
            )

            print(
                f"Average rating: {segment.average_rating}/5"
            )

        print(
            "\nNote: All findings represent simulated "
            "synthetic customer preferences."
        )


# Test execution
if __name__ == "__main__":

    from modules.persona import PersonaGenerator

    generator = PersonaGenerator()
    feature_engine = FeatureTestingEngine()

    product_category = "Smartphone"

    # Define product features to test
    product_features = [
        "Battery Life",
        "Camera Quality",
        "Display Quality",
        "Processing Speed",
        "Storage Capacity"
    ]

    # Generate synthetic customers
    personas = generator.generate_multiple_personas(
        count=10,
        selected_age_groups=[
            "Young", "Adult", "Middle-aged", "Senior"
        ]
    )

    # Evaluate product features
    evaluations = feature_engine.evaluate_features(
        personas,
        product_category,
        product_features
    )

    print("\n========== PRODUCT FEATURE EVALUATIONS ==========")

    for user_id, group in evaluations.groupby("user_id"):

        print("\nCustomer:", group.iloc[0]["name"])
        print("Occupation:", group.iloc[0]["occupation"])
        print("Age Group:", group.iloc[0]["age_group"])

        for _, row in group.iterrows():

            print("\nFeature:", row["feature"])
            print("Rating:", row["rating"], "/ 5")
            print("Preference Rank:", row["preference_rank"])
            print("Reason:", row["reason"])

    # Generate overall feature ranking
    ranking = feature_engine.rank_features(evaluations)

    print("\n========== OVERALL FEATURE PREFERENCE RANKING ==========")

    print(ranking.to_string(index=False))

    # Compare preferences across occupation segments
    segment_by = "occupation"

    segment_ranking = feature_engine.rank_features_by_segment(
        evaluations,
        segment_by=segment_by
    )

    print("\n========== SEGMENT-WISE FEATURE RANKING ==========")

    print(segment_ranking.to_string(index=False))

    # Display feature research summary
    feature_engine.generate_feature_summary(
        ranking,
        segment_ranking,
        segment_by
    )
