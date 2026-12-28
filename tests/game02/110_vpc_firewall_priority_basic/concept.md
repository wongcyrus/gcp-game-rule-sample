# Google Cloud VPC Firewall Rule Priority Precedence

## How VPC Firewall Rules Work
Google Cloud VPC firewall rules are stateful, software-defined policies enforced at the virtual machine network interface level. Even though firewall rules are defined at the VPC network level, they control traffic entering (**ingress**) or leaving (**egress**) individual instances within that network.

Every VPC network starts with two implied rules at the lowest possible precedence (`65535`):
- **Implied allow egress rule** (`65535`): Permits outbound traffic to any destination (`0.0.0.0/0`).
- **Implied deny ingress rule** (`65535`): Blocks all inbound traffic from any source (`0.0.0.0/0`).

Implied rules cannot be edited or deleted directly, but they can be overridden by explicit rules with a higher precedence (lower numeric priority).

## Numeric Priority and Evaluation Order
Each firewall rule is assigned an integer priority from `0` (highest precedence) to `65535` (lowest precedence). When a packet matches multiple rules of the same direction:
1. Google Cloud evaluates rules in **ascending numeric order** (`0` before `500`, `500` before `1000`, `1000` before `65535`).
2. **First match wins**: The action (`Allow` or `Deny`) of the highest-precedence matching rule is applied, and lower-precedence rules are not evaluated for that packet.
3. **Same-priority tie-breaker**: If a `Deny` rule and an `Allow` rule share the exact same priority integer and both match a packet, **`Deny` always takes precedence over `Allow`**.

## Eliminating Shadowed Rules
A **shadowed rule** occurs when a broader rule with a lower priority integer intercepts traffic before a more specific rule can be evaluated.

For example, suppose you create:
- A broad rule denying `all` protocols from `10.20.0.0/16` at priority `1000`.
- An application rule allowing TCP `8080` and `8443` from `10.20.0.0/16` at priority `1200`.

Because `1000 < 1200`, the broad deny rule matches every packet from `10.20.0.0/16` first. The allow rule at `1200` is completely shadowed and never reached, breaking application connectivity. Reversing the numeric relationship—placing the specific allow rule at `500` and the broad deny rule at `1000`—produces deterministic, least-privilege evaluation.

## Scoping Rules with Network Tags and IP Ranges
- **Custom-mode VPCs**: Disabling automatic subnet creation prevents default regional subnets from overlapping with organizational IP plans and gives you explicit control over CIDR blocks and features like **Private Google Access**.
- **Target network tags**: Applying a tag such as `app-server` restricts an allow rule strictly to instances carrying that tag, rather than exposing application ports on every VM in the VPC.
- **Source IPv4 ranges**: Restricting `source_ranges` to internal CIDR blocks (such as `10.20.0.0/16`) instead of `0.0.0.0/0` ensures that only authorized internal networks can reach internal service ports.
- **Explicit internal deny**: While the implied ingress deny (`65535`) blocks unmatched traffic by default, adding an explicit deny rule at priority `1000` creates a clear security boundary above any lower-priority or legacy rules and can optionally be logged with Firewall Rules Logging.
