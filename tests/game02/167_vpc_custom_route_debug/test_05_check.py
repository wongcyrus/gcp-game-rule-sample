"""Check phase: verify VPC, subnet, egress firewall, and fixed custom static route."""
from google.cloud import compute_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def _rule_protocol(rule) -> str:
    for attr in ("i_p_protocol", "I_p_protocol", "ip_protocol", "IPProtocol"):
        val = getattr(rule, attr, None)
        if val:
            return str(val).lower()
    return ""


def test_check(json_input):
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

    vpc_suffix = f"/networks/{vpc_name}"

    def _verify():
        net = networks_client.get(project=project_id, network=vpc_name)
        assert net.auto_create_subnetworks is False, (
            f"Expected VPC {vpc_name} to have auto_create_subnetworks=False"
        )

        subnet = subnets_client.get(
            project=project_id, region=region, subnetwork=subnet_name
        )
        assert subnet.network.endswith(vpc_suffix), (
            f"Expected subnet {subnet_name} on VPC {vpc_name}, got {subnet.network}"
        )
        assert subnet.ip_cidr_range == "10.30.1.0/24", (
            f"Expected subnet CIDR 10.30.1.0/24, got {subnet.ip_cidr_range}"
        )
        assert subnet.private_ip_google_access is True, (
            f"Expected Private Google Access enabled on {subnet_name}"
        )

        fw = fw_client.get(project=project_id, firewall=firewall_name)
        assert fw.network.endswith(vpc_suffix), (
            f"Expected firewall {firewall_name} on VPC {vpc_name}, got {fw.network}"
        )
        assert not fw.disabled, f"Firewall {firewall_name} must remain enabled"
        assert fw.direction == "EGRESS", (
            f"Expected firewall {firewall_name} direction EGRESS, got {fw.direction}"
        )
        assert fw.priority == 1000, (
            f"Expected firewall {firewall_name} priority 1000, got {fw.priority}"
        )
        assert set(fw.destination_ranges) == {"0.0.0.0/0"}, (
            f"Expected destination_ranges ['0.0.0.0/0'], got {list(fw.destination_ranges)}"
        )
        assert "egress-app" in list(fw.target_tags), (
            f"Expected target tag 'egress-app' on {firewall_name}, got {list(fw.target_tags)}"
        )
        tcp_ports = set()
        for rule in fw.allowed:
            if _rule_protocol(rule) == "tcp":
                tcp_ports.update(str(p) for p in rule.ports)
        assert "443" in tcp_ports, (
            f"Expected TCP port 443 allowed on {firewall_name}, got {sorted(tcp_ports)}"
        )

        route = routes_client.get(project=project_id, route=route_name)
        assert route.network.endswith(vpc_suffix), (
            f"Expected route {route_name} on VPC {vpc_name}, got {route.network}"
        )
        assert route.dest_range == "0.0.0.0/0", (
            f"Expected route {route_name} dest_range '0.0.0.0/0', got {route.dest_range}"
        )
        assert route.priority == 500, (
            f"Expected route {route_name} priority 500 (higher precedence than default route 1000), "
            f"got {route.priority}"
        )
        assert route.priority < 1000, (
            f"Route {route_name} priority ({route.priority}) must be numerically lower than 1000"
        )
        assert "egress-app" in list(route.tags), (
            f"Expected instance tag 'egress-app' on route {route_name}, got {list(route.tags)}"
        )
        assert route.next_hop_gateway.endswith(
            "/global/gateways/default-internet-gateway"
        ), (
            f"Expected route {route_name} next_hop_gateway to be default-internet-gateway, "
            f"got next_hop_gateway={route.next_hop_gateway!r}, next_hop_ip={route.next_hop_ip!r}"
        )
        assert not route.next_hop_ip, (
            f"Route {route_name} must not have next_hop_ip set ({route.next_hop_ip!r})"
        )
        assert not route.next_hop_instance, (
            f"Route {route_name} must not have next_hop_instance set"
        )
        assert not route.next_hop_ilb, (
            f"Route {route_name} must not have next_hop_ilb set"
        )
        assert not route.next_hop_vpn_tunnel, (
            f"Route {route_name} must not have next_hop_vpn_tunnel set"
        )

        for r in routes_client.list(project=project_id):
            if (
                r.network.endswith(vpc_suffix)
                and not r.name.startswith("default-route-")
                and r.dest_range == "0.0.0.0/0"
                and r.priority <= 500
            ):
                assert not r.next_hop_ip, (
                    f"Unexpected blackhole custom route {r.name} with next_hop_ip={r.next_hop_ip!r} "
                    f"on VPC {vpc_name}"
                )

    retry_on_gcp_propagation(_verify, retry_assertions=True)
