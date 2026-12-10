
import os
import json
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai


load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")


st.set_page_config(
    page_title="AI Security & Privacy Risk Assistant",
    page_icon=":material/shield_lock:",
    layout="wide"
)

st.title("AI Security & Privacy Risk Assistant")
st.caption(
    "Identify potential security and privacy risks "
    "in your business processes using AI."
)

st.divider()



st.subheader("1. Business Process Input")

business_process = st.text_area(
    "Describe your business process:",
    placeholder=(
        "Example: Our mobile payment application collects "
        "customer names, email addresses and transaction details. "
        "Information is stored in a cloud database and shared "
        "with a third-party payment provider."
    ),
    height=150
)


def classify_risk(likelihood, impact):

    score = likelihood * impact

    if score <= 4:
        level = "Low"

    elif score <= 12:
        level = "Medium"

    else:
        level = "High"

    return score, level




def analyse_business_process(description):

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an AI Security and Privacy Risk Analyst.

    Analyse this business process:

    {description}

    Identify relevant potential risks in these areas.

    SECURITY RISKS:
    - Authentication weaknesses
    - Weak access controls
    - Data breaches and information leakage
    - Insecure data storage
    - Weak encryption
    - Third-party security risks
    - API security vulnerabilities

    PRIVACY RISKS:
    - Excessive collection of personal data
    - Lack of user consent
    - Unauthorised use of personal data
    - Excessive data retention
    - Lack of transparency
    - Unauthorised data sharing
    - Data subject rights concerns

    For each risk provide:

    - risk_name
    - category (Security or Privacy)
    - description
    - likelihood (integer 1 to 5)
    - impact (integer 1 to 5)
    - recommendation

    Likelihood:
    1 = Rare
    2 = Unlikely
    3 = Possible
    4 = Likely
    5 = Almost certain

    Impact:
    1 = Negligible
    2 = Minor
    3 = Moderate
    4 = Major
    5 = Severe

    Instructions:
    - Identify only relevant risks.
    - Do not assume missing controls are confirmed weaknesses.
    - State assumptions where information is missing.
    - Avoid unsupported compliance claims.
    - Provide practical recommendations.

    Return ONLY valid JSON in this format:

    {{
        "risks": [
            {{
                "risk_name": "Example risk",
                "category": "Security",
                "description": "Risk explanation",
                "likelihood": 4,
                "impact": 5,
                "recommendation": "Recommended action"
            }}
        ]
    }}
    """

    # Retry temporary server errors
    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            if not response.text:
                raise ValueError("Empty AI response.")

            return json.loads(response.text)

        except Exception as e:

            if "503" in str(e) or "UNAVAILABLE" in str(e):

                if attempt < 2:
                    time.sleep(5 * (attempt + 1))
                else:
                    raise

            else:
                raise



if st.button(
    "Analyse Business Process",
    type="primary",
    icon=":material/search:"
):

    if not business_process.strip():

        st.warning(
            "Please enter a business process before starting the analysis.",
            icon=":material/warning:"
        )

    elif not api_key:

        st.error(
            "Gemini API key not found. Please check your .env file.",
            icon=":material/error:"
        )

    else:

        try:

            with st.spinner("AI is analysing your business process..."):

                result = analyse_business_process(business_process)

            risks = result.get("risks", [])

            processed_risks = []

            for risk in risks:

                try:

                    likelihood = int(risk["likelihood"])
                    impact = int(risk["impact"])

                    if not (1 <= likelihood <= 5 and 1 <= impact <= 5):
                        continue

                    category = risk["category"].strip().title()

                    if category not in ["Security", "Privacy"]:
                        continue

                    score, level = classify_risk(
                        likelihood,
                        impact
                    )

                    processed_risks.append({
                        "Risk": risk["risk_name"],
                        "Category": category,
                        "Description": risk["description"],
                        "Likelihood": likelihood,
                        "Impact": impact,
                        "Score": score,
                        "Risk Level": level,
                        "Recommendation": risk["recommendation"]
                    })

                except (KeyError, TypeError, ValueError):
                    continue

            
            st.divider()

            st.subheader(
                "2. Risk Assessment Dashboard",
                anchor=False
            )

            if not processed_risks:

                st.warning(
                    "No valid risks were identified. Please try again."
                )

            else:

                high = sum(
                    r["Risk Level"] == "High"
                    for r in processed_risks
                )

                medium = sum(
                    r["Risk Level"] == "Medium"
                    for r in processed_risks
                )

                low = sum(
                    r["Risk Level"] == "Low"
                    for r in processed_risks
                )

               
                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "Total Risks",
                    len(processed_risks),
                    icon=":material/assessment:"
                )

                col2.metric(
                    "High Risks",
                    high,
                    icon=":material/error:"
                )

                col3.metric(
                    "Medium Risks",
                    medium,
                    icon=":material/warning:"
                )

                col4.metric(
                    "Low Risks",
                    low,
                    icon=":material/check_circle:"
                )

                st.divider()

               
                st.subheader("Identified Risks")

                risk_icons = {
                    "High": ":material/error:",
                    "Medium": ":material/warning:",
                    "Low": ":material/check_circle:"
                }

                for index, risk in enumerate(
                    processed_risks,
                    start=1
                ):

                    icon = risk_icons[risk["Risk Level"]]

                    with st.expander(
                        f"{icon} {index}. {risk['Risk']} "
                        f"({risk['Risk Level']})"
                    ):

                        st.write("**Category:**", risk["Category"])

                        st.write(
                            "**Description:**",
                            risk["Description"]
                        )

                        st.write(
                            "**Likelihood:**",
                            f"{risk['Likelihood']}/5"
                        )

                        st.write(
                            "**Impact:**",
                            f"{risk['Impact']}/5"
                        )

                        st.write(
                            "**Risk Score:**",
                            f"{risk['Score']}/25"
                        )

                        st.write(
                            "**Risk Level:**",
                            risk["Risk Level"]
                        )

                        st.write(
                            "**Recommendation:**",
                            risk["Recommendation"]
                        )

                
                st.divider()

                st.subheader("Risk Register")

                table_data = [
                    {
                        "Risk": r["Risk"],
                        "Category": r["Category"],
                        "Likelihood": r["Likelihood"],
                        "Impact": r["Impact"],
                        "Score": r["Score"],
                        "Risk Level": r["Risk Level"]
                    }
                    for r in processed_risks
                ]

                st.dataframe(
                    table_data,
                    use_container_width=True,
                    hide_index=True
                )

                st.info(
                    "This is a preliminary AI-generated assessment. "
                    "Risk scores are based on estimated likelihood "
                    "and impact. Human review is required."
                )

        except Exception as e:

            st.error(
                "Risk analysis failed. Please try again."
            )

            st.caption(str(e))
