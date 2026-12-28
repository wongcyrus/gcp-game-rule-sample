# Pub/Sub Avro Schema Validation

## Overview
In this task, you will create an Apache Avro schema named `{{schema_id}}` in Google Cloud Pub/Sub and attach it to a new topic named `{{topic_name}}` with **JSON** message encoding enforcement. Once bound, Pub/Sub automatically validates every published message against the `OrderEvent` contract and rejects non-conforming payloads before they enter the topic.

## Step-by-Step Guide (Google Cloud Console)

1. **Open Pub/Sub Schemas in the Google Cloud Console**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Pub/Sub** > **Schemas** (or search for **Pub/Sub Schemas** in the top search bar).

2. **Create the Apache Avro Schema**
   - Click **Create schema**.
   - Set **Schema ID** to `{{schema_id}}`.
   - Set **Schema type** to **Avro**.
   - In the **Schema definition** editor, paste the following Avro JSON record definition:
     ```json
     {
       "type": "record",
       "name": "OrderEvent",
       "fields": [
         {
           "name": "order_id",
           "type": "string"
         },
         {
           "name": "amount",
           "type": "double"
         },
         {
           "name": "currency",
           "type": "string"
         }
       ]
     }
     ```
   - Click **Validate** to verify the Avro syntax is valid, then click **Create**.

3. **Create the Topic with Schema Enforcement**
   - In the left-hand **Pub/Sub** navigation menu, click **Topics**.
   - Click **Create topic**.
   - Set **Topic ID** to `{{topic_name}}`.
   - Select the **Use a schema** checkbox.
   - In **Select a Cloud Pub/Sub schema**, choose `{{schema_id}}`.
   - Under **Message encoding**, select **JSON**.
   - Leave or clear **Add a default subscription** based on whether you want a subscription for testing, then click **Create**.

## Verify Before Submitting

1. **Inspect Topic Schema Settings**
   - In **Pub/Sub** > **Topics**, click `{{topic_name}}` and open the **Details** tab.
   - Confirm **Schema** points to `projects/{{project_id}}/schemas/{{schema_id}}` and **Message encoding** is set to **JSON**.

2. **Test Valid and Invalid Message Publishing**
   - Open the **Messages** tab on topic `{{topic_name}}` and click **Publish message**.
   - Enter a valid JSON payload and click **Publish** — verify that Pub/Sub accepts it:
     ```json
     {"order_id": "ord-1001", "amount": 49.95, "currency": "USD"}
     ```
   - Next, try publishing an invalid payload (for example, `{"order_id": "ord-bad", "amount": "not-a-number"}`) and confirm that Pub/Sub rejects it with a schema validation error.
