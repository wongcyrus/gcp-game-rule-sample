"""Cleanup phase: idempotent 3-stage Terraform-first Cloud NAT & VPC cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import compute_v1

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    # Stage 1: Pre-destroy (no pre-destroy runtime state required for Cloud NAT control-plane).

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup in dependency order
    # (Cloud Routers/NATs -> firewalls/routes -> subnets -> VPC)
    # to ensure student-created resources in `create` mode are cleanly removed.
    project_id = json_input["project_id"]
    region = json_input["gcp_region"]
    vpc_name = json_input["vpc_name"]
    subnet_name = json_input["subnet_name"]
    router_name = json_input["router_name"]
    creds = json_input.get("credentials")

    routers_client = compute_v1.RoutersClient(credentials=creds)
    fw_client = compute_v1.FirewallsClient(credentials=creds)
    routes_client = compute_v1.RoutesClient(credentials=creds)
    subnets_client = compute_v1.SubnetworksClient(credentials=creds)
    networks_client = compute_v1.NetworksClient(credentials=creds)

    vpc_suffix = f"/networks/{vpc_name}"

    try:
        op = routers_client.delete(
            project=project_id, region=region, router=router_name
        )
        op.result(timeout=120)
    except NotFound:
        pass

    for rtr in routers_client.list(project=project_id, region=region):
        if rtr.network.endswith(vpc_suffix):
            try:
                op = routers_client.delete(
                    project=project_id, region=region, router=rtr.name
                )
                op.result(timeout=120)
            except NotFound:
                pass

    for fw in fw_client.list(project=project_id):
        if fw.network.endswith(vpc_suffix):
            try:
                op = fw_client.delete(project=project_id, firewall=fw.name)
                op.result(timeout=120)
            except NotFound:
                pass

    for route in routes_client.list(project=project_id):
        if route.network.endswith(vpc_suffix) and not route.name.startswith("default-route-"):
            try:
                op = routes_client.delete(project=project_id, route=route.name)
                op.result(timeout=120)
            except NotFound:
                pass

    try:
        op = subnets_client.delete(
            project=project_id, region=region, subnetwork=subnet_name
        )
        op.result(timeout=120)
    except NotFound:
        pass

    for sub in subnets_client.list(project=project_id, region=region):
        if sub.network.endswith(vpc_suffix):
            try:
                op = subnets_client.delete(
                    project=project_id, region=region, subnetwork=sub.name
                )
                op.result(timeout=120)
            except NotFound:
                pass

    try:
        op = networks_client.delete(project=project_id, network=vpc_name)
        op.result(timeout=120)
    except NotFound:
        pass
