"""Challenge phase: probe VPC route table state via google-cloud-compute before grading."""
from google.cloud import compute_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_challenge(json_input):
    project_id = json_input["project_id"]
    vpc_name = json_input["vpc_name"]
    route_name = json_input["route_name"]
    creds = json_input.get("credentials")

    routes_client = compute_v1.RoutesClient(credentials=creds)
    vpc_suffix = f"/networks/{vpc_name}"

    def _probe_routes():
        vpc_routes = [
            r
            for r in routes_client.list(project=project_id)
            if r.network.endswith(vpc_suffix)
        ]
        assert vpc_routes, f"Expected active routes on VPC {vpc_name}"
        route_names = {r.name for r in vpc_routes}
        assert route_name in route_names, (
            f"Expected custom route {route_name} to exist on VPC {vpc_name}, found {sorted(route_names)}"
        )

    retry_on_gcp_propagation(_probe_routes, retry_assertions=True)
