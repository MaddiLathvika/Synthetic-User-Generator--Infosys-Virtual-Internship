
import os
import json
import pandas as pd

from groq import Groq
from dotenv import load_dotenv


load_dotenv()


class SurveyEngine:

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

    # Generate survey questions using Groq
    def generate_survey_questions(
        self, product_category, num_questions=5
    ):

        prompt = f"""
        You are a product research analyst.

        Generate {num_questions} useful survey questions
        for researching customer opinions about:

        Product: {product_category}

        Questions should cover:
        - Customer needs
        - Product preferences
        - Price expectations
        - Important features
        - Purchase concerns

        Return ONLY valid JSON in this format:

        {{
            "questions": [
                {{
                    "question_id": 1,
                    "question": "Your question"
                }}
            ]
        }}

        Generate exactly {num_questions} questions.
        Keep questions simple, clear and unbiased.
        Do not include Markdown or additional text.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You generate structured product "
                        "research surveys. Return valid JSON only."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.5,
            max_completion_tokens=2048,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Groq returned an empty response.")

        result = json.loads(content)

        questions = result.get("questions")

        if not isinstance(questions, list):
            raise ValueError("Invalid survey questions returned by AI.")

        if len(questions) != num_questions:
            raise ValueError(
                "AI did not generate the requested number of questions."
            )

        question_ids = [
            question.get("question_id")
            for question in questions
        ]

        if len(set(question_ids)) != num_questions:
            raise ValueError("Duplicate question IDs returned by AI.")

        for question in questions:

            if (
                type(question.get("question_id")) is not int
                or not isinstance(question.get("question"), str)
            ):
                raise ValueError("Invalid survey question format.")

        return questions

    # Generate synthetic responses for multiple users
    def generate_responses(
        self, personas, questions, product_category
    ):

        if not personas:
            raise ValueError("At least one persona is required.")

        if not questions:
            raise ValueError("At least one survey question is required.")

        records = []

        question_lookup = {
            question["question_id"]: question["question"]
            for question in questions
        }

        # Generate responses separately for each synthetic user
        for persona in personas:

            print(
                f"Generating responses for {persona['name']}..."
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
            You are simulating one synthetic customer
            participating in a product research survey.

            Product: {product_category}

            Customer profile:
            {json.dumps(user_profile)}

            Survey questions:
            {json.dumps(questions)}

            Generate one answer for every survey question.

            Return ONLY valid JSON in this format:

            {{
                "answers": [
                    {{
                        "question_id": 1,
                        "answer": "Customer's natural response",
                        "rating": 4,
                        "sentiment": "Positive"
                    }}
                ]
            }}

            Rules:
            1. Answer every question exactly once.
            2. Use the original question_id values.
            3. Ratings must be integers from 1 to 5.
            4. Sentiment must be Positive, Neutral or Negative.
            5. Base answers on the supplied customer profile.
            6. Consider income and shopping budget when discussing price.
            7. Give realistic and varied opinions.
            8. Do not invent real customer experiences.
            9. Keep answers concise and natural.
            10. These are simulated research responses.
            11. Return JSON only, without Markdown.
            """

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You generate synthetic customer survey "
                            "responses. Return valid JSON only."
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

            answers = result.get("answers")

            if not isinstance(answers, list):
                raise ValueError(
                    f"Invalid answers for {persona['user_id']}"
                )

            answer_ids = [
                answer.get("question_id")
                for answer in answers
            ]

            if (
                len(answer_ids) != len(question_lookup)
                or set(answer_ids) != set(question_lookup)
            ):
                raise ValueError(
                    f"Incomplete or duplicate answers for "
                    f"{persona['user_id']}"
                )

            # Validate and store each answer
            for answer in answers:

                rating = answer.get("rating")
                sentiment = answer.get("sentiment")
                answer_text = answer.get("answer")

                if type(rating) is not int or not 1 <= rating <= 5:
                    raise ValueError(
                        f"Invalid rating for {persona['user_id']}"
                    )

                if sentiment not in [
                    "Positive", "Neutral", "Negative"
                ]:
                    raise ValueError(
                        f"Invalid sentiment for {persona['user_id']}"
                    )

                if (
                    not isinstance(answer_text, str)
                    or not answer_text.strip()
                ):
                    raise ValueError(
                        f"Invalid answer text for {persona['user_id']}"
                    )

                question_id = answer["question_id"]

                records.append({
                    "user_id": persona["user_id"],
                    "name": persona["name"],
                    "age_group": persona["age_group"],
                    "occupation": persona["occupation"],
                    "gender": persona["gender"],
                    "question_id": question_id,
                    "question": question_lookup[question_id],
                    "answer": answer_text,
                    "rating": rating,
                    "sentiment": sentiment
                })

        return pd.DataFrame(records)

    # Compare responses across different customer segments
    def compare_segments(
        self, responses, segment_by="occupation"
    ):

        allowed_segments = [
            "age_group", "occupation", "gender"
        ]

        if segment_by not in allowed_segments:
            raise ValueError(
                "Invalid segment. Choose age_group, occupation or gender."
            )

        if responses.empty:
            raise ValueError("No survey responses available for comparison.")

        # Calculate individual customer ratings first
        user_summary = (
            responses.groupby(
                ["user_id", "name", segment_by]
            )
            .agg(
                average_rating=("rating", "mean"),
                positive_responses=(
                    "sentiment",
                    lambda values: (values == "Positive").sum()
                ),
                total_responses=("sentiment", "count")
            )
            .reset_index()
        )

        # Calculate segment-level comparison
        comparison = (
            user_summary.groupby(segment_by)
            .agg(
                respondent_count=("user_id", "nunique"),
                average_rating=("average_rating", "mean"),
                positive_responses=("positive_responses", "sum"),
                total_responses=("total_responses", "sum")
            )
            .reset_index()
        )

        comparison["positive_response_percentage"] = (
            comparison["positive_responses"]
            / comparison["total_responses"] * 100
        ).round(2)

        comparison["average_rating"] = (
            comparison["average_rating"].round(2)
        )

        return comparison

    # Generate a simple research summary
    def generate_research_summary(self, comparison, segment_by):

        print("\n========== RESEARCH SUMMARY ==========")

        if comparison.empty:
            print("No comparison data available.")
            return

        highest_rating = comparison.loc[
            comparison["average_rating"].idxmax()
        ]

        highest_positive = comparison.loc[
            comparison["positive_response_percentage"].idxmax()
        ]

        print(
            "Segment with highest average rating:",
            highest_rating[segment_by]
        )

        print(
            "Average rating:",
            highest_rating["average_rating"]
        )

        print(
            "Segment with highest positive response:",
            highest_positive[segment_by]
        )

        print(
            "Positive response percentage:",
            highest_positive["positive_response_percentage"],
            "%"
        )

        print(
            "\nNote: Findings represent simulated "
            "synthetic customer responses."
        )


# Test execution
if __name__ == "__main__":

    from modules.persona import PersonaGenerator

    generator = PersonaGenerator()
    survey = SurveyEngine()

    product_category = "Smartphone"

    # Generate synthetic customers
    personas = generator.generate_multiple_personas(
        count=10,
        selected_age_groups=[
            "Young", "Adult", "Middle-aged", "Senior"
        ]
    )

    # Generate survey questions
    questions = survey.generate_survey_questions(
        product_category,
        num_questions=5
    )

    print("\n========== GENERATED SURVEY ==========")

    for question in questions:

        print(
            f"{question['question_id']}. "
            f"{question['question']}"
        )

    # Generate responses for all customers
    responses = survey.generate_responses(
        personas,
        questions,
        product_category
    )

    print("\n========== SYNTHETIC SURVEY RESPONSES ==========")

    for user_id, group in responses.groupby("user_id"):

        print("\nCustomer:", group.iloc[0]["name"])
        print("Occupation:", group.iloc[0]["occupation"])
        print("Age Group:", group.iloc[0]["age_group"])

        for _, row in group.iterrows():

            print("\nQuestion:", row["question"])
            print("Answer:", row["answer"])
            print("Rating:", row["rating"], "/ 5")
            print("Sentiment:", row["sentiment"])

    # Compare responses across occupation segments
    segment_by = "occupation"

    comparison = survey.compare_segments(
        responses,
        segment_by=segment_by
    )

    print("\n========== SEGMENT COMPARISON ==========")

    print(comparison.to_string(index=False))

    # Display research findings
    survey.generate_research_summary(
        comparison,
        segment_by
    )
