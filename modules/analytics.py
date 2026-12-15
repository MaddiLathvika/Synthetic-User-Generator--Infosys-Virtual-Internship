
import pandas as pd


class AnalyticsEngine:

    # --------------------------------------------------
    # HELPER FUNCTIONS
    # --------------------------------------------------

    @staticmethod
    def _empty_distribution(field):
        return pd.DataFrame(columns=[field, "count"])

    @staticmethod
    def _get_results_dataframe(results):
        if not results:
            return pd.DataFrame()

        if isinstance(results, dict):
            return pd.DataFrame(list(results.values()))

        return pd.DataFrame(results)

    @staticmethod
    def _safe_number(value):
        if pd.isna(value):
            return 0

        if float(value).is_integer():
            return int(value)

        return float(value)

    # --------------------------------------------------
    # PERSONA ANALYTICS
    # --------------------------------------------------

    def persona_summary(self, personas):

        if not personas:
            return {
                "total_personas": 0,
                "average_age": 0,
                "average_income": 0,
                "average_budget": 0
            }

        df = pd.DataFrame(personas)

        age = (
            pd.to_numeric(df["age"], errors="coerce").mean()
            if "age" in df.columns else 0
        )

        income = (
            pd.to_numeric(df["monthly_income"], errors="coerce").mean()
            if "monthly_income" in df.columns else 0
        )

        budget = (
            pd.to_numeric(df["shopping_budget"], errors="coerce").mean()
            if "shopping_budget" in df.columns else 0
        )

        return {
            "total_personas": int(len(df)),
            "average_age": round(self._safe_number(age), 2),
            "average_income": round(self._safe_number(income), 2),
            "average_budget": round(self._safe_number(budget), 2)
        }

    def persona_distribution(self, personas, field):

        if not personas:
            return self._empty_distribution(field)

        df = pd.DataFrame(personas)

        if field not in df.columns:
            return self._empty_distribution(field)

        return (
            df[field]
            .dropna()
            .value_counts()
            .rename_axis(field)
            .reset_index(name="count")
        )

    # --------------------------------------------------
    # BEHAVIOUR ANALYTICS
    # --------------------------------------------------

    def behaviour_distribution(self, behaviour_results):

        df = self._get_results_dataframe(behaviour_results)

        if "behaviour" not in df.columns:
            return self._empty_distribution("behaviour")

        return (
            df["behaviour"]
            .dropna()
            .value_counts()
            .rename_axis("behaviour")
            .reset_index(name="count")
        )

    # --------------------------------------------------
    # PURCHASE ANALYTICS
    # --------------------------------------------------

    def purchase_likelihood_distribution(self, behaviour_results):

        df = self._get_results_dataframe(behaviour_results)

        if "purchase_likelihood" not in df.columns:
            return self._empty_distribution("purchase_likelihood")

        return (
            df["purchase_likelihood"]
            .dropna()
            .value_counts()
            .rename_axis("purchase_likelihood")
            .reset_index(name="count")
        )

    def purchase_score_summary(self, behaviour_results):

        df = self._get_results_dataframe(behaviour_results)

        if "purchase_intention_score" not in df.columns:
            return {
                "average_score": 0,
                "highest_score": 0,
                "lowest_score": 0
            }

        scores = pd.to_numeric(
            df["purchase_intention_score"],
            errors="coerce"
        ).dropna()

        if scores.empty:
            return {
                "average_score": 0,
                "highest_score": 0,
                "lowest_score": 0
            }

        return {
            "average_score": round(float(scores.mean()), 2),
            "highest_score": self._safe_number(scores.max()),
            "lowest_score": self._safe_number(scores.min())
        }

    # --------------------------------------------------
    # SURVEY ANALYTICS
    # --------------------------------------------------

    def survey_sentiment_distribution(self, responses):

        if responses is None or responses.empty:
            return self._empty_distribution("sentiment")

        if "sentiment" not in responses.columns:
            return self._empty_distribution("sentiment")

        return (
            responses["sentiment"]
            .dropna()
            .value_counts()
            .rename_axis("sentiment")
            .reset_index(name="count")
        )

    def survey_rating_distribution(self, responses):

        if responses is None or responses.empty:
            return self._empty_distribution("rating")

        if "rating" not in responses.columns:
            return self._empty_distribution("rating")

        df = responses.copy()

        df["rating"] = pd.to_numeric(
            df["rating"],
            errors="coerce"
        )

        df = df.dropna(subset=["rating"])

        if df.empty:
            return self._empty_distribution("rating")

        return (
            df["rating"]
            .value_counts()
            .sort_index()
            .rename_axis("rating")
            .reset_index(name="count")
        )

    def survey_summary(self, responses):

        if responses is None or responses.empty:
            return {
                "total_responses": 0,
                "average_rating": 0,
                "highest_rating": 0,
                "lowest_rating": 0
            }

        if "rating" not in responses.columns:
            return {
                "total_responses": len(responses),
                "average_rating": 0,
                "highest_rating": 0,
                "lowest_rating": 0
            }

        ratings = pd.to_numeric(
            responses["rating"],
            errors="coerce"
        ).dropna()

        if ratings.empty:
            return {
                "total_responses": len(responses),
                "average_rating": 0,
                "highest_rating": 0,
                "lowest_rating": 0
            }

        return {
            "total_responses": int(len(responses)),
            "average_rating": round(float(ratings.mean()), 2),
            "highest_rating": self._safe_number(ratings.max()),
            "lowest_rating": self._safe_number(ratings.min())
        }

    # --------------------------------------------------
    # PRODUCT ANALYTICS
    # --------------------------------------------------

    def product_feature_summary(self, evaluations):

        empty_columns = [
            "feature",
            "average_rating",
            "total_responses"
        ]

        if evaluations is None or evaluations.empty:
            return pd.DataFrame(columns=empty_columns)

        required = {"feature", "rating"}

        if not required.issubset(evaluations.columns):
            return pd.DataFrame(columns=empty_columns)

        df = evaluations.copy()

        df["rating"] = pd.to_numeric(
            df["rating"],
            errors="coerce"
        )

        df = df.dropna(subset=["feature", "rating"])

        if df.empty:
            return pd.DataFrame(columns=empty_columns)

        return (
            df.groupby("feature")["rating"]
            .agg(
                average_rating="mean",
                total_responses="count"
            )
            .round(2)
            .reset_index()
            .sort_values(
                "average_rating",
                ascending=False
            )
            .reset_index(drop=True)
        )

    # --------------------------------------------------
    # GENERAL RESEARCH SUMMARY
    # --------------------------------------------------

    def overall_research_summary(
        self,
        personas,
        behaviour_results,
        survey_responses,
        feature_evaluations
    ):

        persona_data = self.persona_summary(personas)

        behaviour_count = len(behaviour_results) if behaviour_results else 0

        survey_data = self.survey_summary(survey_responses)

        feature_data = self.product_feature_summary(
            feature_evaluations
        )

        return {
            "total_personas": persona_data["total_personas"],
            "behaviour_analyses": behaviour_count,
            "survey_responses": survey_data["total_responses"],
            "average_survey_rating": survey_data["average_rating"],
            "average_purchase_score": self.purchase_score_summary(
                behaviour_results
            )["average_score"],
            "total_product_features": int(len(feature_data))
        }


# --------------------------------------------------
# MODULE TESTING
# --------------------------------------------------

if __name__ == "__main__":

    analytics = AnalyticsEngine()

    personas = [
        {
            "age": 21,
            "monthly_income": 15000,
            "shopping_budget": 3000,
            "age_group": "Young",
            "occupation": "Student",
            "gender": "Female",
            "budget_category": "Medium",
            "risk_taking": "Moderate",
            "brand_loyalty": "High",
            "shopping_preference": "Online"
        },
        {
            "age": 25,
            "monthly_income": 30000,
            "shopping_budget": 6000,
            "age_group": "Young",
            "occupation": "Working Professional",
            "gender": "Male",
            "budget_category": "Medium",
            "risk_taking": "Low",
            "brand_loyalty": "Moderate",
            "shopping_preference": "Both"
        }
    ]

    behaviour_results = {
        "user1": {
            "behaviour": "Price-conscious",
            "purchase_likelihood": "High",
            "purchase_intention_score": 85
        },
        "user2": {
            "behaviour": "Technology-oriented",
            "purchase_likelihood": "Moderate",
            "purchase_intention_score": 60
        }
    }

    survey_responses = pd.DataFrame([
        {"sentiment": "Positive", "rating": 5},
        {"sentiment": "Neutral", "rating": 3},
        {"sentiment": "Positive", "rating": 4}
    ])

    feature_evaluations = pd.DataFrame([
        {"feature": "Battery Life", "rating": 5},
        {"feature": "Battery Life", "rating": 4},
        {"feature": "Camera Quality", "rating": 3},
        {"feature": "Camera Quality", "rating": 4}
    ])

    print("\nPERSONA SUMMARY")
    print(analytics.persona_summary(personas))

    print("\nAGE DISTRIBUTION")
    print(analytics.persona_distribution(personas, "age_group"))

    print("\nBUDGET DISTRIBUTION")
    print(analytics.persona_distribution(personas, "budget_category"))

    print("\nBEHAVIOUR DISTRIBUTION")
    print(analytics.behaviour_distribution(behaviour_results))

    print("\nPURCHASE LIKELIHOOD")
    print(analytics.purchase_likelihood_distribution(behaviour_results))

    print("\nPURCHASE SCORE SUMMARY")
    print(analytics.purchase_score_summary(behaviour_results))

    print("\nSURVEY SUMMARY")
    print(analytics.survey_summary(survey_responses))

    print("\nSURVEY SENTIMENT")
    print(analytics.survey_sentiment_distribution(survey_responses))

    print("\nSURVEY RATINGS")
    print(analytics.survey_rating_distribution(survey_responses))

    print("\nPRODUCT FEATURE SUMMARY")
    print(analytics.product_feature_summary(feature_evaluations))

    print("\nOVERALL RESEARCH SUMMARY")
    print(
        analytics.overall_research_summary(
            personas,
            behaviour_results,
            survey_responses,
            feature_evaluations
        )
    )

    print("\nANALYTICS TEST COMPLETED")
