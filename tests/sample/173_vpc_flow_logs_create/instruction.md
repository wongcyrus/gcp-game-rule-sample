# VPC Subnet Flow Logs Configuration — Detailed Guide

## Overview

In this lab, you will create a custom-mode VPC network named `{{vpc_name}}` and provision a regional subnet named `{{subnet_name}}` in `{{gcp_region}}` with Private Google Access and tuned VPC Flow Logs enabled. Explicitly setting the aggregation interval, sampling rate, and full metadata annotations ensures network and security teams capture rich flow telemetry without generating excessive log volume.

## Step-by-Step Guide (Google Cloud Console)

1. In the **Google Cloud Console**, open the navigation menu (**Navigation menu** > **VPC network** > **VPC networks**).
2. Click **Create VPC network** at the top of the **VPC networks** page.
3. Under **Name**, enter `{{vpc_name}}`.
4. Under **Subnet creation mode**, select **Custom**.
5. In the **New subnet** section, configure the subnet details:
   - **Name**: `{{subnet_name}}`
   - **Region**: `{{gcp_region}}`
   - **IP stack type**: **IPv4 (single-stack)**
   - **IPv4 range**: `10.40.1.0/24`
6. Under **Private Google Access**, select **On**.
7. Under **Flow logs**, select **On**, then click **Configure** (or expand the **Flow logs** configuration options) and set:
   - **Aggregation interval**: `1 min`
   - **Sample rate**: `75%` (or `0.75`)
   - **Metadata**: **Include all metadata**
8. Click **Done** to save the subnet configuration.
9. Leave the remaining network settings at their defaults and click **Create** to provision the VPC network and subnet.

## Verify Before Submitting

1. On the **VPC networks** page, click `{{vpc_name}}` and verify that **Mode** is **Custom**.
2. Open the **Subnets** tab and click `{{subnet_name}}` in region `{{gcp_region}}`.
3. Confirm the following values on the **Subnet details** page:
   - **IPv4 range**: `10.40.1.0/24`
   - **Private Google Access**: **On**
   - **Flow logs**: **On**
   - **Aggregation interval**: `1 min`
   - **Sample rate**: `75%`
   - **Metadata**: **Include all metadata**
