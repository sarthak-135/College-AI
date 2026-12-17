class TestAPI:

    def test_health_check(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "Welcome" in data["message"]

    def test_list_colleges(self, client):
        response = client.get("/colleges/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0

    def test_get_college_by_id_not_found(self, client):
        response = client.get("/colleges/9999")
        assert response.status_code == 200
        assert "error" in response.json()

    def test_get_college_by_id(self, client):
        response = client.get("/colleges/1")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "annual_fees" in data

    def test_search_colleges_by_state(self, client):
        response = client.get("/colleges/search?state=Maharashtra")
        assert response.status_code == 200
        data = response.json()
        for c in data:
            assert c["state"].lower() == "maharashtra"

    def test_recommend_endpoint(self, client, monkeypatch):
        monkeypatch.setattr("backend.routes.recommendation.scrape_all_sources", lambda profile: [])
        profile = {
            "hsc_percentage": 90.0,
            "stream": "PCM",
            "selected_branches": ["Computer Science & Engineering (CSE)"],
            "exam_ranks": [{"exam_name": "JEE Main", "rank_or_score": 500, "input_type": "rank"}],
            "preferred_locations": ["Maharashtra"],
            "annual_budget": 500000,
        }
        response = client.post("/recommend/", json=profile)
        assert response.status_code == 200
        data = response.json()
        assert "colleges" in data
        assert data["total"] >= 0
        assert data["source"] == "database"

    def test_constants_endpoint(self, client):
        response = client.get("/constants")
        assert response.status_code == 200
        data = response.json()
        assert "streams" in data
        assert "branches_by_stream" in data
        assert "exams_by_stream" in data
        assert "exam_input_types" in data
        assert "indian_states" in data
        assert "PCM" in data["branches_by_stream"]
        assert "NEET UG" in data["exam_input_types"]

    def test_student_profile_endpoint(self, client):
        profile = {
            "hsc_percentage": 85.5,
            "stream": "PCM",
            "selected_branches": ["CSE"],
            "exam_ranks": [{"exam_name": "JEE Main", "rank_or_score": 5000, "input_type": "rank"}],
            "preferred_locations": ["Maharashtra"],
            "annual_budget": 200000,
        }
        response = client.post("/student/profile", json=profile)
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Profile received successfully"
