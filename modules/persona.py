
import random
import uuid


class PersonaGenerator:

    def __init__(self):

        # Occupation-based age and income ranges
        self.occupations = {
            "Student": {"age": (18, 25), "income": (0, 15000)},
            "Working Professional": {"age": (23, 40), "income": (20000, 100000)},
            "Business Owner": {"age": (28, 55), "income": (30000, 200000)},
            "Homemaker": {"age": (25, 60), "income": (0, 40000)},
            "Freelancer": {"age": (21, 45), "income": (10000, 80000)}
        }

        # Age groups
        self.age_groups = {
            "Young": (18, 25),
            "Adult": (26, 35),
            "Middle-aged": (36, 50),
            "Senior": (51, 60)
        }

        # Gender options
        self.genders = ["Male", "Female"]

        # First names based on selected gender
        self.first_names = {
            "Male": [
                "Aarav", "Arjun", "Rohan", "Aditya", "Rahul",
                "Karthik", "Vikram", "Sai", "Krishna", "Varun",
                "Abhishek", "Ravi", "Nikhil", "Sanjay", "Akhil"
            ],

            "Female": [
                "Aadhya", "Ananya", "Priya", "Sneha", "Kavya",
                "Ishita", "Divya", "Meera", "Saanvi", "Pooja",
                "Keerthi", "Sravya", "Lakshmi", "Swathi", "Nisha"
            ]
        }

        # Surnames
        self.last_names = [
            "Sharma", "Reddy", "Patel", "Rao", "Kumar",
            "Verma", "Nair", "Mehta", "Iyer", "Gupta",
            "Singh", "Das", "Joshi", "Mishra", "Shetty"
        ]

        # Interests
        self.interests = [
            "Technology", "Fashion", "Fitness", "Travel",
            "Music", "Sports", "Cooking", "Reading",
            "Business", "Gaming", "Finance", "Shopping"
        ]

        # Locations
        self.locations = [
            "Hyderabad", "Bengaluru", "Chennai",
            "Mumbai", "Delhi", "Pune"
        ]

        self.used_names = set()

    # Generate a unique synthetic name
    def generate_name(self, gender):

        for _ in range(100):

            first_name = random.choice(self.first_names[gender])
            last_name = random.choice(self.last_names)

            full_name = f"{first_name} {last_name}"

            if full_name not in self.used_names:
                self.used_names.add(full_name)
                return full_name

        raise ValueError("Unable to generate a unique name")

    # Identify age group
    def get_age_group(self, age):

        for group, (minimum, maximum) in self.age_groups.items():

            if minimum <= age <= maximum:
                return group

        return None

    # Classify shopping budget
    def get_budget_category(self, shopping_budget):

        if shopping_budget < 2000:
            return "Low"

        elif shopping_budget <= 7000:
            return "Medium"

        return "High"

    # Generate advanced consumer attributes
    def generate_advanced_attributes(self, shopping_budget):

        return {
            "budget_category": self.get_budget_category(
                shopping_budget
            ),

            "risk_taking": random.choice([
                "Low", "Moderate", "High"
            ]),

            "brand_loyalty": random.choice([
                "Low", "Moderate", "High"
            ]),

            "shopping_preference": random.choice([
                "Online", "Offline", "Both"
            ])
        }

    # Generate one synthetic persona
    def generate_persona(
        self,
        occupation=None,
        age_group=None,
        gender=None,
        location=None
    ):

        if occupation is None:
            occupation = random.choice(list(self.occupations))

        if occupation not in self.occupations:
            raise ValueError("Invalid occupation")

        if gender is None:
            gender = random.choice(self.genders)

        if gender not in self.genders:
            raise ValueError("Invalid gender")

        if location is None:
            location = random.choice(self.locations)

        if location not in self.locations:
            raise ValueError("Invalid location")

        details = self.occupations[occupation]

        min_age, max_age = details["age"]

        if age_group is not None:

            if age_group not in self.age_groups:
                raise ValueError("Invalid age group")

            group_min, group_max = self.age_groups[age_group]

            min_age = max(min_age, group_min)
            max_age = min(max_age, group_max)

            if min_age > max_age:
                raise ValueError(
                    "Selected age group is not suitable for this occupation"
                )

        age = random.randint(min_age, max_age)

        min_income, max_income = details["income"]

        income = random.randint(min_income, max_income)

        shopping_budget = round(
            income * random.uniform(0.1, 0.3)
        )

        # Generate basic persona
        persona = {
            "user_id": str(uuid.uuid4())[:8],
            "name": self.generate_name(gender),
            "age": age,
            "age_group": self.get_age_group(age),
            "gender": gender,
            "occupation": occupation,
            "monthly_income": income,
            "shopping_budget": shopping_budget,
            "interests": random.sample(self.interests, 3),
            "location": location
        }

        # Add advanced consumer attributes
        persona.update(
            self.generate_advanced_attributes(
                shopping_budget
            )
        )

        return persona

    # Generate multiple diverse personas
    def generate_multiple_personas(
        self,
        count,
        selected_age_groups=None
    ):

        if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
            raise ValueError("Count must be a positive integer")

        if selected_age_groups is None:
            selected_age_groups = list(self.age_groups)

        if not selected_age_groups:
            raise ValueError("Select at least one age group")

        for group in selected_age_groups:

            if group not in self.age_groups:
                raise ValueError(f"Invalid age group: {group}")

        occupations = list(self.occupations)
        genders = self.genders.copy()
        locations = self.locations.copy()

        random.shuffle(genders)
        random.shuffle(locations)

        occupation_counts = {
            occupation: 0 for occupation in occupations
        }

        personas = []

        for i in range(count):

            occupation = occupations[i % len(occupations)]

            min_age, max_age = self.occupations[occupation]["age"]

            eligible_groups = [
                group for group in selected_age_groups
                if max(min_age, self.age_groups[group][0])
                <= min(max_age, self.age_groups[group][1])
            ]

            if not eligible_groups:
                raise ValueError(
                    f"No selected age group is compatible with {occupation}"
                )

            count_for_occupation = occupation_counts[occupation]

            age_group = eligible_groups[
                count_for_occupation % len(eligible_groups)
            ]

            persona = self.generate_persona(
                occupation=occupation,
                age_group=age_group,
                gender=genders[i % len(genders)],
                location=locations[i % len(locations)]
            )

            personas.append(persona)

            occupation_counts[occupation] += 1

        return personas


# Main execution
if __name__ == "__main__":

    generator = PersonaGenerator()

    users = generator.generate_multiple_personas(
        count=20,
        selected_age_groups=[
            "Young", "Adult", "Middle-aged", "Senior"
        ]
    )

    print("\n========== ADVANCED SYNTHETIC PERSONAS ==========")

    for user in users:

        print("\n------------------------------")

        for key, value in user.items():
            print(f"{key}: {value}")

    print("\nTotal personas generated:", len(users))
