import pytest
from datetime import datetime, timezone

# Test that the API returns a list of jobs.
def test_read_jobs(authenticated_client):
    response = authenticated_client.get("/api/v1/jobs/")

    # Check that the request was successful.
    assert response.status_code == 200

    # Check that the response contains a list.
    assert isinstance(response.json(), list)


# Test that the API respects the pagination limit.
def test_read_jobs_with_limit(authenticated_client, sample_job):
    response = authenticated_client.get(
        "/api/v1/jobs/?limit=2"
    )

    # Check that the request was successful.
    assert response.status_code == 200

    # Check that no more than two jobs are returned.
    assert len(response.json()) <= 2


# Test that the API skips the requested number of jobs.
def test_read_jobs_with_skip(authenticated_client):
    # Create three jobs for the test.
    for number in range(3):
        job_data = {
            "title": f"Python Developer {number}",
            "company": "Test Company",
            "description": "Test job description",
            "salary_min": 2000,
            "salary_max": 3000,
            "url": f"https://example.com/jobs/skip-test-{number}",
        }

        response = authenticated_client.post(
            "/api/v1/jobs/",
            json=job_data,
        )

        # Check that the job was created successfully.
        assert response.status_code == 201

    # Request jobs while skipping the first two.
    response = authenticated_client.get(
        "/api/v1/jobs/?skip=2&limit=10"
    )

    # Check that the request was successful.
    assert response.status_code == 200

    # Check that only one job remains.
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Python Developer 0"


# Test that the API returns a specific job by its ID.
def test_read_job(authenticated_client, sample_job):
    response = authenticated_client.get(f"/api/v1/jobs/{sample_job.id}")

    # Check that the request was successful.
    assert response.status_code == 200

    # Convert the JSON response into a Python dictionary.
    job = response.json()

    # Check that the returned job has the expected ID.
    assert job["id"] == sample_job.id

    # Check that the job contains the expected title.
    assert job["title"] == "Test Python Developer"


# Test that the API returns 404 for a job that does not exist.
def test_read_nonexistent_job(authenticated_client):
    response = authenticated_client.get("/api/v1/jobs/999999")

    # Check that the API returns a 404 status code.
    assert response.status_code == 404

    # Check the error message.
    assert response.json()["detail"] == "Job not found"


# Test that the API creates a new job successfully.
def test_create_job(authenticated_client):
    job_data = {
        "title": "Junior Python Backend Developer",
        "company": "Test API Company",
        "description": "A test job created by pytest",
        "salary_min": 1500,
        "salary_max": 2500,
        "url": "https://example.com/jobs/pytest-create-001",
    }

    # Send a POST request with the job data.
    response = authenticated_client.post("/api/v1/jobs/", json=job_data)

    # Check that the API returns 201 Created.
    assert response.status_code == 201

    # Convert the JSON response into a Python dictionary.
    created_job = response.json()

    # Check that the returned job contains the expected data.
    assert created_job["title"] == job_data["title"]
    assert created_job["company"] == job_data["company"]
    assert created_job["salary_min"] == job_data["salary_min"]
    assert created_job["salary_max"] == job_data["salary_max"]
    assert created_job["url"] == job_data["url"]

    # Check that the database generated a job ID.
    assert created_job["id"] is not None


# Test that the API updates an existing job successfully.
def test_update_job(authenticated_client, sample_job):
    update_data = {
        "title": "Updated Python Backend Developer",
        "company": "Updated Test Company",
        "description": "Updated job description",
        "salary_min": 2500,
        "salary_max": 4000,
        "url": "https://example.com/jobs/updated-python-developer",
    }

    # Send a PUT request with the updated job data.
    response = authenticated_client.put(
        f"/api/v1/jobs/{sample_job.id}",
        json=update_data,
    )

    # Check that the API returns 200 OK.
    assert response.status_code == 200

    # Convert the JSON response into a Python dictionary.
    updated_job = response.json()

    # Check that the job contains the updated data.
    assert updated_job["title"] == update_data["title"]
    assert updated_job["company"] == update_data["company"]
    assert updated_job["salary_min"] == update_data["salary_min"]
    assert updated_job["salary_max"] == update_data["salary_max"]
    assert updated_job["url"] == update_data["url"]


# Test that the API deletes an existing job successfully.
def test_delete_job(authenticated_client, sample_job):
    job_id = sample_job.id

    # Send a DELETE request for the test job.
    response = authenticated_client.delete(f"/api/v1/jobs/{job_id}")

    # Check that the API returns 204 No Content.
    assert response.status_code == 204

    # Check that the deleted job is no longer available.
    response = authenticated_client.get(f"/api/v1/jobs/{job_id}")

    # Check that the API returns 404 Not Found.
    assert response.status_code == 404


# Test that the API rejects a job with a duplicate URL.
def test_create_job_with_duplicate_url(authenticated_client, sample_job):
    # Prepare job data using an existing job URL.
    job_data = {
        "title": "Another Python Developer",
        "company": "Another Company",
        "description": "Another test job description",
        "salary_min": 3000,
        "salary_max": 4000,
        "url": sample_job.url,
    }

    # Send a POST request with the duplicate URL.
    response = authenticated_client.post("/api/v1/jobs/", json=job_data)

    # Check that the API returns 409 Conflict.
    assert response.status_code == 409

    # Check that the response contains the expected error message.
    assert response.json()["detail"] == "A job with this URL already exists"


# Test that the API rejects invalid salary values.
def test_create_job_with_invalid_salary(authenticated_client):
    # Prepare job data where the minimum salary exceeds the maximum.
    job_data = {
        "title": "Python Backend Developer",
        "company": "Test Company",
        "description": "A test job description",
        "salary_min": 5000,
        "salary_max": 3000,
        "url": "https://example.com/jobs/invalid-salary-test",
    }

    # Send a POST request with invalid salary values.
    response = authenticated_client.post("/api/v1/jobs/", json=job_data)

    # Check that the API returns 422 Unprocessable Entity.
    assert response.status_code == 422


# Test that the API returns 404 when updating a nonexistent job.
def test_update_nonexistent_job(authenticated_client):
    # Prepare updated job data.
    job_data = {
        "title": "Python Backend Developer",
        "company": "Test Company",
        "description": "Updated test description",
        "salary_min": 3000,
        "salary_max": 5000,
        "url": "https://example.com/jobs/nonexistent-update",
    }

    # Send a PUT request for a nonexistent job.
    response = authenticated_client.put("/api/v1/jobs/999999", json=job_data)

    # Check that the API returns 404 Not Found.
    assert response.status_code == 404


# Test that the API returns 404 when deleting a nonexistent job.
def test_delete_nonexistent_job(authenticated_client):
    # Send a DELETE request for a nonexistent job.
    response = authenticated_client.delete("/api/v1/jobs/999999")

    # Check that the API returns 404 Not Found.
    assert response.status_code == 404

    # Check the error message.
    assert response.json()["detail"] == "Job not found"


# Test that a user cannot access another user's job.
def test_user_cannot_access_another_users_job(
    client,
    sample_job,
    second_user_auth_headers,
):
    # Send a request using the second user's access token.
    response = client.get(
        f"/api/v1/jobs/{sample_job.id}",
        headers=second_user_auth_headers,
    )

    # Check that access to another user's job is denied.
    assert response.status_code == 404
    assert response.json()["detail"] == "Job not found"


# Test that the API finds jobs by title.
def test_search_jobs_by_title(authenticated_client):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Test Company",
        "description": "Python backend job",
        "salary_min": 2000,
        "salary_max": 3500,
        "url": "https://example.com/jobs/search-python",
    }

    # Create a job for the search test.
    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201

    # Search for jobs containing "python" in the title.
    response = authenticated_client.get(
        "/api/v1/jobs/?search=python"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Check that the expected job was found.
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Python Backend Developer"


# Test that the API returns an empty list when no jobs match.
def test_search_jobs_no_matches(authenticated_client, sample_job):
    response = authenticated_client.get(
        "/api/v1/jobs/?search=java"
    )

    # Check that the request was successful.
    assert response.status_code == 200

    # Check that no jobs were found.
    assert response.json() == []


# Test that job search is case-insensitive.
def test_search_jobs_case_insensitive(authenticated_client, sample_job):
    response = authenticated_client.get(
        "/api/v1/jobs/?search=PYTHON"
    )

    # Check that the request was successful.
    assert response.status_code == 200

    jobs = response.json()

    # Check that the job was found regardless of letter case.
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Test Python Developer"


# Test that the API finds jobs by company name.
def test_search_jobs_by_company(authenticated_client):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Google Estonia",
        "description": "Backend developer position",
        "salary_min": 2500,
        "salary_max": 4000,
        "url": "https://example.com/jobs/search-google",
    }

    # Create a job for the search test.
    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201

    # Search for jobs by company name.
    response = authenticated_client.get(
        "/api/v1/jobs/?company=Google"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Check that the expected job was found.
    assert len(jobs) == 1
    assert jobs[0]["company"] == "Google Estonia"


# Test that the API returns an empty list when no company matches.
def test_search_jobs_by_company_no_matches(
    authenticated_client,
    sample_job,
):
    response = authenticated_client.get(
        "/api/v1/jobs/?company=Google"
    )

    # Check that the request was successful.
    assert response.status_code == 200

    # Check that no jobs were found.
    assert response.json() == []


# Test that title and company filters work together.
def test_search_jobs_by_title_and_company(authenticated_client):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Google Estonia",
        "description": "Backend developer position",
        "salary_min": 2500,
        "salary_max": 4000,
        "url": "https://example.com/jobs/search-google-python",
    }

    # Create a job for the search test.
    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201

    # Search by title and company simultaneously.
    response = authenticated_client.get(
        "/api/v1/jobs/?search=Python&company=Google"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Check that exactly one matching job was found.
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Python Backend Developer"
    assert jobs[0]["company"] == "Google Estonia"


# Test that the API finds jobs by location.
def test_search_jobs_by_location(authenticated_client):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Google Estonia",
        "location": "Tallinn, Estonia",
        "description": "Backend developer position",
        "salary_min": 2500,
        "salary_max": 4000,
        "url": "https://example.com/jobs/search-location",
    }

    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201

    response = authenticated_client.get(
        "/api/v1/jobs/?location=Tallinn"
    )

    assert response.status_code == 200

    jobs = response.json()

    assert len(jobs) == 1
    assert jobs[0]["location"] == "Tallinn, Estonia"


# Test that jobs matching the desired salary range are returned.
def test_search_jobs_by_salary_range(authenticated_client):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Salary Test Company",
        "description": "Backend developer position",
        "salary_min": 4000,
        "salary_max": 6000,
        "url": "https://example.com/jobs/salary-range-test",
    }

    # Create a job with a salary range that overlaps the desired range.
    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201

    # Search for jobs with the desired salary range.
    response = authenticated_client.get(
        "/api/v1/jobs/?min_salary=5000&max_salary=7000"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Check that the matching job was returned.
    assert len(jobs) == 1
    assert jobs[0]["salary_min"] == 4000
    assert jobs[0]["salary_max"] == 6000


# Test that jobs outside the desired salary range are excluded.
def test_search_jobs_by_salary_no_matches(authenticated_client):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Salary Test Company",
        "description": "Backend developer position",
        "salary_min": 2000,
        "salary_max": 4000,
        "url": "https://example.com/jobs/salary-no-match-test",
    }

    # Create a job outside the desired salary range.
    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201

    # Search for jobs with a higher salary range.
    response = authenticated_client.get(
        "/api/v1/jobs/?min_salary=5000&max_salary=7000"
    )

    assert response.status_code == 200

    # Check that no jobs were returned.
    assert response.json() == []


# Test that jobs are sorted by maximum salary in descending order.
def test_sort_jobs_by_salary_desc(authenticated_client):
    salaries = [3000, 5000, 4000]

    # Create three jobs with different salary ranges.
    for number, salary in enumerate(salaries):
        job_data = {
            "title": f"Python Developer {number}",
            "company": "Test Company",
            "description": "Test job description",
            "salary_min": salary - 1000,
            "salary_max": salary,
            "url": f"https://example.com/jobs/sort-desc-{number}",
        }

        response = authenticated_client.post(
            "/api/v1/jobs/",
            json=job_data,
        )

        assert response.status_code == 201

    # Request jobs sorted by maximum salary, highest first.
    response = authenticated_client.get(
        "/api/v1/jobs/?sort_by=salary_desc"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Extract maximum salaries from the returned jobs.
    returned_salaries = [
        job["salary_max"] for job in jobs
    ]

    # Check that salaries are sorted from highest to lowest.
    assert returned_salaries == [5000, 4000, 3000]


# Test that jobs are sorted by minimum salary in ascending order.
def test_sort_jobs_by_salary_asc(authenticated_client):
    salaries = [4000, 2000, 3000]

    # Create three jobs with different salary ranges.
    for number, salary in enumerate(salaries):
        job_data = {
            "title": f"Python Developer {number}",
            "company": "Test Company",
            "description": "Test job description",
            "salary_min": salary,
            "salary_max": salary + 1000,
            "url": f"https://example.com/jobs/sort-asc-{number}",
        }

        response = authenticated_client.post(
            "/api/v1/jobs/",
            json=job_data,
        )

        assert response.status_code == 201

    # Request jobs sorted by minimum salary, lowest first.
    response = authenticated_client.get(
        "/api/v1/jobs/?sort_by=salary_asc"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Extract minimum salaries from the returned jobs.
    returned_salaries = [
        job["salary_min"] for job in jobs
    ]

    # Check that salaries are sorted from lowest to highest.
    assert returned_salaries == [2000, 3000, 4000]


# Test that jobs are sorted by creation date, newest first.
def test_sort_jobs_by_created_at(authenticated_client):
    job_urls = []

    # Create three jobs in sequence.
    for number in range(3):
        job_data = {
            "title": f"Python Developer {number}",
            "company": "Test Company",
            "description": "Test job description",
            "salary_min": 2000,
            "salary_max": 3000,
            "url": f"https://example.com/jobs/sort-date-{number}",
        }

        response = authenticated_client.post(
            "/api/v1/jobs/",
            json=job_data,
        )

        assert response.status_code == 201
        job_urls.append(response.json()["url"])

    # Request jobs sorted by creation date.
    response = authenticated_client.get(
        "/api/v1/jobs/?sort_by=created_at"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Extract URLs in the returned order.
    returned_urls = [
        job["url"] for job in jobs
    ]

    # The newest job should appear first.
    assert returned_urls == job_urls[::-1]


def test_sort_jobs_with_invalid_sort_by(client, auth_headers):
    response = client.get(
        "/api/v1/jobs/?sort_by=banana",
        headers=auth_headers,
    )

    assert response.status_code == 422


# Test that the API filters jobs by work mode.
@pytest.mark.parametrize("work_mode", ["remote", "hybrid", "onsite"])
def test_filter_jobs_by_work_mode(authenticated_client, work_mode):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Test Company",
        "description": "Test job description",
        "salary_min": 2000,
        "salary_max": 3000,
        "url": f"https://example.com/jobs/work-mode-{work_mode}",
        "work_mode": work_mode,
    }

    # Create a job with the selected work mode.
    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201
    assert create_response.json()["work_mode"] == work_mode

    # Request jobs with the selected work mode.
    response = authenticated_client.get(
        f"/api/v1/jobs/?work_mode={work_mode}"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Check that only jobs with the selected work mode are returned.
    assert len(jobs) == 1
    assert jobs[0]["work_mode"] == work_mode


# Test that the API returns an empty list when no jobs match the work mode.
def test_filter_jobs_by_work_mode_no_matches(authenticated_client):
    response = authenticated_client.get(
        "/api/v1/jobs/?work_mode=hybrid"
    )

    assert response.status_code == 200
    assert response.json() == []


# Test that the API rejects an invalid work mode.
def test_filter_jobs_with_invalid_work_mode(authenticated_client):
    response = authenticated_client.get(
        "/api/v1/jobs/?work_mode=flexible"
    )

    assert response.status_code == 422



# Test filtering jobs by employment type.
import pytest


@pytest.mark.parametrize(
    "employment_type",
    [
        "full_time",
        "part_time",
        "contract",
        "internship",
        "freelance",
    ],
)
def test_filter_jobs_by_employment_type(
    authenticated_client,
    employment_type,
):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Test Company",
        "description": "Test job description",
        "salary_min": 2000,
        "salary_max": 3000,
        "url": f"https://example.com/jobs/{employment_type}",
        "employment_type": employment_type,
    }

    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201
    assert create_response.json()["employment_type"] == employment_type

    response = authenticated_client.get(
        f"/api/v1/jobs/?employment_type={employment_type}"
    )

    assert response.status_code == 200

    jobs = response.json()

    assert len(jobs) == 1
    assert jobs[0]["employment_type"] == employment_type


# Test filtering jobs when no employment type matches.
def test_filter_jobs_by_employment_type_no_matches(authenticated_client):
    response = authenticated_client.get(
        "/api/v1/jobs/?employment_type=internship"
    )

    assert response.status_code == 200
    assert response.json() == []


# Test that invalid employment types are rejected.
def test_filter_jobs_with_invalid_employment_type(authenticated_client):
    response = authenticated_client.get(
        "/api/v1/jobs/?employment_type=temporary"
    )

    assert response.status_code == 422


# Test that the API filters jobs by publication date.
def test_filter_jobs_created_after(authenticated_client):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Date Test Company",
        "description": "Test job description",
        "salary_min": 2000,
        "salary_max": 3000,
        "url": "https://example.com/jobs/date-after-test",
    }

    # Create a job for the date filter test.
    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201

    created_job = create_response.json()

    # Extract the date when the job was created.
    created_at = datetime.fromisoformat(
        created_job["created_at"].replace("Z", "+00:00")
    )

    # Use the job creation date as the filter boundary.
    created_after = created_at.date().isoformat()

    response = authenticated_client.get(
        f"/api/v1/jobs/?created_after={created_after}"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Check that the created job is included in the results.
    assert len(jobs) == 1
    assert jobs[0]["title"] == job_data["title"]


# Test that the API filters jobs by publication date.
def test_filter_jobs_created_before(authenticated_client):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Date Test Company",
        "description": "Test job description",
        "salary_min": 2000,
        "salary_max": 3000,
        "url": "https://example.com/jobs/date-before-test",
    }

    # Create a job for the date filter test.
    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201

    created_job = create_response.json()

    # Extract the job creation date.
    created_at = datetime.fromisoformat(
        created_job["created_at"].replace("Z", "+00:00")
    )

    created_before = created_at.date().isoformat()

    response = authenticated_client.get(
        f"/api/v1/jobs/?created_before={created_before}"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Check that the created job is included in the results.
    assert len(jobs) == 1
    assert jobs[0]["title"] == job_data["title"]


# Test that the API filters jobs within a date range.
def test_filter_jobs_by_date_range(authenticated_client):
    job_data = {
        "title": "Python Backend Developer",
        "company": "Date Range Test Company",
        "description": "Test job description",
        "salary_min": 2000,
        "salary_max": 3000,
        "url": "https://example.com/jobs/date-range-test",
    }

    # Create a job for the date range test.
    create_response = authenticated_client.post(
        "/api/v1/jobs/",
        json=job_data,
    )

    assert create_response.status_code == 201

    created_job = create_response.json()

    created_at = datetime.fromisoformat(
        created_job["created_at"].replace("Z", "+00:00")
    )

    job_date = created_at.date().isoformat()

    response = authenticated_client.get(
        f"/api/v1/jobs/?created_after={job_date}&created_before={job_date}"
    )

    assert response.status_code == 200

    jobs = response.json()

    # Check that the job is included in the selected date range.
    assert len(jobs) == 1
    assert jobs[0]["title"] == job_data["title"]


# Test that the API returns no jobs for an unmatched date range.
def test_filter_jobs_by_date_no_matches(authenticated_client):
    response = authenticated_client.get(
        "/api/v1/jobs/?created_after=2020-01-01&created_before=2020-01-02"
    )

    assert response.status_code == 200
    assert response.json() == []


def test_filter_jobs_with_invalid_date_range(authenticated_client):
    response = authenticated_client.get(
        "/api/v1/jobs/?created_after=2026-11-30&created_before=2026-11-01"
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "created_after must be before or equal to created_before"
    )