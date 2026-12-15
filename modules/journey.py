
"""
Customer Journey Simulation Module

Generates personalized customer journeys using:
1. Synthetic user personas
2. Behaviour classification
3. Product-specific activities
"""

from typing import Any, Dict, List, Optional

from modules.behaviour import BehaviourAnalyzer


class JourneySimulator:

    def __init__(self, behaviour_analyzer=None):

        self.behaviour_analyzer = (
            behaviour_analyzer
            if behaviour_analyzer is not None
            else BehaviourAnalyzer()
        )

        # Product-specific activities based on customer behaviour
        self.product_activities = {

            "Smartphone": {
                "Price-conscious": [
                    "Compare Smartphone Prices",
                    "Check Discounts and Offers",
                    "Evaluate Affordability"
                ],
                "Technology-focused": [
                    "Explore Technical Specifications",
                    "Compare Camera and Processor",
                    "Check Software and Compatibility"
                ],
                "Fashion-conscious": [
                    "Explore Colours and Designs",
                    "Compare Smartphone Styles",
                    "Check Appearance and Build"
                ],
                "Fitness-oriented": [
                    "Explore Health and Fitness Features",
                    "Check Fitness App Compatibility"
                ]
            },

            "Laptop": {
                "Price-conscious": [
                    "Compare Laptop Prices",
                    "Check Discounts and Offers",
                    "Evaluate Affordability"
                ],
                "Technology-focused": [
                    "Compare Processor and RAM",
                    "Explore Technical Specifications",
                    "Check Performance and Compatibility"
                ],
                "Fashion-conscious": [
                    "Explore Laptop Designs",
                    "Compare Colours and Build Quality"
                ]
            },

            "Clothing": {
                "Price-conscious": [
                    "Compare Clothing Prices",
                    "Check Discounts and Offers"
                ],
                "Fashion-conscious": [
                    "Explore Styles and Designs",
                    "Compare Available Options",
                    "Check Size and Fit"
                ],
                "Quality-focused": [
                    "Check Fabric Quality",
                    "Review Product Durability"
                ]
            },

            "Fitness Equipment": {
                "Price-conscious": [
                    "Compare Equipment Prices",
                    "Check Discounts and Offers"
                ],
                "Fitness-oriented": [
                    "Explore Fitness Features",
                    "Check Exercise Compatibility",
                    "Evaluate Equipment Benefits"
                ],
                "Technology-focused": [
                    "Explore Smart Features",
                    "Check Technical Specifications"
                ]
            },

            "Travel Package": {
                "Price-conscious": [
                    "Compare Package Prices",
                    "Check Travel Discounts"
                ],
                "Travel-oriented": [
                    "Explore Destinations",
                    "Compare Travel Packages",
                    "Review Accommodation Options"
                ],
                "Convenience-focused": [
                    "Check Booking Convenience",
                    "Review Transport and Accommodation"
                ]
            },

            "Food": {
                "Price-conscious": [
                    "Compare Food Prices",
                    "Check Available Offers"
                ],
                "Quality-focused": [
                    "Review Food Quality",
                    "Check Ingredients"
                ]
            },

            "Books": {
                "Price-conscious": [
                    "Compare Book Prices",
                    "Check Discounts"
                ],
                "Technology-focused": [
                    "Explore Digital Book Options",
                    "Compare Available Formats"
                ]
            },

            "Financial Product": {
                "Price-conscious": [
                    "Compare Fees and Charges",
                    "Evaluate Affordability"
                ],
                "Technology-focused": [
                    "Explore Digital Banking Features",
                    "Check Security Features"
                ]
            }
        }

        self.default_activities = [
            "Compare Available Options",
            "Review Product Details"
        ]

    def _identify_product(self, product):

        if not product:
            return None

        product = product.strip().lower()

        for category in self.product_activities:

            if category.lower() == product:
                return category

        return None

    def _get_behaviour_activities(self, product, behaviour):

        category = self._identify_product(product)

        if category is None:
            return self.default_activities

        activities = self.product_activities[category]

        # Match behaviour without depending on capitalization
        for behaviour_name, steps in activities.items():

            if behaviour_name.lower() == behaviour.strip().lower():
                return steps

        return self.default_activities

    def simulate_journey(
        self,
        persona: Dict[str, Any],
        product: Optional[str] = None
    ) -> Dict[str, Any]:

        if not isinstance(persona, dict):
            raise TypeError("Persona must be a dictionary.")

        if not persona.get("name"):
            raise ValueError("Persona must contain a name.")

        behaviour = self.behaviour_analyzer.identify_behaviour(
            persona
        )

        if not isinstance(behaviour, str) or not behaviour.strip():
            raise ValueError("Unable to identify user behaviour.")

        personalized_steps = self._get_behaviour_activities(
            product,
            behaviour
        )

        journey_steps = [
            "Open Application",
            "Explore Products",
            *personalized_steps,
            "Select Product",
            "Review Product Details",
            "Add Product to Cart",
            "Review Shopping Cart",
            "Proceed to Checkout",
            "Complete Payment",
            "Receive Order Confirmation"
        ]

        # Remove duplicate activities while preserving order
        journey_steps = list(dict.fromkeys(journey_steps))

        return {
            "user_id": persona.get("user_id"),
            "user": persona["name"],
            "product": product,
            "behaviour": behaviour,
            "steps": journey_steps,
            "total_steps": len(journey_steps)
        }

    def simulate_multiple_journeys(
        self,
        personas: List[Dict[str, Any]],
        product: Optional[str] = None
    ) -> List[Dict[str, Any]]:

        if not isinstance(personas, list):
            raise TypeError("Personas must be provided as a list.")

        return [
            self.simulate_journey(persona, product)
            for persona in personas
        ]


# Independent module testing
if __name__ == "__main__":

    from modules.persona import PersonaGenerator

    generator = PersonaGenerator()
    simulator = JourneySimulator()

    personas = generator.generate_multiple_personas(5)

    journeys = simulator.simulate_multiple_journeys(
        personas,
        product="Smartphone"
    )

    for journey in journeys:

        print("\n" + "=" * 45)
        print("User:", journey["user"])
        print("Behaviour:", journey["behaviour"])
        print("Product:", journey["product"])
        print("Total Steps:", journey["total_steps"])

        print("\nCustomer Journey:")

        for index, step in enumerate(journey["steps"], 1):
            print(f"{index}. {step}")
