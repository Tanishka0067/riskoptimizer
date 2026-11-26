import pytest
from src.models import parse_components, parse_dependencies
from src.graph import InfrastructureGraph
from src.models import load_json


@pytest.fixture
def graph():
    data = load_json("data/infrastructure.json")
    components = parse_components(data)
    edges = parse_dependencies(data, set(components))
    return InfrastructureGraph(components, edges)


def test_database_failure_affects_api_and_frontend(graph):
    result = graph.trace_failure("database")["status"]
    assert result["database"] == "failed"
    assert result["api"] == "unavailable"
    assert result["frontend"] == "unavailable"
    assert result["worker"] == "unavailable"


def test_cache_failure_degrades_api_not_frontend(graph):
    result = graph.trace_failure("cache")["status"]
    assert result["cache"] == "failed"
    assert result["api"] == "degraded"
    assert result["frontend"] == "degraded"


def test_queue_failure_degrades_api_and_stops_worker(graph):
    result = graph.trace_failure("queue")["status"]
    assert result["api"] == "degraded"
    assert result["worker"] == "unavailable"


def test_unknown_component_rejected(graph):
    with pytest.raises(ValueError):
        graph.trace_failure("not-a-real-service")
