
import os
import pandas as pd

from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)
from xml.sax.saxutils import escape


class ResearchReportGenerator:

    def __init__(self, output_directory="reports"):

        self.output_directory = output_directory

        os.makedirs(
            self.output_directory,
            exist_ok=True
        )

        # Available content width after page margins
        self.available_width = A4[0] - (1.4 * inch)

        self.styles = getSampleStyleSheet()

        self.styles.add(
            ParagraphStyle(
                name="ReportTitle",
                parent=self.styles["Title"],
                fontSize=22,
                leading=28,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#17365D"),
                spaceAfter=15
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="SectionHeading",
                parent=self.styles["Heading2"],
                fontSize=14,
                leading=18,
                textColor=colors.HexColor("#17365D"),
                spaceBefore=15,
                spaceAfter=8
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="ReportBody",
                parent=self.styles["BodyText"],
                fontSize=9,
                leading=14,
                spaceAfter=7
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="TableCell",
                parent=self.styles["BodyText"],
                fontSize=7,
                leading=9,
                wordWrap="CJK"
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="TableHeader",
                parent=self.styles["BodyText"],
                fontSize=8,
                leading=10,
                textColor=colors.white,
                alignment=TA_CENTER
            )
        )

    # --------------------------------------------------
    # HELPER FUNCTIONS
    # --------------------------------------------------

    def _safe_text(self, value):

        if value is None:
            return "N/A"

        if isinstance(value, (list, tuple)):
            return ", ".join(
                str(item) for item in value
            ) if value else "N/A"

        if isinstance(value, dict):
            return str(value)

        try:
            if pd.isna(value):
                return "N/A"
        except (TypeError, ValueError):
            pass

        return str(value)

    def _paragraph(self, value, style="ReportBody"):

        return Paragraph(
            escape(self._safe_text(value)),
            self.styles[style]
        )

    def _section_heading(self, title):

        return [
            Spacer(1, 10),
            self._paragraph(title, "SectionHeading"),
            HRFlowable(
                width="100%",
                thickness=0.8,
                color=colors.HexColor("#A6BBD5")
            ),
            Spacer(1, 8)
        ]

    def _get_dataframe(self, data):

        if data is None:
            return pd.DataFrame()

        if isinstance(data, pd.DataFrame):
            return data.copy()

        if isinstance(data, dict):

            if not data:
                return pd.DataFrame()

            # Single result dictionary
            if any(
                not isinstance(value, (dict, list, tuple))
                for value in data.values()
            ):
                return pd.DataFrame([data])

            # Multiple results indexed by user ID
            return pd.DataFrame.from_dict(
                data,
                orient="index"
            ).reset_index(drop=True)

        if isinstance(data, (list, tuple)):
            return pd.DataFrame(data)

        return pd.DataFrame()

    def _create_table(self, dataframe, max_rows=30):

        if dataframe is None or dataframe.empty:
            return self._paragraph("No data available.")

        display_df = dataframe.head(max_rows).copy()

        if len(display_df.columns) == 0:
            return self._paragraph("No data available.")

        table_data = [
            [
                self._paragraph(column, "TableHeader")
                for column in display_df.columns
            ]
        ]

        for _, row in display_df.iterrows():

            table_data.append([
                self._paragraph(value, "TableCell")
                for value in row.tolist()
            ])

        column_count = len(display_df.columns)

        # Divide available page width equally among columns
        column_width = self.available_width / column_count

        table = Table(
            table_data,
            colWidths=[column_width] * column_count,
            repeatRows=1,
            hAlign="LEFT"
        )

        table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#17365D")
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#C7D2E0")
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#F1F5FA")
                    ]
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                )
            ])
        )

        return table

    def _add_key_value_table(self, data):

        table_data = []

        for key, value in data.items():

            table_data.append([
                self._paragraph(key),
                self._paragraph(value)
            ])

        table = Table(
            table_data,
            colWidths=[
                2.3 * inch,
                self.available_width - (2.3 * inch)
            ]
        )

        table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    colors.HexColor("#E7EDF5")
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#C7D2E0")
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                )
            ])
        )

        return table

    # --------------------------------------------------
    # REPORT HEADER AND FOOTER
    # --------------------------------------------------

    def _add_page_number(self, canvas, document):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)

        canvas.drawString(
            0.7 * inch,
            0.45 * inch,
            "Generation of Synthetic Users Using Gen-AI"
        )

        canvas.drawRightString(
            A4[0] - (0.7 * inch),
            0.45 * inch,
            f"Page {document.page}"
        )

        canvas.restoreState()

    # --------------------------------------------------
    # PERSONA ANALYTICS
    # --------------------------------------------------

    def _add_persona_section(self, story, personas):

        story.extend(
            self._section_heading("1. Synthetic Persona Analysis")
        )

        if not personas:

            story.append(
                self._paragraph(
                    "No synthetic personas were provided."
                )
            )
            return

        persona_df = pd.DataFrame(personas)

        total_personas = len(personas)

        average_age = (
            persona_df["age"].mean()
            if "age" in persona_df.columns
            else 0
        )

        average_income = (
            persona_df["monthly_income"].mean()
            if "monthly_income" in persona_df.columns
            else 0
        )

        average_budget = (
            persona_df["shopping_budget"].mean()
            if "shopping_budget" in persona_df.columns
            else 0
        )

        summary = {
            "Total Synthetic Users": total_personas,
            "Average Age": round(average_age, 2),
            "Average Monthly Income": (
                f"INR {average_income:,.2f}"
            ),
            "Average Shopping Budget": (
                f"INR {average_budget:,.2f}"
            )
        }

        story.append(
            self._add_key_value_table(summary)
        )

        story.append(Spacer(1, 12))

        columns = [
            "name",
            "age",
            "age_group",
            "gender",
            "occupation",
            "monthly_income",
            "budget_category"
        ]

        available_columns = [
            column
            for column in columns
            if column in persona_df.columns
        ]

        if available_columns:

            story.append(
                self._paragraph("Synthetic Customer Profiles")
            )

            story.append(
                self._create_table(
                    persona_df[available_columns]
                )
            )

    # --------------------------------------------------
    # BEHAVIOUR ANALYTICS
    # --------------------------------------------------

    def _add_behaviour_section(self, story, behaviour_results):

        story.extend(
            self._section_heading("2. Consumer Behaviour Analysis")
        )

        behaviour_df = self._get_dataframe(
            behaviour_results
        )

        if behaviour_df.empty:

            story.append(
                self._paragraph(
                    "No behaviour analysis results available."
                )
            )
            return

        if "behaviour" in behaviour_df.columns:

            distribution = (
                behaviour_df["behaviour"]
                .value_counts()
                .reset_index()
            )

            distribution.columns = [
                "Behaviour",
                "Count"
            ]

            story.append(
                self._paragraph(
                    "Consumer Behaviour Distribution"
                )
            )

            story.append(
                self._create_table(distribution)
            )

            story.append(Spacer(1, 10))

        columns = [
            "product_category",
            "behaviour",
            "purchase_intention_score",
            "purchase_likelihood",
            "product_price"
        ]

        available_columns = [
            column
            for column in columns
            if column in behaviour_df.columns
        ]

        if available_columns:

            story.append(
                self._paragraph("Purchase Analysis Details")
            )

            story.append(
                self._create_table(
                    behaviour_df[available_columns]
                )
            )

    # --------------------------------------------------
    # PURCHASE INTENTION ANALYTICS
    # --------------------------------------------------

    def _add_purchase_section(self, story, behaviour_results):

        story.extend(
            self._section_heading("3. Purchase Intention Analysis")
        )

        behaviour_df = self._get_dataframe(
            behaviour_results
        )

        if (
            behaviour_df.empty
            or "purchase_intention_score"
            not in behaviour_df.columns
        ):

            story.append(
                self._paragraph(
                    "No purchase intention data available."
                )
            )
            return

        scores = pd.to_numeric(
            behaviour_df["purchase_intention_score"],
            errors="coerce"
        ).dropna()

        if scores.empty:

            story.append(
                self._paragraph(
                    "Purchase scores are unavailable."
                )
            )
            return

        summary = {
            "Average Purchase Score": f"{scores.mean():.2f}%",
            "Highest Purchase Score": f"{scores.max():.2f}%",
            "Lowest Purchase Score": f"{scores.min():.2f}%"
        }

        story.append(
            self._add_key_value_table(summary)
        )

        if "purchase_likelihood" in behaviour_df.columns:

            likelihood = (
                behaviour_df["purchase_likelihood"]
                .value_counts()
                .reset_index()
            )

            likelihood.columns = [
                "Purchase Likelihood",
                "Count"
            ]

            story.append(Spacer(1, 10))

            story.append(
                self._paragraph(
                    "Purchase Likelihood Distribution"
                )
            )

            story.append(
                self._create_table(likelihood)
            )

    # --------------------------------------------------
    # SURVEY ANALYTICS
    # --------------------------------------------------

    def _add_survey_section(self, story, survey_responses):

        story.extend(
            self._section_heading("4. Synthetic Survey Analysis")
        )

        survey_df = self._get_dataframe(
            survey_responses
        )

        if survey_df.empty:

            story.append(
                self._paragraph(
                    "No survey responses available."
                )
            )
            return

        summary = {
            "Total Survey Responses": len(survey_df)
        }

        if "rating" in survey_df.columns:

            ratings = pd.to_numeric(
                survey_df["rating"],
                errors="coerce"
            ).dropna()

            if not ratings.empty:

                summary.update({
                    "Average Rating": round(ratings.mean(), 2),
                    "Highest Rating": ratings.max(),
                    "Lowest Rating": ratings.min()
                })

        story.append(
            self._add_key_value_table(summary)
        )

        if "sentiment" in survey_df.columns:

            sentiment = (
                survey_df["sentiment"]
                .value_counts()
                .reset_index()
            )

            sentiment.columns = [
                "Sentiment",
                "Count"
            ]

            story.append(Spacer(1, 10))

            story.append(
                self._paragraph(
                    "Survey Sentiment Distribution"
                )
            )

            story.append(
                self._create_table(sentiment)
            )

        columns = [
            "name",
            "age_group",
            "occupation",
            "question",
            "answer",
            "rating",
            "sentiment"
        ]

        available_columns = [
            column
            for column in columns
            if column in survey_df.columns
        ]

        if available_columns:

            story.append(Spacer(1, 10))

            story.append(
                self._paragraph("Survey Response Details")
            )

            story.append(
                self._create_table(
                    survey_df[available_columns],
                    max_rows=25
                )
            )

    # --------------------------------------------------
    # PRODUCT FEATURE ANALYTICS
    # --------------------------------------------------

    def _add_feature_section(
        self,
        story,
        feature_evaluations,
        feature_ranking
    ):

        story.extend(
            self._section_heading("5. Product Feature Analysis")
        )

        evaluations_df = self._get_dataframe(
            feature_evaluations
        )

        ranking_df = self._get_dataframe(
            feature_ranking
        )

        if evaluations_df.empty and ranking_df.empty:

            story.append(
                self._paragraph(
                    "No product feature evaluation data available."
                )
            )
            return

        if not evaluations_df.empty:

            if (
                "feature" in evaluations_df.columns
                and "rating" in evaluations_df.columns
            ):

                feature_summary = (
                    evaluations_df.groupby("feature")
                    .agg(
                        average_rating=("rating", "mean"),
                        total_responses=("rating", "count")
                    )
                    .reset_index()
                    .sort_values(
                        "average_rating",
                        ascending=False
                    )
                )

                feature_summary["average_rating"] = (
                    feature_summary["average_rating"].round(2)
                )

                story.append(
                    self._paragraph(
                        "Feature Preference Summary"
                    )
                )

                story.append(
                    self._create_table(feature_summary)
                )

            story.append(Spacer(1, 10))

        if not ranking_df.empty:

            story.append(
                self._paragraph(
                    "Overall Product Feature Ranking"
                )
            )

            story.append(
                self._create_table(ranking_df)
            )

    # --------------------------------------------------
    # CUSTOMER JOURNEY ANALYTICS
    # --------------------------------------------------

    def _add_journey_section(self, story, journeys):

        story.extend(
            self._section_heading("6. Customer Journey Analysis")
        )

        if not journeys:

            story.append(
                self._paragraph(
                    "Customer journey simulation data was not provided."
                )
            )
            return

        if isinstance(journeys, dict):
            journeys = list(journeys.values())

        journey_rows = []

        for journey in journeys:

            if not isinstance(journey, dict):
                continue

            steps = journey.get("steps", [])

            journey_rows.append({
                "Customer": journey.get(
                    "user",
                    journey.get("name", "N/A")
                ),
                "Product": journey.get("product", "N/A"),
                "Behaviour": journey.get("behaviour", "N/A"),
                "Total Steps": journey.get(
                    "total_steps",
                    len(steps)
                )
            })

        if not journey_rows:

            story.append(
                self._paragraph(
                    "No valid customer journeys available."
                )
            )
            return

        story.append(
            self._create_table(
                pd.DataFrame(journey_rows)
            )
        )

        story.append(Spacer(1, 10))

        for index, journey in enumerate(journeys, start=1):

            if not isinstance(journey, dict):
                continue

            steps = journey.get("steps", [])

            if steps:

                story.append(
                    self._paragraph(
                        f"Journey {index}: "
                        f"{journey.get('user', 'Synthetic User')}"
                    )
                )

                for step_number, step in enumerate(
                    steps,
                    start=1
                ):

                    story.append(
                        self._paragraph(
                            f"{step_number}. {step}"
                        )
                    )

                story.append(Spacer(1, 8))

    # --------------------------------------------------
    # GENERATE COMPLETE PDF REPORT
    # --------------------------------------------------

    def generate_report(
        self,
        personas,
        behaviour_results=None,
        survey_responses=None,
        feature_evaluations=None,
        feature_ranking=None,
        journeys=None,
        output_path=None
    ):

        if personas is None:
            personas = []

        if output_path is None:

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            output_path = os.path.join(
                self.output_directory,
                f"synthetic_research_report_{timestamp}.pdf"
            )

        output_directory = os.path.dirname(output_path)

        if output_directory:
            os.makedirs(output_directory, exist_ok=True)

        document = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=0.7 * inch,
            leftMargin=0.7 * inch,
            topMargin=0.7 * inch,
            bottomMargin=0.7 * inch
        )

        story = []

        # Report title

        story.append(
            self._paragraph(
                "Generation of Synthetic Users Using Gen-AI",
                "ReportTitle"
            )
        )

        story.append(
            self._paragraph(
                "Synthetic Customer Research Report"
            )
        )

        story.append(
            self._paragraph(
                f"Generated on: "
                f"{datetime.now().strftime('%d %B %Y, %I:%M %p')}"
            )
        )

        story.append(Spacer(1, 15))

        # Project overview

        story.extend(
            self._section_heading("Project Overview")
        )

        story.append(
            self._paragraph(
                "This report presents findings generated by an "
                "AI-powered synthetic user research platform. "
                "The system creates simulated customer profiles, "
                "analyses consumer behaviour, estimates purchase "
                "intention, generates survey responses and evaluates "
                "product feature preferences."
            )
        )

        # Research sections

        self._add_persona_section(
            story,
            personas
        )

        self._add_behaviour_section(
            story,
            behaviour_results
        )

        self._add_purchase_section(
            story,
            behaviour_results
        )

        self._add_survey_section(
            story,
            survey_responses
        )

        self._add_feature_section(
            story,
            feature_evaluations,
            feature_ranking
        )

        self._add_journey_section(
            story,
            journeys
        )

        # Conclusion

        story.extend(
            self._section_heading("Conclusion")
        )

        story.append(
            self._paragraph(
                "The platform combines synthetic persona generation, "
                "behaviour analysis, psychology, surveys, product "
                "feature testing and customer journey simulation "
                "to demonstrate an AI-supported research workflow."
            )
        )

        story.append(
            self._paragraph(
                "Important Note: All personas, responses, predictions "
                "and findings in this report are synthetic simulations. "
                "They do not represent actual customers or statistically "
                "validated market research."
            )
        )

        # Build PDF

        document.build(
            story,
            onFirstPage=self._add_page_number,
            onLaterPages=self._add_page_number
        )

        return output_path


# --------------------------------------------------
# INDEPENDENT TEST
# --------------------------------------------------

if __name__ == "__main__":

    generator = ResearchReportGenerator()

    sample_personas = [
        {
            "user_id": "USER001",
            "name": "Aarav Sharma",
            "age": 23,
            "age_group": "Young",
            "gender": "Male",
            "occupation": "Student",
            "monthly_income": 20000,
            "shopping_budget": 4000,
            "budget_category": "Medium"
        },
        {
            "user_id": "USER002",
            "name": "Priya Reddy",
            "age": 29,
            "age_group": "Adult",
            "gender": "Female",
            "occupation": "Software Engineer",
            "monthly_income": 35000,
            "shopping_budget": 7000,
            "budget_category": "Medium"
        }
    ]

    sample_behaviour = {
        "USER001": {
            "product_category": "Smartphone",
            "behaviour": "Price-conscious",
            "purchase_intention_score": 65,
            "purchase_likelihood": "Moderate",
            "product_price": 15000
        },
        "USER002": {
            "product_category": "Laptop",
            "behaviour": "Technology-oriented",
            "purchase_intention_score": 85,
            "purchase_likelihood": "High",
            "product_price": 45000
        }
    }

    sample_surveys = pd.DataFrame([
        {
            "name": "Aarav Sharma",
            "age_group": "Young",
            "occupation": "Student",
            "question": "How important is price?",
            "answer": "Very important",
            "rating": 4,
            "sentiment": "Positive"
        },
        {
            "name": "Priya Reddy",
            "age_group": "Adult",
            "occupation": "Software Engineer",
            "question": "How important is performance?",
            "answer": "Extremely important",
            "rating": 5,
            "sentiment": "Positive"
        }
    ])

    sample_evaluations = pd.DataFrame([
        {
            "feature": "Battery Life",
            "rating": 5
        },
        {
            "feature": "Camera Quality",
            "rating": 4
        },
        {
            "feature": "Battery Life",
            "rating": 4
        }
    ])

    sample_ranking = pd.DataFrame([
        {
            "overall_rank": 1,
            "feature": "Battery Life",
            "average_rating": 4.5
        },
        {
            "overall_rank": 2,
            "feature": "Camera Quality",
            "average_rating": 4.0
        }
    ])

    sample_journeys = [
        {
            "user": "Aarav Sharma",
            "product": "Smartphone",
            "behaviour": "Price-conscious",
            "total_steps": 4,
            "steps": [
                "Open Application",
                "Explore Products",
                "Compare Product Prices",
                "Complete Purchase"
            ]
        }
    ]

    path = generator.generate_report(
        personas=sample_personas,
        behaviour_results=sample_behaviour,
        survey_responses=sample_surveys,
        feature_evaluations=sample_evaluations,
        feature_ranking=sample_ranking,
        journeys=sample_journeys
    )

    print("PDF report generated successfully!")
    print("Report location:", path)
