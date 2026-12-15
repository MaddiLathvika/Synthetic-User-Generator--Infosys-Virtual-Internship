
import os
import json
from groq import Groq
from dotenv import load_dotenv


load_dotenv()


class PsychologyGenerator:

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

    # --------------------------------------------------
    # HELPER: CONVERT FINANCIAL VALUES TO NUMBERS
    # --------------------------------------------------

    @staticmethod
    def _to_number(value):

        try:
            if isinstance(value, str):
                value = value.replace(",", "").replace("₹", "").strip()

            return float(value)

        except (ValueError, TypeError):
            return 0.0

    # --------------------------------------------------
    # GENERATE SIMULATED PSYCHOLOGICAL ATTRIBUTES
    # --------------------------------------------------

    def generate_psychology(self, persona):

        interests = persona["interests"]

        # Risk tolerance
        if any(item in interests for item in
               ["Technology", "Gaming", "Travel"]):

            risk_tolerance = "Moderate to High"

        elif any(item in interests for item in
                 ["Finance", "Business"]):

            risk_tolerance = "Moderate"

        else:

            risk_tolerance = "Low to Moderate"

        # Decision-making style
        if any(item in interests for item in
               ["Finance", "Business", "Technology"]):

            decision_style = "Rational"

        elif any(item in interests for item in
                 ["Fashion", "Shopping", "Music"]):

            decision_style = "Emotional"

        else:

            decision_style = "Balanced"

        # Brand loyalty
        if any(item in interests for item in
               ["Technology", "Finance", "Business"]):

            brand_loyalty = "Moderate to High"

        elif any(item in interests for item in
                 ["Fashion", "Shopping"]):

            brand_loyalty = "Moderate"

        else:

            brand_loyalty = "Low to Moderate"

        # Buying motivations
        motivation_map = {
            "Technology": "Innovation and convenience",
            "Gaming": "Entertainment and performance",
            "Fashion": "Style and appearance",
            "Shopping": "Variety and value",
            "Fitness": "Health and physical performance",
            "Sports": "Performance and recreation",
            "Travel": "Exploration and experiences",
            "Cooking": "Convenience and enjoyment",
            "Reading": "Knowledge and personal growth",
            "Business": "Productivity and growth",
            "Finance": "Financial security",
            "Music": "Entertainment and enjoyment"
        }

        motivations = [
            motivation_map[item]
            for item in interests
            if item in motivation_map
        ]

        primary_motivation = (
            motivations[0]
            if motivations
            else "General utility and convenience"
        )

        return {
            "risk_tolerance": risk_tolerance,
            "decision_style": decision_style,
            "brand_loyalty": brand_loyalty,
            "buying_motivation": primary_motivation,
            "possible_motivations": motivations
        }

    # --------------------------------------------------
    # CALCULATE AFFORDABILITY USING SHOPPING BUDGET
    # --------------------------------------------------

    def calculate_affordability(
        self, persona, product_price
    ):

        monthly_income = self._to_number(
            persona.get("monthly_income", 0)
        )

        shopping_budget = self._to_number(
            persona.get("shopping_budget", 0)
        )

        product_price = self._to_number(product_price)

        if product_price <= shopping_budget:

            affordability_status = "Within Shopping Budget"

            budget_difference = shopping_budget - product_price

        else:

            affordability_status = "Exceeds Shopping Budget"

            budget_difference = product_price - shopping_budget

        if monthly_income > 0:

            income_percentage = (
                product_price / monthly_income
            ) * 100

        else:

            income_percentage = 0

        return {
            "affordability_status": affordability_status,
            "shopping_budget": shopping_budget,
            "product_price": product_price,
            "budget_difference": round(budget_difference, 2),
            "monthly_income": monthly_income,
            "price_to_income_percentage": round(
                income_percentage, 2
            )
        }

    # --------------------------------------------------
    # AI-POWERED MOTIVATION ANALYSIS
    # --------------------------------------------------

    def analyze_motivation(
        self, persona, product_category, product_price, psychology
    ):

        affordability = self.calculate_affordability(
            persona,
            product_price
        )

        affordability_status = affordability[
            "affordability_status"
        ]

        if affordability_status == "Within Shopping Budget":

            affordability_explanation = (
                f"The product costs Rs. {product_price}, "
                f"which is within the consumer's shopping budget "
                f"of Rs. {affordability['shopping_budget']}."
            )

        else:

            affordability_explanation = (
                f"The product costs Rs. {product_price}, "
                f"which exceeds the consumer's shopping budget "
                f"of Rs. {affordability['shopping_budget']} "
                f"by Rs. {affordability['budget_difference']}."
            )

        prompt = f"""
        Analyse the simulated consumer's motivation for a product.

        CONSUMER PROFILE:

        Name: {persona['name']}
        Age: {persona['age']}
        Occupation: {persona['occupation']}
        Monthly income: Rs. {affordability['monthly_income']}
        Shopping budget: Rs. {affordability['shopping_budget']}
        Interests: {persona['interests']}

        PSYCHOLOGICAL ATTRIBUTES:

        Risk tolerance: {psychology['risk_tolerance']}
        Decision style: {psychology['decision_style']}
        Brand loyalty: {psychology['brand_loyalty']}
        Buying motivation: {psychology['buying_motivation']}

        PRODUCT:

        Category: {product_category}
        Price: Rs. {product_price}

        FINANCIAL ANALYSIS:

        Affordability status: {affordability_status}

        {affordability_explanation}

        Product price as a percentage of monthly income:
        {affordability['price_to_income_percentage']}%

        IMPORTANT FINANCIAL RULES:

        1. Shopping budget represents the consumer's allocated
           spending limit. Use it as the primary affordability measure.

        2. Monthly income must not be treated as the amount available
           for shopping.

        3. If product price exceeds shopping budget, clearly state
           that the product is above the allocated budget.

        4. Do not describe a product as affordable merely because
           monthly income is higher than its price.

        5. A consumer may still be interested in a product that
           exceeds their budget, but explain that purchasing it
           may require additional spending or saving.

        ANALYSIS REQUIREMENTS:

        Explain why this synthetic consumer might be interested
        in the product.

        Return ONLY valid JSON with these fields:

        {{
            "primary_motivation": "Main reason for interest",
            "secondary_motivation": "Additional reason",
            "explanation": "A clear explanation in 2-3 sentences",
            "purchase_triggers": [
                "Possible reason 1",
                "Possible reason 2",
                "Possible reason 3"
            ],
            "potential_concerns": [
                "Possible concern 1",
                "Possible concern 2"
            ]
        }}

        Additional instructions:

        - Base the analysis only on the supplied profile.
        - Do not invent personal experiences or preferences.
        - Consider product relevance and psychological attributes.
        - Respect the calculated affordability status.
        - Keep the explanation realistic and concise.
        - These are simulated consumer insights, not facts.
        - Do not make clinical or mental health assessments.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a synthetic consumer research analyst. "
                        "Return valid JSON only. Follow the financial "
                        "constraints supplied in the prompt."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError("Groq returned an empty response.")

        result = json.loads(content)

        required_fields = [
            "primary_motivation",
            "secondary_motivation",
            "explanation",
            "purchase_triggers",
            "potential_concerns"
        ]

        for field in required_fields:

            if field not in result:
                raise ValueError(
                    f"AI response is missing field: {field}"
                )

        # Ensure expected fields have the correct types.
        for field in [
            "primary_motivation",
            "secondary_motivation",
            "explanation"
        ]:

            if not isinstance(result[field], str):
                result[field] = str(result[field])

        for field in [
            "purchase_triggers",
            "potential_concerns"
        ]:

            if not isinstance(result[field], list):
                result[field] = [str(result[field])]

        # Add deterministic financial analysis.
        result["affordability_status"] = affordability_status

        result["affordability_explanation"] = (
            affordability_explanation
        )

        result["budget_difference"] = (
            affordability["budget_difference"]
        )

        result["price_to_income_percentage"] = (
            affordability["price_to_income_percentage"]
        )

        # Add a budget-related concern when necessary.
        if affordability_status == "Exceeds Shopping Budget":

            budget_concern = (
                f"The product exceeds the allocated shopping budget "
                f"by Rs. {affordability['budget_difference']}."
            )

            if budget_concern not in result["potential_concerns"]:

                result["potential_concerns"].append(
                    budget_concern
                )

        return result


# --------------------------------------------------
# TEST EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    from modules.persona import PersonaGenerator

    generator = PersonaGenerator()
    psychology_generator = PsychologyGenerator()

    user = generator.generate_persona()

    product_category = "Smartphone"
    product_price = 15000

    psychology = psychology_generator.generate_psychology(
        user
    )

    motivation = psychology_generator.analyze_motivation(
        user,
        product_category,
        product_price,
        psychology
    )

    print("\n========== SYNTHETIC USER ==========")

    print("Name:", user["name"])
    print("Age:", user["age"])
    print("Occupation:", user["occupation"])
    print("Monthly Income:", user["monthly_income"])
    print("Shopping Budget:", user["shopping_budget"])
    print("Interests:", user["interests"])

    print("\n========== PSYCHOLOGICAL PROFILE ==========")

    for key, value in psychology.items():

        print(f"{key.replace('_', ' ').title()}: {value}")

    print("\n========== AI MOTIVATION ANALYSIS ==========")

    for key, value in motivation.items():

        print(f"\n{key.replace('_', ' ').title()}:")

        if isinstance(value, list):

            for item in value:
                print("-", item)

        else:
            print(value)
