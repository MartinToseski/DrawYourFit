import pytest
from api_app.services.pipeline_service import run_pipeline

def test_run_pipeline_flow(mocker):
    mock_build = mocker.patch("api_app.services.pipeline_service.build_prompt", return_value="mock prompt")
    mock_query = mocker.patch("api_app.services.pipeline_service.query_ai", return_value="{}")
    mock_validate = mocker.patch("api_app.services.pipeline_service.validate_response", return_value="final_object")

    mocker.patch("api_app.services.pipeline_service.retry", side_effect=lambda f: f())

    result = run_pipeline("base64_data", "T-shirt", size="L")

    mock_build.assert_called_with("T-shirt", None, None, "L")
    mock_query.assert_called_with("mock prompt", "base64_data")
    assert result == "final_object"