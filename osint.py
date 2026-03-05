import streamlit as st
import time
from datetime import datetime
import subprocess
from google import genai
import streamlit as st
from ddgs import DDGS
from dataclasses import dataclass, asdict
import time
import json
import pandas as pd
import requests

st.set_page_config(
    page_title="OSINT App",
    page_icon="",
    layout="wide"
)

st.markdown("""
<style>
body {
    background-color: #0E1117;
}
.main {
    background-color: #0E1117;
}
h1, h2, h3, h4 {
    color: #00C8FF;
}
.stButton>button {
    background-color: #00C8FF;
    color: black;
    border-radius: 8px;
    font-weight: bold;
}
.block-container {
    padding-top: 2rem;
}
.card {
    background-color: #161B22;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0px 0px 10px rgba(0,200,255,0.2);
}
.footer {
    text-align: center;
    padding: 10px;
    color: gray;
    margin-top: 40px;
}
</style>
""", unsafe_allow_html=True)


st.sidebar.title("OSINT")
menu = st.sidebar.radio("Navigation", [
    "Dashboard",
    "Username Search",
    "Email Intelligence",
    "Phone Lookup",
    "IP Scanner",
    "Deep Web Search",
    "Instagram Intelligence",
])

st.sidebar.markdown("---")
st.sidebar.info("Made by Rishabh kr singh")

def aioutput(input):
    client = genai.Client(api_key="")
    response = client.models.generate_content(
    model="gemini-2.5-flash", 
    contents=f"please summarise this result into information format {input}"
    )
    print(response.text)
    
if menu == "Dashboard":

    st.markdown("""
    <style>
    .hero-container {
        text-align: center;
    }

    .hero-title {
        font-size: 48px;
        font-weight: bold;
        background: linear-gradient(90deg, #00C8FF, #00FFAA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 20px;
    }

    .hero-subtitle {
        font-size: 20px;
        color: #AAAAAA;
        max-width: 900px;
        margin: auto;
        line-height: 1.6;
    }

    .feature-box {
        background-color: #161B22;
        padding: 30px;
        border-radius: 15px;
        margin-top: 40px;
        box-shadow: 0px 0px 20px rgba(0,200,255,0.15);
    }

    .typing {
        color: #00FFAA;
        font-family: monospace;
        font-size: 22px;
        margin-top: 30px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hero-container">
         <div class="hero-title">
         OSINT Tool
    </div>

    <div class="hero-subtitle">
        A digital intelligence platform designed to analyze and investigate 
        digital footprints across the internet. 
        <br><br>
        This system automates open-source intelligence gathering 
        through powerful reconnaissance tools integrated into a unified dashboard.
    </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="feature-box">
        <h3 style="color:#00C8FF;">🔍 What This Platform Does</h3>
        <ul style="color:#CCCCCC; font-size:18px; line-height:1.8;">
            <li><b>Username Search</b> — Discover digital footprints across platforms</li>
            <li><b>Email Intelligence</b> — Analyze exposure and reconnaissance data</li>
            <li><b>Phone Lookup</b> — Extract communication-related metadata</li>
            <li><b>IP Intelligence</b> — Perform network-level reconnaissance and geolocation</li>
        </ul>
        <p style="color:#AAAAAA;">
        Built as a cybersecurity research project, this suite demonstrates 
        automated CLI tool integration, real-time output streaming, and 
        structured intelligence analysis inside a modern web interface.
        </p>
    </div>
    """, unsafe_allow_html=True)

# username lookup
elif menu == "Username Search":

    import re
    import subprocess
    st.title("👤 Username Intelligence")

    username = st.text_input("Enter Username")

    if st.button("🔍 Run Username Scan"):

        if username.strip() == "":
            st.warning("Please enter a username")
        else:
            st.subheader("📡 Scanning in Progress...")

            command = ["user-scanner", "-u", username]

            try:
                process = subprocess.Popen(
                    command,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1  
                )

                process.stdin.write("n\n")
                process.stdin.flush()

                registered = []
                available = []
                errors = []

                summary_placeholder = st.empty()
                col1, col2, col3 = st.columns(3)

                reg_box = col1.empty()
                avail_box = col2.empty()
                err_box = col3.empty()

                for line in iter(process.stdout.readline, ''):

                    match = re.search(r"\[(.*?)\]\s+(.*?)\s+\(.*?\):\s+(.*)", line)

                    if match:
                        symbol = match.group(1).strip()
                        site = match.group(2).strip()
                        result = match.group(3).strip()

                        if symbol == "✘":  
                            registered.append(site)

                        elif symbol == "✔": 
                            available.append(site)

                        elif symbol == "!":
                            errors.append(f"{site} → {result}")

                        summary_placeholder.markdown(
                            f"""
                            ### 📊 Live Summary  
                            🟢 Registered (Taken): **{len(registered)}**  
                            🔵 Available: **{len(available)}**  
                            🔴 Errors: **{len(errors)}**
                            """
                        )

                        reg_box.subheader("🟢 Registered (Taken)")
                        reg_box.code("\n".join(registered) if registered else "None")

                        avail_box.subheader("🔵 Available")
                        avail_box.code("\n".join(available) if available else "None")

                        err_box.subheader("🔴 Errors")
                        err_box.code("\n".join(errors) if errors else "None")

                process.wait()

                st.success("Username Scan Completed ✅")
                st.subheader("🧠 AI Intelligence Summary")
                combined_text = f"""
                Registered: {registered}
                Available/Not Registered: {available if 'available' in locals() else not_registered}
                Errors: {errors}
                """
                with st.spinner("Generating AI report..."):
                    ai_summary = aioutput(combined_text)

                st.markdown(ai_summary)

            except Exception as e:
                st.error(f"Error: {e}")
# email lookup
elif menu == "Email Intelligence":

    import re
    import subprocess
    st.title("📧 Email Intelligence")

    email = st.text_input("Enter Email Address")

    if st.button("🔍 Run Email Scan"):

        if email.strip() == "":
            st.warning("Please enter an email")
        else:
            st.subheader("📡 Scanning in Progress...")

            command = ["user-scanner", "-e", email]

            try:
                process = subprocess.Popen(
                    command,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )

                process.stdin.write("n\n")
                process.stdin.flush()

                registered = []
                not_registered = []
                errors = []

                summary_placeholder = st.empty()
                col1, col2, col3 = st.columns(3)

                reg_box = col1.empty()
                notreg_box = col2.empty()
                err_box = col3.empty()

                for line in iter(process.stdout.readline, ''):

                    match = re.search(r"\[(.*?)\]\s+(.*?)\s+\(.*?\):\s+(.*)", line)

                    if match:
                        symbol = match.group(1).strip()
                        site = match.group(2).strip()
                        result = match.group(3).strip()

                        if symbol == "✔":
                            registered.append(site)

                        elif symbol == "✘":
                            not_registered.append(site)

                        elif symbol == "!":
                            errors.append(f"{site} → {result}")

                        summary_placeholder.markdown(
                            f"""
                            ### 📊 Live Summary  
                            🟢 Registered: **{len(registered)}**  
                            🔵 Not Registered: **{len(not_registered)}**  
                            🔴 Errors: **{len(errors)}**
                            """
                        )

                        reg_box.subheader("🟢 Registered")
                        reg_box.code("\n".join(registered) if registered else "None")

                        notreg_box.subheader("🔵 Not Registered")
                        notreg_box.code("\n".join(not_registered) if not_registered else "None")

                        err_box.subheader("🔴 Errors")
                        err_box.code("\n".join(errors) if errors else "None")

                process.wait()

                st.success("Email Scan Completed ✅")

            except Exception as e:
                st.error(f"Error: {e}")
# Phone lookup
elif menu == "Phone Lookup":

    import phonenumbers as pnumb
    from phonenumbers import geocoder, carrier, timezone
    from phonenumbers.phonenumberutil import number_type
    from phonenumbers import PhoneNumberType

    st.title("📱 Phone Intelligence Scanner")
    st.caption("Real-time number validation & telecom metadata")

    phone = st.text_input("Enter Phone Number (with country code)", placeholder="+919876543210")

    def phone_lookup(number):
        parsed = pnumb.parse(number)

        return {
            "international": pnumb.format_number(parsed, pnumb.PhoneNumberFormat.INTERNATIONAL),
            "national": pnumb.format_number(parsed, pnumb.PhoneNumberFormat.NATIONAL),
            "e164": pnumb.format_number(parsed, pnumb.PhoneNumberFormat.E164),
            "valid": pnumb.is_valid_number(parsed),
            "possible": pnumb.is_possible_number(parsed),
            "region": pnumb.region_code_for_number(parsed),
            "location": geocoder.description_for_number(parsed, "en"),
            "carrier": carrier.name_for_number(parsed, "en"),
            "timezones": timezone.time_zones_for_number(parsed),
            "type": number_type(parsed),
            "geographical": pnumb.is_number_geographical(parsed),
            "dialable": pnumb.can_be_internationally_dialled(parsed),
        }

    if st.button("🔍 Run Phone Scan"):

        if not phone.strip():
            st.warning("Please enter phone number")
            st.stop()

        try:
            with st.spinner("Analyzing number..."):
                data = phone_lookup(phone)

            st.success("Scan Completed ✅")
            m1, m2, m3, m4 = st.columns(4)

            m1.metric("Valid", data["valid"])
            m2.metric("Possible", data["possible"])
            m3.metric("Region", data["region"])
            m4.metric("Carrier", data["carrier"] if data["carrier"] else "Unknown")

            st.divider()

            col1, col2 = st.columns([1.2, 0.8])

            with col1:

                with st.expander("📞 Number Formats", expanded=True):
                    st.write("**International Format:**", data["international"])
                    st.write("**National Format:**", data["national"])
                    st.write("**E164 Format:**", data["e164"])

                with st.expander("🌍 Location & Network"):
                    st.write("**Location:**", data["location"])
                    st.write("**Carrier:**", data["carrier"])
                    st.write("**Region Code:**", data["region"])
                    st.write("**Geographical Number:**", data["geographical"])
                    st.write("**International Dialable:**", data["dialable"])

                with st.expander("🕒 Timezone Information"):
                    st.write("**Time Zones:**", ", ".join(data["timezones"]))

            with col2:

                st.subheader("🔗 Quick Actions")

                clean_number = data["e164"].replace("+", "")
                wa_link = f"https://wa.me/{clean_number}"

                st.markdown(f"📲 [Open WhatsApp Chat]({wa_link})")

                st.markdown("---")

                st.info(
                    "⚠️ This tool only provides telecom metadata.\n"
                    "It does NOT access private subscriber data."
                )

        except Exception as e:
            st.error(f"Error: {e}")
# ip lookup
elif menu == "IP Scanner":
    import requests
    import pandas as pd

    st.title("🌐 IP Intelligence Scanner")
    st.caption("Real-time IP geolocation & network intelligence")

    ip = st.text_input("Enter IP Address")

    if st.button("🔍 Run IP Scan"):

        if not ip.strip():
            st.warning("Please enter IP address")
            st.stop()

        try:
            with st.spinner("Scanning IP..."):
                response = requests.get(f"http://ipwho.is/{ip}")
                data = response.json()

            if not data.get("success", True):
                st.error("Invalid IP or API error.")
                st.stop()

            st.success("Scan Completed")

            lat = data.get("latitude")
            lon = data.get("longitude")
            m1, m2, m3, m4 = st.columns(4)

            m1.metric("Country", f"{data.get('country')} {data.get('flag', {}).get('emoji','')}")
            m2.metric("City", data.get("city"))
            m3.metric("ISP", data.get("connection", {}).get("isp"))
            m4.metric("IP Type", data.get("type"))

            st.divider()

            col1, col2 = st.columns([1.3, 0.9])  

            with col1:

                with st.expander("📍 Location Details", expanded=True):
                    st.write("**IP Address:**", ip)
                    st.write("**Region:**", data.get("region"))
                    st.write("**Region Code:**", data.get("region_code"))
                    st.write("**Continent:**", data.get("continent"))
                    st.write("**Latitude:**", lat)
                    st.write("**Longitude:**", lon)
                    st.write("**Postal Code:**", data.get("postal"))
                    st.write("**Capital:**", data.get("capital"))
                    st.write("**Borders:**", data.get("borders"))
                    st.write("**EU Member:**", data.get("is_eu"))
                    st.write("**Calling Code:**", data.get("calling_code"))

                with st.expander("🌐 Network Information"):
                    st.write("**ASN:**", data.get("connection", {}).get("asn"))
                    st.write("**Organization:**", data.get("connection", {}).get("org"))
                    st.write("**ISP:**", data.get("connection", {}).get("isp"))
                    st.write("**Domain:**", data.get("connection", {}).get("domain"))

                with st.expander("🕒 Timezone Information"):
                    st.write("**Timezone ID:**", data.get("timezone", {}).get("id"))
                    st.write("**Abbreviation:**", data.get("timezone", {}).get("abbr"))
                    st.write("**DST Active:**", data.get("timezone", {}).get("is_dst"))
                    st.write("**Offset:**", data.get("timezone", {}).get("offset"))
                    st.write("**UTC:**", data.get("timezone", {}).get("utc"))

                if lat and lon:
                    map_url = f"https://www.google.com/maps/@{lat},{lon},8z"
                    st.markdown(f"📍 [Open in Google Maps]({map_url})")

            with col2:
                st.subheader("🗺 Location Map")

                if lat and lon:
                    map_data = pd.DataFrame({
                        "lat": [lat],
                        "lon": [lon],
                    })

                    st.map(map_data, zoom=5)
                else:
                    st.warning("Location coordinates not available.")

        except Exception as e:
            st.error(f"Error: {e}")

elif menu == "Reports":

    st.title("📁 Intelligence Reports")
    st.write("Generate and download investigation reports.")

    if st.button("📄 Generate Sample Report"):
        with st.spinner("Generating report..."):
            time.sleep(2)

        st.success("Report Ready")

        st.download_button(
            label="⬇ Download PDF Report",
            data=b"Sample PDF content",
            file_name="osint_report.pdf",
            mime="application/pdf"
        )

# Deep web lookup         
elif menu == "Deep Web Search":

    st.title("🕵️ Deep Web Intelligence Search")
    st.markdown("Advanced multi-dork OSINT automation engine.")

    INTER_QUERY_DELAY = 1.5


    PERSON_DORKS = [
        ("General mention", '"{name}"'),
        ("LinkedIn", '"{name}" site:linkedin.com'),
        ("Twitter/X", '"{name}" (site:twitter.com OR site:x.com)'),
        ("Facebook", '"{name}" site:facebook.com'),
        ("Instagram", '"{name}" site:instagram.com'),
        ("GitHub", '"{name}" site:github.com'),
    ]

    USERNAME_DORKS = [
        ("General mention", '"{username}"'),
        ("GitHub", 'site:github.com "{username}"'),
        ("Reddit", 'site:reddit.com "{username}"'),
        ("Twitter/X", '(site:twitter.com OR site:x.com) "{username}"'),
    ]

    MODES = {
        "1": ("General", []),
        "2": ("Person", PERSON_DORKS),
        "3": ("Username", USERNAME_DORKS),
        "4": ("Custom Dork", []),
    }


    mode_key = st.selectbox(
        "Select Mode",
        list(MODES.keys()),
        format_func=lambda x: MODES[x][0]
    )

    mode_name, dorks = MODES[mode_key]

    max_results = st.selectbox(
        "Results Per Query",
        [5, 10, 20, 50],
        index=0
    )

    results = []


    if mode_key == "1":
        query = st.text_input("Enter search query")

    elif mode_key == "4":
        template = st.text_input("Enter dork template")

    else:
        target = st.text_input(f"Enter {mode_name.lower()}")


    if st.button("Start Deep Search"):

        if mode_key == "1" and not query:
            st.warning("Enter query.")
            st.stop()

        if mode_key == "4" and (not template):
            st.warning("Enter template")
            st.stop()

        if mode_key not in ["1", "4"] and not target:
            st.warning("Enter target.")
            st.stop()

        st.info("Scanning... please wait ⏳")

        progress = st.progress(0)
        total_queries = 1 if mode_key in ["1", "4"] else len(dorks)

        with DDGS() as ddgs:

            # GENERAL
            if mode_key == "1":
                raw = ddgs.text(query, max_results=max_results) or []
                for r in raw:
                    if r.get("href"):
                        results.append(r)

            # CUSTOM
            elif mode_key == "4":
                target=""
                final_query = template.format(target=target)
                raw = ddgs.text(final_query, max_results=max_results) or []
                for r in raw:
                    if r.get("href"):
                        results.append(r)

            # PERSON / USERNAME
            else:
                for i, (label, template) in enumerate(dorks):

                    if "{name}" in template:
                        formatted_query = template.format(name=target)
                    elif "{username}" in template:
                        formatted_query = template.format(username=target)
                    else:
                        formatted_query = template.format(target=target)

                    raw = ddgs.text(formatted_query, max_results=max_results) or []

                    for r in raw:
                        if r.get("href"):
                            r["label"] = label
                            results.append(r)

                    progress.progress((i + 1) / total_queries)
                    time.sleep(INTER_QUERY_DELAY)

       

        unique = {}
        for r in results:
            unique[r["href"]] = r

        final_results = list(unique.values())

        

        if not final_results:
            st.error("No results found.")
        else:
            st.success(f"Found {len(final_results)} unique results")

            for res in final_results:
                st.markdown(f"### {res.get('title','No Title')}")
                st.markdown(f"[Visit Link]({res.get('href')})")
                if res.get("body"):
                    st.write(res.get("body")[:200])
                st.divider()

            df = pd.DataFrame(final_results)
            st.download_button(
                "Download JSON",
                df.to_json(orient="records", indent=2),
                file_name="deep_search_results.json"
            )

# instagram lookup
if menu == "Instagram Intelligence":
    import instaloader
    st.markdown("## 📸 Instagram Intelligence Dashboard")
    st.caption("Analyze publicly available Instagram profile metadata")

    username = st.text_input("Enter Instagram Username")

    if st.button("Analyze Profile"):

        if username.strip() == "":
            st.warning("⚠ Please enter a username")
        else:
            with st.spinner("Fetching profile data..."):
                try:
                    loader = instaloader.Instaloader()
                    profile = instaloader.Profile.from_username(loader.context, username)

                    st.success("✔ Profile Data Retrieved Successfully")
                    col1, col2, col3, col4 = st.columns(4)

                    col1.metric("Followers", profile.followers)
                    col2.metric("Following", profile.followees)
                    col3.metric("Posts", profile.mediacount)
                    col4.metric("User ID", profile.userid)

                    st.markdown("---")
                    col_left, col_right = st.columns([1, 2])

                    with col_left:
                        st.image(profile.profile_pic_url, width=220)

                        st.markdown("### 🖼 Profile Picture")
                        st.markdown(f"[Open Full Image in New Tab]({profile.profile_pic_url})")
                        st.code(profile.profile_pic_url, language="text")

                        if profile.is_verified:
                            st.success("✔ Verified Account")

                        if profile.is_private:
                            st.warning("🔒 Private Account")
                        else:
                            st.info("🌍 Public Account")

                    with col_right:
                        st.markdown("### 👤 Profile Information")
                        st.write("**Username:**", profile.username)
                        st.write("**Full Name:**", profile.full_name or "N/A")
                        st.write("**Biography:**", profile.biography or "N/A")
                        st.write("**Business Category:**", profile.business_category_name or "N/A")
                        st.write("**External URL:**", profile.external_url or "N/A")
                        st.write("**Business Account:**", profile.is_business_account)
                        st.write("**Highlight Reels Available:**", profile.has_highlight_reels)

                except Exception as e:
                    st.error(f"Error fetching profile: {str(e)}")
st.markdown("""
<div class="footer">
Developed By Rishabh Kr Singh | 2026
</div>
""", unsafe_allow_html=True)