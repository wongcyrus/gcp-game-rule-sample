"""Check phase: verify custom VPC, private subnet, Cloud Router, and Cloud NAT configuration."""
from google.cloud import compute_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    region = json_input["gcp_region"]
    vpc_name = json_input["vpc_name"]
    subnet_name = json_input["subnet_name"]
    router_name = json_input["router_name"]
    nat_name = json_input["nat_name"]
    creds = json_input.get("credentials")

    networks_client = compute_v1.NetworksClient(credentials=creds)
    subnets_client = compute_v1.SubnetworksClient(credentials=creds)
    routers_client = compute_v1.RoutersClient(credentials=creds)

    def _verify():
        net = networks_client.get(project=project_id, network=vpc_name)
        assert net.auto_create_subnetworks is False, (
            f"Expected VPC {vpc_name} to have auto_create_subnetworks=False"
        )

        subnet = subnets_client.get(
            project=project_id, region=region, subnetwork=subnet_name
        )
        assert subnet.network.endswith(f"/networks/{vpc_name}"), (
            f"Expected subnet {subnet_name} in VPC {vpc_name}, got {subnet.network}"
        )
        assert subnet.ip_cidr_range == "10.30.1.0/24", (
            f"Expected subnet CIDR 10.30.1.0/24, got {subnet.ip_cidr_range}"
        )
        assert subnet.private_ip_google_access is True, (
            f"Expected Private Google Access enabled on {subnet_name}"
        )

        router = routers_client.get(
            project=project_id, region=region, router=router_name
        )
        assert router.network.endswith(f"/networks/{vpc_name}"), (
            f"Expected Cloud Router {router_name} on VPC {vpc_name}, got {router.network}"
        )
        assert router.region.endswith(f"/regions/{region}"), (
            f"Expected Cloud Router {router_name} in region {region}, got {router.region}"
        )

        nats = list(router.nats)
        matching_nats = [n for n in nats if n.name == nat_name]
        assert matching_nats, (
            f"Expected Cloud NAT {nat_name} on Cloud Router {router_name}, "
            f"found {[n.name for n in nats]}"
        )
        nat = matching_nats[0]

        assert str(nat.nat_ip_allocate_option) == "AUTO_ONLY", (
            f"Expected nat_ip_allocate_option='AUTO_ONLY' on {nat_name}, "
            f"got {nat.nat_ip_allocate_option}"
        )
        assert str(nat.source_subnetwork_ip_ranges_to_nat) == "LIST_OF_SUBNETWORKS", (
            f"Expected source_subnetwork_ip_ranges_to_nat='LIST_OF_SUBNETWORKS' on {nat_name}, "
            f"got {nat.source_subnetwork_ip_ranges_to_nat}"
        )

        subnetworks = list(nat.subnetworks)
        matching_subs = [
            s for s in subnetworks if s.name.endswith(f"/subnetworks/{subnet_name}")
        ]
        assert matching_subs, (
            f"Expected Cloud NAT {nat_name} to map subnet {subnet_name}, "
            f"found {[s.name for s in subnetworks]}"
        )
        ip_ranges = [str(r) for r in matching_subs[0].source_ip_ranges_to_nat]
        assert "ALL_IP_RANGES" in ip_ranges, (
            f"Expected ALL_IP_RANGES for subnet {subnet_name} on NAT {nat_name}, "
            f"got {ip_ranges}"
        )

    retry_on_gcp_propagation(_verify, retry_assertions=True)
