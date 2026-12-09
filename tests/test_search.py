from jobfeed.feed import search


JOBS = [
    {
        "title": "Data Analyst",
        "company": "Northstar",
        "city": "PUNE",
        "experience": "0-2 yrs",
        "posted_on": "2026-03-01",
    },
    {
        "title": "Senior Analyst",
        "company": "Other Co",
        "city": "Bangalore",
        "experience": "5+ years",
        "posted_on": "2026-03-03",
    },
    {
        "title": "Product Designer",
        "company": "Studio",
        "city": "Pune",
        "experience": None,
        "posted_on": "2026-03-02",
    },
    {
        "title": "Associate Analyst",
        "company": "New Co",
        "city": "Chennai",
        "experience": "1-3 years",
        "posted_on": "2026-03-04",
    },
]


def test_search_matches_city_and_role_case_insensitively():
    results = search(JOBS, city=" pune ", role_contains=" ANALYST ")

    assert [job["title"] for job in results] == ["Data Analyst"]
    assert results[0]["city"] == "Pune"


def test_search_empty_filters_are_ignored_and_results_are_newest_first():
    results = search(JOBS, city=" ", role_contains="")

    assert [job["title"] for job in results] == ["Associate Analyst", "Data Analyst"]


def test_search_can_include_non_fresher_jobs():
    results = search(JOBS, role_contains="analyst", fresher_only=False)

    assert [job["title"] for job in results] == [
        "Associate Analyst",
        "Senior Analyst",
        "Data Analyst",
    ]


def test_search_unknown_city_returns_no_results():
    assert search(JOBS, city="Atlantis") == []


def test_search_handles_missing_and_null_fields():
    jobs = [{"title": None}, {"experience": None}, {}]

    assert search(jobs, fresher_only=False) == [
        {"title": None, "city": ""},
        {"experience": None, "city": ""},
        {"city": ""},
    ]
    assert search(jobs) == []
