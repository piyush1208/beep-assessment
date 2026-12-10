from jobfeed.feed import load, dedupe, search, fresher_feed, is_fresher, clean_url


def make_job(job_id, title="Data Analyst", city="Pune", experience="Fresher", posted_on="2026-11-01"):
    return {"id": job_id, "title": title, "company": "Acme", "city": city,
            "experience": experience, "posted_on": posted_on, "url": f"https://x/{job_id}"}


JOBS = [
    make_job("1", city="bangalore", posted_on="2026-11-01"),
    make_job("2", city="Bengaluru", posted_on="2026-11-05", title="Sales Intern"),
    make_job("3", city="Pune", posted_on="2026-11-09"),
    make_job("4", city="Bengaluru", posted_on="2026-11-03", experience="3-5 years"),
]


def ids(jobs):
    return [job["id"] for job in jobs]


def test_dedupe_keeps_different_posts_with_same_title():
    senior = make_job("1", experience="5+ years")
    fresher = make_job("2", experience="Fresher")
    assert ids(fresher_feed([senior, fresher])) == ["2"]


def test_dedupe_works_without_url():
    first = {"company": "Acme", "title": "Data Analyst", "city": "Pune"}
    second = {"company": "ACME", "title": "data analyst", "city": "pune"}
    assert len(dedupe([first, second])) == 1


def test_clean_url_ignores_param_order_and_keeps_real_params():
    assert clean_url("https://x/1?a=1&b=2") == clean_url("https://x/1?b=2&a=1")
    assert clean_url("https://x/1?ref=7") != clean_url("https://x/1")
    assert clean_url("https://x/1?a=") != clean_url("https://x/1")


def test_search_returns_freshers_newest_first():
    assert ids(search(JOBS)) == ["3", "2", "1"]


def test_search_city_ignores_case_and_alias():
    assert ids(search(JOBS, city="BANGALORE")) == ["2", "1"]


def test_search_role_trims_and_ignores_case():
    assert ids(search(JOBS, city="bengaluru", role_contains="  analyst ")) == ["1"]


def test_search_can_include_non_freshers():
    assert ids(search(JOBS, city="Bengaluru", fresher_only=False)) == ["2", "4", "1"]


def test_search_blank_filters_mean_no_filter():
    assert search(JOBS, city="", role_contains=" ") == search(JOBS)


def test_real_data_feed_has_only_unique_freshers():
    feed = fresher_feed(load())
    links = [clean_url(job["url"]) for job in feed]
    assert len(links) == len(set(links))
    assert all(is_fresher(job) for job in feed)
