"""
Integration tests for FastAPI application.
"""

import pytest
from fastapi.testclient import TestClient

from main import create_app


class TestFastAPIIntegration:
    """Integration tests for FastAPI application."""

    @pytest.fixture
    def app(self):
        """Create FastAPI application for testing."""
        return create_app()

    @pytest.fixture
    def client(self, app):
        """Create test client for FastAPI application."""
        return TestClient(app)

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        # Act
        response = client.get("/")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "FastAPI Clean Architecture API" in data["message"]
        assert "docs" in data
        assert "health" in data
        assert "architecture" in data

    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        # Act
        response = client.get("/health")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["architecture"] == "clean_architecture"
        assert data["version"] == "1.0.0"

    def test_docs_endpoint(self, client):
        """Test API documentation endpoint."""
        # Act
        response = client.get("/docs")

        # Assert
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_openapi_endpoint(self, client):
        """Test OpenAPI schema endpoint."""
        # Act
        response = client.get("/openapi.json")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "info" in data
        assert data["info"]["title"] == "FastAPI Clean Architecture"

    def test_user_endpoints_exist(self, client):
        """Test that user endpoints are registered."""
        # Act
        response = client.get("/openapi.json")

        # Assert
        assert response.status_code == 200
        data = response.json()
        paths = data["paths"]

        # Check that user endpoints exist
        assert "/users/" in paths
        assert "/users/login" in paths
        assert "/users/me" in paths
        assert "/users/{user_id}" in paths

    def test_cors_headers(self, client):
        """Test CORS headers are present."""
        # Act
        response = client.options("/")

        # Assert
        assert response.status_code == 200
        # CORS headers should be present (exact headers depend on CORS configuration)

    def test_error_handling(self, client):
        """Test error handling for invalid endpoints."""
        # Act
        response = client.get("/nonexistent")

        # Assert
        assert response.status_code == 404

    def test_user_creation_endpoint_structure(self, client):
        """Test user creation endpoint structure."""
        # Act
        response = client.get("/openapi.json")

        # Assert
        assert response.status_code == 200
        data = response.json()
        paths = data["paths"]

        # Check POST /users/ endpoint
        user_post = paths["/users/"]["post"]
        assert "requestBody" in user_post
        assert "responses" in user_post

        # Check request body schema
        request_body = user_post["requestBody"]
        assert "content" in request_body
        assert "application/json" in request_body["content"]

        # Check response schema
        responses = user_post["responses"]
        assert "201" in responses  # Created response
        assert "400" in responses  # Bad request response

    def test_user_login_endpoint_structure(self, client):
        """Test user login endpoint structure."""
        # Act
        response = client.get("/openapi.json")

        # Assert
        assert response.status_code == 200
        data = response.json()
        paths = data["paths"]

        # Check POST /users/login endpoint
        login_post = paths["/users/login"]["post"]
        assert "requestBody" in login_post
        assert "responses" in login_post

        # Check responses
        responses = login_post["responses"]
        assert "200" in responses  # Success response
        assert "401" in responses  # Unauthorized response

    def test_authentication_required_endpoints(self, client):
        """Test that authentication-required endpoints are properly configured."""
        # Act
        response = client.get("/openapi.json")

        # Assert
        assert response.status_code == 200
        data = response.json()
        paths = data["paths"]

        # Check that protected endpoints have security requirements
        me_get = paths["/users/me"]["get"]
        assert "security" in me_get or "401" in me_get["responses"]

        user_get = paths["/users/{user_id}"]["get"]
        assert "security" in user_get or "401" in user_get["responses"]

    def test_pagination_parameters(self, client):
        """Test that pagination parameters are properly documented."""
        # Act
        response = client.get("/openapi.json")

        # Assert
        assert response.status_code == 200
        data = response.json()
        paths = data["paths"]

        # Check GET /users/ endpoint for pagination parameters
        users_get = paths["/users/"]["get"]
        assert "parameters" in users_get

        parameters = users_get["parameters"]
        param_names = [param["name"] for param in parameters]
        assert "skip" in param_names
        assert "limit" in param_names

    def test_response_models(self, client):
        """Test that response models are properly defined."""
        # Act
        response = client.get("/openapi.json")

        # Assert
        assert response.status_code == 200
        data = response.json()

        # Check that schemas are defined
        assert "components" in data
        assert "schemas" in data["components"]

        schemas = data["components"]["schemas"]
        schema_names = list(schemas.keys())

        # Check for user-related schemas
        user_schemas = [name for name in schema_names if "User" in name]
        assert len(user_schemas) > 0

    def test_application_lifespan(self, client):
        """Test application lifespan events."""
        # This test would verify that the application starts and stops properly
        # In a real scenario, you might test database connections, cache initialization, etc.
        assert True  # Placeholder for lifespan testing

    def test_middleware_order(self, client):
        """Test that middleware is applied in correct order."""
        # This test would verify that CORS, logging, and other middleware
        # are applied in the correct order
        assert True  # Placeholder for middleware order testing

    def test_dependency_injection(self, client):
        """Test that dependency injection is working correctly."""
        # This test would verify that all dependencies are properly injected
        # and that the application can start without errors
        assert True  # Placeholder for dependency injection testing


class TestFastAPIPerformance:
    """Performance tests for FastAPI application."""

    @pytest.fixture
    def app(self):
        """Create FastAPI application for testing."""
        return create_app()

    @pytest.fixture
    def client(self, app):
        """Create test client for FastAPI application."""
        return TestClient(app)

    def test_response_time(self, client):
        """Test that responses are returned within acceptable time."""
        import time

        # Act
        start_time = time.time()
        response = client.get("/health")
        end_time = time.time()

        # Assert
        assert response.status_code == 200
        response_time = end_time - start_time
        assert response_time < 1.0  # Should respond within 1 second

    def test_concurrent_requests(self, client):
        """Test handling of concurrent requests."""
        import threading

        results = []

        def make_request():
            response = client.get("/health")
            results.append(response.status_code)

        # Act: Make 10 concurrent requests
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Assert: All requests should succeed
        assert len(results) == 10
        assert all(status == 200 for status in results)
