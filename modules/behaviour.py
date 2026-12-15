
class BehaviourAnalyzer:

    def __init__(self):

        self.category_interests = {
            "Smartphone": ["Technology", "Gaming"],
            "Laptop": ["Technology", "Gaming", "Business"],
            "Clothing": ["Fashion", "Shopping"],
            "Fitness Equipment": ["Fitness", "Sports"],
            "Travel Package": ["Travel"],
            "Food": ["Cooking"],
            "Books": ["Reading"],
            "Financial Product": ["Finance", "Business"]
        }

    # Identify the user's primary behaviour
    def identify_behaviour(self, persona):

        income = persona["monthly_income"]
        interests = persona["interests"]

        if income < 20000:
            return "Price-conscious"

        if "Technology" in interests or "Gaming" in interests:
            return "Technology-focused"

        if "Fashion" in interests or "Shopping" in interests:
            return "Fashion-conscious"

        if "Fitness" in interests or "Sports" in interests:
            return "Fitness-oriented"

        if "Travel" in interests:
            return "Travel-oriented"

        return "Balanced consumer"

    # Calculate affordability based on shopping budget
    def calculate_affordability(self, budget, product_price):

        if product_price <= budget:
            return 100

        ratio = product_price / max(budget, 1)

        if ratio <= 1.5:
            return 75
        elif ratio <= 2:
            return 50
        elif ratio <= 3:
            return 25
        else:
            return 0

    # Calculate suitability based on monthly income
    def calculate_income_suitability(self, income, product_price):

        if income <= 0:
            return 0

        ratio = product_price / income

        if ratio <= 0.10:
            return 100
        elif ratio <= 0.25:
            return 75
        elif ratio <= 0.50:
            return 50
        elif ratio <= 1:
            return 25
        else:
            return 0

    # Predict simulated purchase intention
    def predict_purchase_intention(self, persona, product_price,
                                   product_category):

        if product_price <= 0:
            raise ValueError("Product price must be greater than zero")

        if product_category not in self.category_interests:
            raise ValueError("Invalid product category")

        budget = persona["shopping_budget"]
        income = persona["monthly_income"]
        interests = persona["interests"]

        # Factor 1: Affordability
        affordability_score = self.calculate_affordability(
            budget, product_price
        )

        # Factor 2: Interest match
        relevant_interests = self.category_interests[product_category]

        matching_interests = [
            interest for interest in interests
            if interest in relevant_interests
        ]

        interest_score = (
            len(matching_interests) / len(relevant_interests)
        ) * 100

        # Factor 3: Income suitability
        income_score = self.calculate_income_suitability(
            income, product_price
        )

        # Weighted purchase intention score
        score = (
            affordability_score * 0.50
            + interest_score * 0.35
            + income_score * 0.15
        )

        score = round(max(0, min(100, score)), 2)

        if score >= 70:
            likelihood = "High"
        elif score >= 40:
            likelihood = "Moderate"
        else:
            likelihood = "Low"

        return {
            "behaviour": self.identify_behaviour(persona),
            "product_category": product_category,
            "product_price": product_price,
            "affordability_score": round(affordability_score, 2),
            "interest_score": round(interest_score, 2),
            "income_suitability_score": round(income_score, 2),
            "purchase_intention_score": score,
            "purchase_likelihood": likelihood,
            "matching_interests": matching_interests
        }


# Test execution
if __name__ == "__main__":

    from modules.persona import PersonaGenerator

    generator = PersonaGenerator()

    users = generator.generate_multiple_personas(
        count=5,
        selected_age_groups=["Young", "Adult", "Middle-aged"]
    )

    analyzer = BehaviourAnalyzer()

    product_price = 15000
    product_category = "Smartphone"

    for user in users:

        result = analyzer.predict_purchase_intention(
            user,
            product_price,
            product_category
        )

        print("\n------------------------------")
        print("Customer:", user["name"])
        print("Occupation:", user["occupation"])
        print("Behaviour:", result["behaviour"])
        print("Product:", result["product_category"])
        print("Product Price: ₹", result["product_price"])
        print("Affordability Score:", result["affordability_score"])
        print("Interest Score:", result["interest_score"])
        print("Income Suitability:", result["income_suitability_score"])
        print("Purchase Intention:", result["purchase_intention_score"])
        print("Purchase Likelihood:", result["purchase_likelihood"])
        print("Matching Interests:", result["matching_interests"])
