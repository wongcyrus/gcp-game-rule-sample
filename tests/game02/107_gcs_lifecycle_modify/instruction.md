# Cloud Storage Lifecycle Transition Rules

## Diagnosis
Bucket `{{bucket_name}}` in region `{{gcp_region}}` of project `{{project_id}}` has **Object Versioning** enabled, but its **Object Lifecycle Management** policy is incomplete and misconfigured:
- The existing storage-class transition rule waits **90 days** before moving objects to **Nearline** storage, rather than the required **30 days**.
- There is **no** lifecycle rule to clean up **noncurrent object versions**, causing superseded object versions to accumulate indefinitely.

## Step-by-Step Guide (Google Cloud Console)

1. **Open the Cloud Storage Bucket Lifecycle Page**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Cloud Storage** > **Buckets** (or search for **Cloud Storage** in the top search bar).
   - Click on bucket `{{bucket_name}}` (in location `{{gcp_region}}`) to open the **Bucket details** page.
   - Select the **Lifecycle** tab to view the current lifecycle rules.

2. **Update the Nearline Transition Rule to 30 Days**
   - Locate the existing rule with action **Set storage class to Nearline** and condition **Age: 90 days**.
   - Click the **Edit** (pencil) icon on that rule row (or delete the outdated rule and click **Add a rule**).
   - Under **Select an action**, confirm **Set storage class to Nearline** is selected and click **Continue**.
   - Under **Select object conditions**, select **Age** and set the value to `30` days (ensure no conflicting condition restricts it to noncurrent versions only).
   - Click **Continue** and then **Save** (or **Create**) to apply the updated 30-day Nearline transition rule.

3. **Add a Rule to Delete Noncurrent Versions Older Than 90 Days**
   - On the **Lifecycle** tab of bucket `{{bucket_name}}`, click **Add a rule**.
   - Under **Select an action**, choose **Delete object** and click **Continue**.
   - Under **Select object conditions**, check **Days since becoming noncurrent** (leave **Age** unchecked so live objects are not deleted).
   - Enter `90` in the **Days since becoming noncurrent** field.
   - Click **Continue**, review the rule summary, and click **Create** to save the rule.

## Verify Before Submitting

1. **Confirm Lifecycle Rules on `{{bucket_name}}`**
   - On **Cloud Storage** > **Buckets** > `{{bucket_name}}` > **Lifecycle**, verify that exactly two lifecycle rules are active:
     - **Rule 1**: Action **Set storage class to Nearline** when **Age** is `30` days.
     - **Rule 2**: Action **Delete object** when **Days since becoming noncurrent** is `90` days.
   - Confirm the outdated **90-day** Nearline transition rule is no longer present.

2. **Confirm Object Versioning Remains Enabled**
   - Select the **Protection** tab on bucket `{{bucket_name}}` and confirm **Object versioning** shows **On** (enabled).
