"""Ready phase: verify setup infrastructure (VPC, subnet, firewall, broken route) is live."""
from google.cloud import compute_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation, wait_setup_ready


def test_ready(json_input):
    assert wait_setup_ready(json_input) is True

    project_id = json_input["project_id"]
    region = json_input["gcp_region"]
    vpc_name = json_input["vpc_name"]
    subnet_name = json_input["subnet_name"]
    firewall_name = json_input["firewall_name"]
    route_name = json_input["route_name"]
    creds = json_input.get("credentials")

    networks_client = compute_v1.NetworksClient(credentials=creds)
    subnets_client = compute_v1.SubnetworksClient(credentials=creds)
    fw_client = compute_v1.FirewallsClient(credentials=creds)
    routes_client = compute_v1.RoutesClient(credentials=creds)

    def _ready():
        net = networks_client.get(project=project_id, network=vpc_name)
        assert net.name == vpc_name

        sub = subnets_client.get(
            project=project_id, region=region, subnetwork=subnet_name
        )
        assert sub.name == subnet_name

        fw = fw_client.get(project=project_id, firewall=firewall_name)
        assert fw.name == firewall_name

        route = routes_client.get(project=project_id, route=route_name)
        assert route.name == route_name

    retry_on_gcp_propagation(_ready, retry_assertions=True)
