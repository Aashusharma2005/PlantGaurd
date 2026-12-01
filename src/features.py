
import streamlit as st
from datetime import date
from src.storage import add_record


# ==========================================
# WEATHER PANEL
# ==========================================

def weather_panel():

    st.subheader("🌦️ Weather Information")

    st.caption(
        "Enter your city to check current weather information."
    )

    city = st.text_input(
        "Enter city name",
        placeholder="Example: Delhi",
        key="weather_city"
    )

    if st.button("Get Weather", key="get_weather"):

        if not city.strip():
            st.warning("Please enter a city name.")
            return

        try:
            import requests

            # Find city coordinates
            geo_url = "https://geocoding-api.open-meteo.com/v1/search"

            geo_response = requests.get(
                geo_url,
                params={
                    "name": city,
                    "count": 1,
                    "language": "en",
                    "format": "json"
                },
                timeout=15
            )

            geo_response.raise_for_status()

            geo_data = geo_response.json()

            results = geo_data.get("results", [])

            if not results:
                st.error("City not found. Check the spelling.")
                return

            place = results[0]

            latitude = place["latitude"]
            longitude = place["longitude"]

            # Fetch current weather
            weather_url = "https://api.open-meteo.com/v1/forecast"

            weather_response = requests.get(
                weather_url,
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": (
                        "temperature_2m,"
                        "relative_humidity_2m,"
                        "precipitation,"
                        "wind_speed_10m,"
                        "weather_code"
                    ),
                    "timezone": "auto"
                },
                timeout=15
            )

            weather_response.raise_for_status()

            weather_data = weather_response.json()
            current = weather_data.get("current", {})

            st.session_state["plantguard_weather"] = {
                "city": place.get("name", city),
                "country": place.get("country", ""),
                "temperature": current.get("temperature_2m"),
                "humidity": current.get("relative_humidity_2m"),
                "rain": current.get("precipitation"),
                "wind": current.get("wind_speed_10m"),
                "weather_code": current.get("weather_code"),
                "time": current.get("time")
            }

        except Exception as e:
            st.error(f"Weather information unavailable: {e}")

    weather = st.session_state.get("plantguard_weather")

    if weather:

        st.divider()

        st.markdown(
            f"### 📍 {weather['city']}, {weather['country']}"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Temperature",
            f"{weather['temperature']} °C"
            if weather["temperature"] is not None else "N/A"
        )

        c2.metric(
            "Humidity",
            f"{weather['humidity']}%"
            if weather["humidity"] is not None else "N/A"
        )

        c3.metric(
            "Rainfall",
            f"{weather['rain']} mm"
            if weather["rain"] is not None else "N/A"
        )

        c4.metric(
            "Wind speed",
            f"{weather['wind']} km/h"
            if weather["wind"] is not None else "N/A"
        )

        st.caption(
            f"Observation time: {weather['time']} "
            "(local time at selected location)"
        )


# ==========================================
# CROP RISK ALERTS
# ==========================================

def risk_alerts(db):

    st.subheader("⚠️ Crop Risk Alerts")

    weather = st.session_state.get("plantguard_weather")

    if not weather:

        st.info(
            "Check the weather first to view weather-related "
            "crop risk guidance."
        )

        st.write(
            "- Inspect leaves regularly."
        )

        st.write(
            "- Avoid unnecessary overhead irrigation."
        )

        st.write(
            "- Monitor unusual spots, yellowing and wilting."
        )

        return

    humidity = weather.get("humidity")
    rain = weather.get("rain")
    temperature = weather.get("temperature")

    alerts = []

    if humidity is not None and humidity >= 85:

        alerts.append(
            (
                "High humidity",
                "High humidity can favour some fungal diseases. "
                "Inspect leaves and improve airflow where possible."
            )
        )

    if rain is not None and rain > 0:

        alerts.append(
            (
                "Rainfall recorded",
                "Check for waterlogging and avoid unnecessary irrigation."
            )
        )

    if temperature is not None and temperature >= 35:

        alerts.append(
            (
                "High temperature",
                "Monitor plants for heat stress and maintain "
                "appropriate irrigation."
            )
        )

    if temperature is not None and temperature <= 5:

        alerts.append(
            (
                "Low temperature",
                "Check for cold stress and protect sensitive crops "
                "according to local agricultural guidance."
            )
        )

    if alerts:

        for title, message in alerts:

            st.warning(f"**{title}:** {message}")

    else:

        st.success(
            "No alert was triggered by these basic weather thresholds."
        )

    st.caption(
        "These are general screening alerts, not disease predictions. "
        "Actual crop risk depends on crop, growth stage and local conditions."
    )


# ==========================================
# FARMER ASSISTANT
# ==========================================

def farmer_assistant():

    st.subheader("💬 PlantGuard Farmer Assistant")

    st.write(
        "Ask basic questions about plant health, symptoms "
        "and crop care."
    )

    question = st.text_area(
        "Your question",
        placeholder=(
            "Example: Tomato leaves are turning yellow. "
            "What should I check?"
        ),
        key="farmer_question"
    )

    if st.button("Get Guidance", type="primary"):

        if not question.strip():

            st.warning("Please enter your question.")

        else:

            q = question.lower()

            if any(
                word in q
                for word in ["yellow", "yellowing"]
            ):

                answer = (
                    "Yellow leaves can be caused by nutrient "
                    "deficiency, overwatering, underwatering, "
                    "root problems or disease. Check soil moisture, "
                    "older and younger leaves, and the spread of symptoms."
                )

            elif any(
                word in q
                for word in ["spots", "spot", "blight"]
            ):

                answer = (
                    "Leaf spots may have fungal, bacterial, "
                    "environmental or other causes. Photograph both "
                    "sides of the leaf and inspect nearby plants. "
                    "Avoid applying chemicals before confirming the cause."
                )

            elif any(
                word in q
                for word in ["wilting", "wilt"]
            ):

                answer = (
                    "Wilting may result from water stress, root damage, "
                    "high temperature or disease. Check soil moisture "
                    "and inspect stems and roots if possible."
                )

            elif any(
                word in q
                for word in ["water", "irrigation"]
            ):

                answer = (
                    "Irrigation depends on crop type, soil, weather "
                    "and growth stage. Check soil moisture before "
                    "watering and avoid waterlogging."
                )

            elif any(
                word in q
                for word in ["fertilizer", "nutrient", "manure"]
            ):

                answer = (
                    "Fertilizer requirements depend on the crop "
                    "and soil nutrient status. A soil test and "
                    "local agricultural recommendation are best "
                    "before choosing fertilizer."
                )

            else:

                answer = (
                    "I need more information to guide you. "
                    "Share the crop name, plant age, visible symptoms, "
                    "when the symptoms started and a clear leaf photo. "
                    "For a reliable diagnosis, consult a local "
                    "agricultural expert."
                )

            st.session_state["farmer_answer"] = answer

    if st.session_state.get("farmer_answer"):

        st.success("PlantGuard Guidance")

        st.write(
            st.session_state["farmer_answer"]
        )

        st.caption(
            "This is general guidance, not a confirmed diagnosis."
        )


# ==========================================
# LOCAL AGRICULTURAL ADVISORY
# ==========================================

def advisory_panel(db):

    st.subheader("📍 Local Agricultural Advisory")

    st.write(
        "Save crop observations and questions for local "
        "agricultural guidance."
    )

    with st.form("local_advisory_form"):

        farmer_name = st.text_input(
            "Farmer name"
        )

        location = st.text_input(
            "Village / District"
        )

        crop = st.text_input(
            "Crop name"
        )

        issue = st.selectbox(
            "Main issue",
            [
                "Leaf disease",
                "Yellowing",
                "Pest attack",
                "Wilting",
                "Growth problem",
                "Irrigation",
                "Nutrient deficiency",
                "Other"
            ]
        )

        description = st.text_area(
            "Describe the problem"
        )

        submit = st.form_submit_button(
            "Save Advisory Request",
            type="primary"
        )

    if submit:

        if not location.strip() or not crop.strip():

            st.error(
                "Location and crop name are required."
            )

        elif not description.strip():

            st.error(
                "Please describe the problem."
            )

        else:

            add_record(
                "advisories",
                {
                    "farmer_name": farmer_name.strip(),
                    "location": location.strip(),
                    "crop": crop.strip(),
                    "issue": issue,
                    "description": description.strip(),
                    "date": str(date.today()),
                    "status": "Submitted"
                }
            )

            st.success(
                "Advisory request saved successfully."
            )

    st.divider()

    st.markdown("#### Previous advisory requests")

    advisories = db.get("advisories", [])

    if advisories:

        for item in reversed(advisories):

            with st.expander(
                f'{item.get("crop", "Crop")} · '
                f'{item.get("date", "Date unavailable")}'
            ):

                st.write(
                    "**Location:**",
                    item.get("location", "Not provided")
                )

                st.write(
                    "**Issue:**",
                    item.get("issue", "Not specified")
                )

                st.write(
                    "**Description:**",
                    item.get("description", "")
                )

                st.caption(
                    f'Status: {item.get("status", "Submitted")}'
                )

    else:

        st.info("No advisory requests saved yet.")


# ==========================================
# EXPERT SUPPORT
# ==========================================

def expert_support():

    st.subheader("👨‍🌾 Agricultural Expert Support")

    st.write(
        "Submit your plant problem details so they can be "
        "shared with an agricultural expert."
    )

    with st.form("expert_support_form"):

        name = st.text_input(
            "Your name"
        )

        contact = st.text_input(
            "Contact number"
        )

        location = st.text_input(
            "Your location"
        )

        crop = st.text_input(
            "Crop name"
        )

        problem = st.text_area(
            "Describe your problem"
        )

        submit = st.form_submit_button(
            "Submit Expert Request",
            type="primary"
        )

    if submit:

        if not name.strip() or not contact.strip():

            st.error(
                "Name and contact number are required."
            )

        elif not location.strip() or not crop.strip():

            st.error(
                "Location and crop name are required."
            )

        elif not problem.strip():

            st.error(
                "Please describe your problem."
            )

        else:

            add_record(
                "expert_requests",
                {
                    "name": name.strip(),
                    "contact": contact.strip(),
                    "location": location.strip(),
                    "crop": crop.strip(),
                    "problem": problem.strip(),
                    "date": str(date.today()),
                    "status": "Pending"
                }
            )

            st.success(
                "Your request has been saved in PlantGuard."
            )

            st.info(
                "This version stores the request locally. "
                "It does not automatically send it to an expert."
            )
