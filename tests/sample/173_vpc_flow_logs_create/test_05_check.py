"""Check phase: verify custom VPC, regional subnet, Private Google Access, and VPC Flow Logs config."""
from google.cloud import compute_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    region = json_input["gcp_region"]
    vpc_name = json_input["vpc_name"]
    subnet_name = json_input["subnet_name"]
    creds = json_input.get("credentials")

    networks_client = compute_v1.NetworksClient(credentials=creds)
    subnets_client = compute_v1.SubnetworksClient(credentials=creds)
    vpc_suffix = f"/networks/{vpc_name}"

    def _verify():
        net = networks_client.get(project=project_id, network=vpc_name)
        assert net.auto_create_subnetworks is False, (
            f"Expected VPC {vpc_name} to be custom-mode (auto_create_subnetworks=False), "
            f"got {net.auto_create_subnetworks}"
        )

        subnet = subnets_client.get(
            project=project_id, region=region, subnetwork=subnet_name
        )
        assert subnet.network.endswith(vpc_suffix), (
            f"Expected subnet {subnet_name} to belong to VPC {vpc_name}, got {subnet.network}"
        )
        assert subnet.ip_cidr_range == "10.40.1.0/24", (
            f"Expected subnet CIDR 10.40.1.0/24, got {subnet.ip_cidr_range}"
        )
        assert subnet.private_ip_google_access is True, (
            f"Expected Private Google Access enabled on subnet {subnet_name}"
        )

        log_cfg = subnet.log_config
        assert log_cfg is not None and log_cfg.enable is True, (
            f"Expected VPC Flow Logs enabled on subnet {subnet_name}, got {log_cfg}"
        )
        assert log_cfg.aggregation_interval == "INTERVAL_1_MIN", (
            f"Expected aggregation_interval 'INTERVAL_1_MIN', got {log_cfg.aggregation_interval!r}"
        )
        assert abs(float(log_cfg.flow_sampling) - 0.75) < 1e-6, (
            f"Expected flow_sampling 0.75, got {log_cfg.flow_sampling!r}"
        )
        assert log_cfg.metadata == "INCLUDE_ALL_METADATA", (
            f"Expected metadata 'INCLUDE_ALL_METADATA', got {log_cfg.metadata!r}"
        )

    retry_on_gcp_propagation(_verify, retry_assertions=True)
