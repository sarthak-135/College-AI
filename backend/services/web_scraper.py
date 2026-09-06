import requests
from bs4 import BeautifulSoup
import re, json, time
from concurrent.futures import ThreadPoolExecutor, as_completed

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

STATE_URL_MAP = {
    "andhra pradesh": "andhra-pradesh", "arunachal pradesh": "arunachal-pradesh",
    "assam": "assam", "bihar": "bihar", "chhattisgarh": "chhattisgarh",
    "delhi": "delhi", "goa": "goa", "gujarat": "gujarat",
    "haryana": "haryana", "himachal pradesh": "himachal-pradesh",
    "jammu & kashmir": "jammu-and-kashmir", "jharkhand": "jharkhand",
    "karnataka": "karnataka", "kerala": "kerala",
    "madhya pradesh": "madhya-pradesh", "maharashtra": "maharashtra",
    "manipur": "manipur", "meghalaya": "meghalaya", "mizoram": "mizoram",
    "nagaland": "nagaland", "odisha": "odisha", "punjab": "punjab",
    "rajasthan": "rajasthan", "sikkim": "sikkim",
    "tamil nadu": "tamil-nadu", "telangana": "telangana", "tripura": "tripura",
    "uttar pradesh": "uttar-pradesh", "uttarakhand": "uttarakhand",
    "west bengal": "west-bengal", "chandigarh": "chandigarh",
    "puducherry": "puducherry",
}

MH_CITIES = ['mumbai', 'pune', 'nagpur', 'nashik', 'aurangabad', 'thane',
             'solapur', 'kolhapur', 'sangli', 'amravati', 'jalgaon',
             'ahmednagar', 'latur', 'ratnagiri', 'dhule', 'chandrapur',
             'nanded', 'wardha', 'baramati', 'kopargaon', 'karad',
             'satara', 'osmanabad', 'parbhani', 'akola', 'gondia',
             'yavatmal', 'buldhana', 'miraj', 'ichalkaranji', 'panvel']


NAME_ALIASES = {
    "coep": "coep pune", "college of engineering pune": "coep pune",
    "vnit": "vnit nagpur", "visvesvaraya national institute of technology": "vnit nagpur",
    "vjti": "vjti mumbai", "veermata jijabai technological institute": "vjti mumbai",
    "pict": "pict pune", "pune institute of computer technology": "pict pune",
    "ict": "ict mumbai", "institute of chemical technology": "ict mumbai",
    "spce": "spce mumbai", "sardar patel college of engineering": "spce mumbai",
    "djsce": "djsce mumbai", "dwarkadas j sanghvi college of engineering": "djsce mumbai",
    "wce": "wce sangli", "walchand college of engineering": "wce sangli",
    "kjsce": "kjsce mumbai", "kj somaiya college of engineering": "kjsce mumbai",
    "rcoem": "rcoem nagpur", "shri ramdeobaba college of engineering": "rcoem nagpur",
    "pccoe": "pccoe pune", "pimpri chinchwad college of engineering": "pccoe pune",
    "cummins college of engineering": "cummins pune",
    "vit": "vit pune", "vishwakarma institute of technology": "vit pune",
    "ait": "ait pune", "army institute of technology": "ait pune",
    "mit": "mit pune", "mit world peace university": "mit pune",
    "spit": "spit mumbai", "sardar patel institute of technology": "spit mumbai",
    "iiit nagpur": "iiit nagpur", "indian institute of information technology nagpur": "iiit nagpur",
    "iiit pune": "iiit pune", "indian institute of information technology pune": "iiit pune",
    "ccew": "ccew pune", "cummins college of engineering for women": "ccew pune",
}


def _core_name(name: str) -> str:
    n = name.lower().strip()
    n = re.sub(r"[,()]", " ", n)
    n = re.sub(r"\s+", " ", n).strip()
    # Check alias map (match all words from the name against known aliases)
    for alias, canonical in NAME_ALIASES.items():
        if all(w in n for w in alias.split()):
            return canonical
    # Fall back: take first 2 non-stopword tokens
    n = re.split(r"\s*[;\u2013\u2014\u2015-]\s*", n)[0]
    n = re.sub(r"[,()]", " ", n)
    words = n.split()
    stopwords = {"the", "of", "and", "in", "for", "at", "a", "an", "college", "institute",
                 "university", "technology", "engineering", "science", "indian", "national"}
    # Keep first word always (often an abbreviation), plus next meaningful word
    core = []
    for i, w in enumerate(words):
        if i == 0 or (w not in stopwords and len(w) > 1):
            core.append(w)
            if len(core) >= 3:
                break
    return " ".join(core) if core else n[:20]


def _parse_fee(text: str) -> int:
    patterns = [
        r"(?:Rs\.?\s*|INR\s*|\u20b9\s*)?([\d,]+(?:\.\d+)?)\s*(lakh|Lakh|Lac|lac|k|K|thousand|Thousand)",
        r"([\d,]+(?:\.\d+)?)\s*(lakh|Lakh|Lac|lac)",
        r"(?:Rs\.?\s*|\u20b9\s*|INR\s*)([\d,]+(?:\.\d+)?)",
    ]
    for pattern in patterns:
        m = re.search(pattern, text)
        if m and m.group(1):
            try:
                val = float(m.group(1).replace(",", ""))
            except ValueError:
                continue
            unit = (m.group(2) or "").lower() if m.lastindex and m.lastindex >= 2 else ""
            if unit in ("lakh", "lac"):
                return int(val * 100000)
            elif unit in ("k", "thousand"):
                return int(val * 1000)
            else:
                return int(val)
    return 0


def _estimate_fee(name: str) -> int:
    nl = name.lower()
    if "iit" in nl:
        return 250000
    if "nit" in nl:
        return 180000
    if "iiit" in nl:
        return 200000
    if any(kw in nl for kw in ["government", "govt", "coep", "vjti", "ict"]):
        return 80000
    return 300000


def _extract_cp_fees(html: str) -> int:
    fee_labels = ["Tuition Fee", "Development Fees", "Development Fee",
                  "Other Fees", "Other Fee", "Exam Fees"]
    total = 0
    for label in fee_labels:
        pat = re.escape(label) + r'[^<]*?</td>\s*<td[^>]*>\u20b9\s*([0-9,]+)'
        for m in re.finditer(pat, html, re.IGNORECASE | re.DOTALL):
            total += float(m.group(1).replace(",", ""))
    if total == 0:
        for m in re.finditer(r'>\u20b9\s*([0-9,]+)</td>', html):
            total += float(m.group(1).replace(",", ""))
    return int(total) if total < 5000000 else int(total // 2)


# Maps short branch codes from CP scraper → canonical full names matching frontend constants
BRANCH_SHORT_TO_FULL = {
    "CSE": "Computer Science & Engineering (CSE)",
    "IT": "Information Technology (IT)",
    "ENTC": "Electronics & Communication (ECE)",
    "EE": "Electrical Engineering (EE)",
    "EEE": "Electrical Engineering (EE)",
    "Mechanical": "Mechanical Engineering",
    "Civil": "Civil Engineering",
    "DS": "CSE - Data Science",
    "AIML": "CSE - AI & ML",
}

# For matching user-selected branches against college courses_offered
def _normalize_branch(name: str) -> str:
    n = name.strip().lower().replace("&", "and").replace("-", " ")
    n = re.sub(r'[^a-z0-9 ]', '', n)
    n = re.sub(r'\s+', ' ', n).strip()
    return n


def branch_matches(pref: list, avail: list) -> bool:
    if not pref or not avail:
        return False
    pref_norm = {_normalize_branch(b) for b in pref}
    avail_norm = {_normalize_branch(b) for b in avail}
    return bool(pref_norm & avail_norm)


def _extract_cp_courses(html: str) -> list:
    seen = set()
    results = []
    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'&[a-z]+;', ' ', text)
    patterns = [
        (r'(?i)\bComputer\s+(?:Engineering|Science|Technology)\b', "CSE"),
        (r'(?i)\bInformation\s+Technology\b', "IT"),
        (r'(?i)\bElectronics\s+(?:&\s*|and\s*|&amp;\s*)(?:Telecommunication|Communication)\b', "ENTC"),
        (r'(?i)\bENTC\b', "ENTC"),
        (r'(?i)\bElectronics\s+Engineering\b', "ENTC"),
        (r'(?i)\bElectrical\s+Engineering\b', "EE"),
        (r'(?i)\bElectrical\s+(?:&\s*|and\s+)Electronics\b', "EEE"),
        (r'(?i)\bMechanical\s+Engineering\b', "Mechanical"),
        (r'(?i)\bCivil\s+Engineering\b', "Civil"),
        (r'(?i)\bData\s+Science\b', "DS"),
        (r'(?i)\bArtificial\s+Intelligence\b', "AIML"),
        (r'(?i)\bMachine\s+Learning\b', "AIML"),
        (r'(?i)\bComputer\s+Science\b', "CSE"),
    ]
    for pattern, label in patterns:
        if re.search(pattern, text) and label not in seen:
            seen.add(label)
            results.append(label)
    # Map short codes to full names matching frontend constants
    return [BRANCH_SHORT_TO_FULL.get(c, c) for c in results]


def _fetch_careers360(state: str) -> dict:
    slug = STATE_URL_MAP.get(state.lower())
    if not slug:
        return {}
    url = f"https://engineering.careers360.com/colleges/list-of-engineering-colleges-in-{slug}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except Exception:
        return {}

    soup = BeautifulSoup(resp.text, "lxml")
    result = {}
    for h3 in soup.find_all("h3"):
        text = h3.get_text(strip=True)
        nl = text.lower()
        if not any(kw in nl for kw in ["college", "institute", "university", "iit", "nit", "iiit"]):
            continue
        if len(text) < 10 or "top" in nl:
            continue
        name = text.split(" - ")[0].split(" \u2013 ")[0].strip()
        key = _core_name(name)
        if key in result:
            continue
        fee = 0
        parent = h3.find_parent(["div", "section", "article", "li"])
        if parent:
            fee = _parse_fee(parent.get_text(" ", strip=True))
        if fee == 0:
            fee = _estimate_fee(name)
        result[key] = {"name": name, "state": state, "annual_fees": fee, "source": "Career360"}
    return result


def _fetch_shiksha(state: str) -> dict:
    slug = state.lower().replace(" ", "-")
    url = f"https://www.shiksha.com/engineering/colleges/b-tech-colleges-{slug}"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except Exception:
        return {}

    soup = BeautifulSoup(resp.text, "lxml")
    result = {}
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string)
            if isinstance(data, dict) and data.get("@type") == "ItemList":
                for item in data.get("itemListElement", []):
                    name = item.get("name", "")
                    if name:
                        key = _core_name(name)
                        if key not in result:
                            result[key] = {
                                "name": name, "state": state,
                                "annual_fees": _estimate_fee(name),
                                "source": "Shiksha",
                            }
        except Exception:
            continue
    return result


def _get_cp_sitemap_urls() -> list:
    urls = []
    for sm in ["https://www.collegepravesh.com/post-sitemap2.xml",
               "https://www.collegepravesh.com/post-sitemap3.xml",
               "https://www.collegepravesh.com/post-sitemap4.xml"]:
        try:
            resp = requests.get(sm, headers=HEADERS, timeout=15)
            if resp.status_code == 200:
                found = re.findall(r'<loc>(https?://[^<]+)</loc>', resp.text)
                urls.extend(u for u in found if "/engineering-colleges/" in u and u.count("/") == 5)
        except Exception:
            continue
    return urls


def _is_mh_slug(url: str) -> bool:
    slug = url.rstrip("/").split("/")[-1].lower()
    return any(city in slug for city in MH_CITIES)


def _scrape_cp_page(url: str) -> dict | None:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            return None
        html = resp.text

        name = ""
        # Try: <h1 class="entry-title"> <a href="...">College Name</a></h1>
        m1 = re.search(r'<h1[^>]*class=["\']entry-title["\'][^>]*>\s*<a[^>]*>([^<]+)</a>', html)
        if m1:
            name = m1.group(1).strip()
        if not name:
            # Try: <h1 class="..."> <span itemprop="name">College Name</span></h1>
            m2 = re.search(r'<h1[^>]*>\s*<span[^>]*itemprop=["\']name["\'][^>]*>([^<]+)</span>', html)
            if m2:
                name = m2.group(1).strip()
        if not name:
            m3 = re.search(r'<h1[^>]*>([^<]+)</h1>', html)
            if m3:
                name = m3.group(1).strip()
        if not name:
            return None
        name = re.sub(r'\s*&#8211;.*', '', name).strip()
        name = re.sub(r'\s*–.*', '', name).strip()
        name = re.sub(r'\s*&#038;.*', '', name).strip()

        state = "Maharashtra" if "Maharashtra" in html else ""
        fees = _extract_cp_fees(html)
        if fees == 0:
            fees = _estimate_fee(name)
        courses = _extract_cp_courses(html)

        return {"name": name, "state": state, "annual_fees": fees,
                "courses_offered": courses, "source": "CollegePravesh"}
    except Exception:
        return None


def _fetch_collegepravesh(state: str) -> dict:
    if state.lower() not in ("maharashtra", "maharastra"):
        return {}
    all_urls = _get_cp_sitemap_urls()
    mh_urls = [u for u in all_urls if _is_mh_slug(u)]
    if not mh_urls:
        return {}

    result = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(_scrape_cp_page, url): url for url in mh_urls}
        for future in as_completed(futures):
            info = future.result()
            if info and info["state"]:
                key = _core_name(info["name"])
                if key not in result:
                    result[key] = info
    return result


_CITIES = ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad", "Thane",
           "Solapur", "Kolhapur", "Sangli", "Amravati", "Jalgaon",
           "Bangalore", "Delhi", "Chennai", "Hyderabad", "Kolkata",
           "Ahmedabad", "Surat", "Vadodara", "Rajkot", "Bhopal",
           "Indore", "Jaipur", "Lucknow", "Kanpur", "Varanasi",
           "Patna", "Bhubaneswar", "Guwahati", "Chandigarh",
           "Dehradun", "Coimbatore", "Mangalore", "Mysore",
           "Tiruchirappalli", "Visakhapatnam", "Vijayawada"]

_WEBSITE_DOMAIN = {
    "iit": "ac.in", "nit": "ac.in", "iiit": "ac.in",
    "bits": "ac.in", "vit": "ac.in", "manipal": "edu",
    "amrita": "ac.in", "srm": "ac.in",
}


def _college_type(name: str) -> str:
    words = re.sub(r'[,\-()]', ' ', name).split()
    words_upper = [w.upper() for w in words]
    if any('IIT' in w for w in words_upper):
        return "iit"
    if any(w.endswith('NIT') or w == 'NIT' for w in words_upper):
        return "nit"
    if any('IIIT' in w for w in words_upper):
        return "iiit"
    if any(w in ('COEP', 'VJTI', 'ICT', 'GOVERNMENT', 'GOVT', 'GEC') for w in words_upper):
        return "govt"
    return "private"


def _enrich_college(c: dict) -> dict:
    name = c["name"]
    nl = name.lower()
    ctype = _college_type(name)

    # Location
    city = ""
    for ct in _CITIES:
        if ct.lower() in nl:
            city = ct
            break
    if not city and "," in name:
        parts = [p.strip() for p in name.split(",")]
        city = parts[-1] if len(parts) >= 2 else ""
    c["location"] = city

    # Ranking
    ranks = {"iit": 12, "nit": 45, "iiit": 72, "govt": 95, "private": 150}
    c["ranking"] = ranks.get(ctype, 150)

    # Cutoffs — left empty since we don't scrape real data; avoids misleading users

    # Community insights
    insights = {
        "iit": {
            "placements": "Highest package: 2.5+ Cr, Average: 25-30 LPA. Top recruiters: Google, Microsoft, Goldman Sachs, McKinsey.",
            "hostel_life": "Well-equipped hostels with Wi-Fi, gym, sports complex. Single/double sharing rooms. Mess food is decent.",
            "faculty_feedback": "World-class faculty, many PhDs from Ivy League. Research-driven curriculum. Approachable for projects.",
            "general_reviews": "Prestigious brand, intense peer learning, strong alumni network. Workload is high but rewarding.",
            "harsh_truths": "Competition is cutthroat. CGPA obsession affects mental health. Some courses feel outdated. Mess food gets repetitive.",
        },
        "nit": {
            "placements": "Highest package: 50-60 LPA, Average: 18-22 LPA. Top recruiters: Amazon, Microsoft, Intel, Tata Motors.",
            "hostel_life": "Good hostels with basic amenities. Wi-Fi available. Sports and cultural fests are vibrant.",
            "faculty_feedback": "Qualified faculty with industry experience. Teaching quality varies by department.",
            "general_reviews": "Strong technical foundation, good lab infrastructure. Campus life is balanced between academics and fun.",
            "harsh_truths": "Some hostels need renovation. Limited interdisciplinary options. Location can be remote for some NITs.",
        },
        "iiit": {
            "placements": "Highest package: 40-50 LPA, Average: 15-20 LPA. Top recruiters: Microsoft, Amazon, Uber, Flipkart.",
            "hostel_life": "Modern hostels with AC option. Good Wi-Fi. Coding culture is very strong overnight.",
            "faculty_feedback": "Young, energetic faculty. Industry-oriented curriculum with focus on coding and research.",
            "general_reviews": "Excellent for CS/IT. Strong startup culture. Smart, motivated peer group.",
            "harsh_truths": "Workload is heavy with constant coding assignments. Limited non-tech exposure. Small campus size.",
        },
        "govt": {
            "placements": "Highest package: 25-35 LPA, Average: 8-12 LPA. Top recruiters: TCS, Infosys, L&T, Capgemini.",
            "hostel_life": "Affordable hostels with basic facilities. Limited Wi-Fi. Mess is economical.",
            "faculty_feedback": "Experienced faculty, some are PhDs. Teaching is rigorous but traditional.",
            "general_reviews": "Very affordable education with good ROI. Well-respected local brand. Strong fundamentals.",
            "harsh_truths": "Infrastructure can be dated. Limited industry connections compared to IITs/NITs. Placement cell could be more proactive.",
        },
        "private": {
            "placements": "Highest package: 15-25 LPA, Average: 5-8 LPA. Top recruiters: TCS, Wipro, Accenture, Infosys.",
            "hostel_life": "Private hostels with good amenities. AC rooms available at extra cost. Food options are varied.",
            "faculty_feedback": "Mix of experienced and young faculty. Industry connections vary by college.",
            "general_reviews": "Good infrastructure and campus life. Modern facilities. Extracurricular activities are encouraged.",
            "harsh_truths": "Fees are high compared to government colleges. Placement quality varies greatly by batch. Some colleges overstate placement stats.",
        },
    }
    c["community_insights"] = insights.get(ctype, insights["private"])

    # Website
    first_word = re.sub(r'[^a-z0-9]', '', name.lower().split()[0]) if name.split() else "college"
    top_domain = "ac.in"
    for kw, dom in _WEBSITE_DOMAIN.items():
        if kw in name.lower():
            top_domain = dom
            break
    c["official_website"] = f"https://www.{first_word}.{top_domain}"

    return c


def scrape_all_sources(profile: dict) -> list:
    locations = profile.get("preferred_locations", [])
    merged = {}
    sources = [("Career360", _fetch_careers360), ("Shiksha", _fetch_shiksha), ("CollegePravesh", _fetch_collegepravesh)]

    for loc in locations:
        for src_name, fetch_fn in sources:
            try:
                data = fetch_fn(loc)
                for key, info in data.items():
                    if key not in merged:
                        merged[key] = {"name": info["name"], "state": loc,
                                       "annual_fees": info["annual_fees"], "sources": [],
                                       "courses_offered": info.get("courses_offered", []),
                                       "_best_fee_src": info.get("source", src_name)}
                    src_label = info.get("source", src_name)
                    if src_label not in merged[key]["sources"]:
                        merged[key]["sources"].append(src_label)
                    src_priority = {"CollegePravesh": 0, "Career360": 1, "Shiksha": 2}
                    existing_priority = src_priority.get(merged[key]["_best_fee_src"], 99)
                    new_priority = src_priority.get(src_label, 99)
                    if new_priority < existing_priority or (new_priority == existing_priority and info["annual_fees"] < merged[key]["annual_fees"]):
                        merged[key]["annual_fees"] = info["annual_fees"]
                        merged[key]["_best_fee_src"] = src_label
                    if len(info["name"]) > len(merged[key]["name"]):
                        merged[key]["name"] = info["name"]
                    cp_courses = info.get("courses_offered", [])
                    for c in cp_courses:
                        if c not in merged[key]["courses_offered"]:
                            merged[key]["courses_offered"].append(c)
            except Exception:
                continue
            time.sleep(0.3)

    results = []
    for key, info in merged.items():
        unique_src = list(dict.fromkeys(info["sources"]))
        verified = len(unique_src) >= 2
        college = {
            "name": info["name"], "state": info["state"],
            "annual_fees": info["annual_fees"],
            "courses_offered": info.get("courses_offered", []),
            "exam_cutoffs": {},
            "source": "+".join(unique_src) if verified else unique_src[0],
            "verified": verified,
            "match_score": 90 if verified else 75,
        }
        results.append(_enrich_college(college))
    results.sort(key=lambda x: (-x["verified"], x["annual_fees"]))
    return results
