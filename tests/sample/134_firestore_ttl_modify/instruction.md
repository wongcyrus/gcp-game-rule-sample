# Firestore Ephemeral Sessions TTL Policy

## Diagnosis
The Firestore Native database `{{database_id}}` in region `{{gcp_region}}` of project `{{project_id}}` currently has a Time-to-Live (TTL) policy on the `{{collection_name}}` collection group mapped to the wrong timestamp field (`created_at`). Because Firestore TTL policies cannot change their target field name in place, you must delete the misconfigured TTL policy on `created_at` and create a new TTL policy targeting `{{ttl_field}}`.

## Step-by-Step Guide (Google Cloud Console)

1. **Open the Firestore Database TTL Page**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Firestore** > **Databases** (or search for **Firestore** in the top search bar).
   - Click on database `{{database_id}}` (located in `{{gcp_region}}`) to open its details view.
   - In the left-hand database menu under **Manage**, select **Time-to-live (TTL)**.

2. **Delete the Misconfigured TTL Policy**
   - Under **TTL policies**, locate the existing policy for collection group `{{collection_name}}` on field `created_at`.
   - Click the **More actions** (**⋮**) menu (or **Delete** icon) on that row and select **Delete**.
   - Confirm the deletion in the dialog so `created_at` no longer has a TTL policy attached.

3. **Create the Target TTL Policy on `{{ttl_field}}`**
   - Click **Create policy** at the top of the **TTL policies** section.
   - In the **Collection group** field, enter `{{collection_name}}`.
   - In the **Timestamp field** field, enter `{{ttl_field}}`.
   - Click **Create** to save the new TTL policy.

## Verify Before Submitting

1. **Confirm the Active TTL Policy in `{{database_id}}`**
   - On **Firestore** > **Databases** > `{{database_id}}` > **Time-to-live (TTL)**, verify that **TTL policies** lists a policy with:
     - **Collection group**: `{{collection_name}}`
     - **Timestamp field**: `{{ttl_field}}`
     - **Status**: **Creating** or **Active** (you do not need to wait for **Creating** to transition to **Active**).
   - Confirm that the old policy for `created_at` (and any other unintended TTL policies) is no longer listed.
