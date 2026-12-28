"""Check phase: verify custom VPC, subnet, and priority-ordered ingress firewall rules."""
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
    allow_fw_name = json_input["allow_fw_name"]
    deny_fw_name = json_input["deny_fw_name"]
    creds = json_input.get("credentials")

    networks_client = compute_v1.NetworksClient(credentials=creds)
    subnets_client = compute_v1.SubnetworksClient(credentials=creds)
    fw_client = compute_v1.FirewallsClient(credentials=creds)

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
        assert subnet.ip_cidr_range == "10.20.1.0/24", (
            f"Expected subnet CIDR 10.20.1.0/24, got {subnet.ip_cidr_range}"
        )
        assert subnet.private_ip_google_access is True, (
            f"Expected Private Google Access enabled on {subnet_name}"
        )

        allow_fw = fw_client.get(project=project_id, firewall=allow_fw_name)
        assert allow_fw.network.endswith(f"/networks/{vpc_name}"), (
            f"Expected firewall {allow_fw_name} on VPC {vpc_name}, got {allow_fw.network}"
        )
        assert not allow_fw.disabled, f"Firewall {allow_fw_name} must be enabled"
        assert allow_fw.direction == "INGRESS", (
            f"Expected {allow_fw_name} direction INGRESS, got {allow_fw.direction}"
        )
        assert allow_fw.priority == 500, (
            f"Expected {allow_fw_name} priority 500, got {allow_fw.priority}"
        )
        allow_sources = list(allow_fw.source_ranges)
        assert "0.0.0.0/0" not in allow_sources, (
            f"Firewall {allow_fw_name} must not expose 0.0.0.0/0"
        )
        assert set(allow_sources) == {"10.20.0.0/16"}, (
            f"Expected {allow_fw_name} source_ranges ['10.20.0.0/16'], got {allow_sources}"
        )
        assert "app-server" in list(allow_fw.target_tags), (
            f"Expected target tag 'app-server' on {allow_fw_name}, got {list(allow_fw.target_tags)}"
        )
        assert not list(allow_fw.denied), (
            f"Allow rule {allow_fw_name} must not define denied blocks"
        )

        tcp_ports = set()
        for rule in allow_fw.allowed:
            if _rule_protocol(rule) == "tcp":
                tcp_ports.update(str(p) for p in rule.ports)
        assert {"8080", "8443"}.issubset(tcp_ports), (
            f"Expected TCP ports 8080 and 8443 on {allow_fw_name}, got {sorted(tcp_ports)}"
        )

        deny_fw = fw_client.get(project=project_id, firewall=deny_fw_name)
        assert deny_fw.network.endswith(f"/networks/{vpc_name}"), (
            f"Expected firewall {deny_fw_name} on VPC {vpc_name}, got {deny_fw.network}"
        )
        assert not deny_fw.disabled, f"Firewall {deny_fw_name} must be enabled"
        assert deny_fw.direction == "INGRESS", (
            f"Expected {deny_fw_name} direction INGRESS, got {deny_fw.direction}"
        )
        assert deny_fw.priority == 1000, (
            f"Expected {deny_fw_name} priority 1000, got {deny_fw.priority}"
        )
        deny_sources = list(deny_fw.source_ranges)
        assert set(deny_sources) == {"10.20.0.0/16"}, (
            f"Expected {deny_fw_name} source_ranges ['10.20.0.0/16'], got {deny_sources}"
        )
        assert not list(deny_fw.allowed), (
            f"Deny rule {deny_fw_name} must not define allowed blocks"
        )
        assert any(_rule_protocol(rule) == "all" for rule in deny_fw.denied), (
            f"Expected {deny_fw_name} to deny protocol 'all'"
        )

        assert allow_fw.priority < deny_fw.priority, (
            f"Allow rule priority ({allow_fw.priority}) must be numerically lower "
            f"(higher precedence) than deny rule priority ({deny_fw.priority})"
        )

    retry_on_gcp_propagation(_verify, retry_assertions=True)
