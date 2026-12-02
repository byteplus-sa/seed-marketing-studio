# Managed Virtual Portraits

Use a managed asset when the user selects one or the operation specifically requires one. A direct image or video reference uses the selected tool's upload flow.

1. For an existing asset, check its status, media type and project. Bind the active asset to the supported role.
2. For a new ModelArk Virtual Portrait of an invented character, upload the approved three-panel character sheet unchanged as one source image for one subject per group. The panels show three views of the same character. Where available, call `ark_asset_create` with the subject and source files in the format the tool accepts. Reuse an existing group ID when appropriate.
3. Wait for an active result before binding `asset://<asset_id>`. Record the asset ID, project, source hashes and binding order for the production. Use the binding position in the creative prompt.

Delete assets or groups only on an explicit user request. Inspect the exact target first. Deleting a non-empty group also deletes its assets. Show the group and its affected assets and obtain explicit confirmation of that deletion before proceeding.

Existing valid registrations remain reusable. A changed source needs a new asset. If the provider rejects the sheet, report the exact error and stop. Do not silently process or replace the sheet.

```json
{
  "subject": "exact character name",
  "route": "virtual_portrait",
  "group_id": "group id or null",
  "assets": [
    {
      "asset_id": "asset-...",
      "view": "three-panel character sheet",
      "source_path": "relative path or null",
      "source_sha256": "hex or null",
      "status": "Active",
      "registered_at": "ISO-8601"
    }
  ],
  "project_name": "ModelArk project the assets belong to"
}
```
