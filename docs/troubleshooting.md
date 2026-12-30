# Troubleshooting log

Every problem hit during the build: what broke, why, and how it was fixed.

| Date | Phase | Problem | Cause | Fix |
|---|---|---|---|---|
| 2026-10-21 | 0 | `brew install terraform` found no formula | Terraform is no longer in Homebrew's core list | Installed from HashiCorp's tap: `brew tap hashicorp/tap` then `brew install hashicorp/tap/terraform` |
| 2026-10-22 | 0 | `brew install azure-cli` failed: "Command Line Tools does not support macOS 14" | Apple Command Line Tools were outdated for the installed macOS | Removed and reinstalled them (`sudo rm -rf /Library/Developer/CommandLineTools`, `sudo xcode-select --install`), then reinstalled Azure CLI 2.91.0 |
| 2026-11-09 | 1 | Azure free trial rejected the card | Card and phone already used for a previous free trial | Used a Pay-As-You-Go subscription with a $20 budget alert |
| 2026-11-09 | 1 | `az login` found no subscriptions | Account had no subscription yet | Added the Pay-As-You-Go subscription and logged in again |
| 2026-11-09 | 1 | CLI login blocked: AADSTS50076 | Azure requires MFA for sign-in | `az login --tenant <tenant-id>` and completed MFA |
| 2026-11-25 | 2 | `MissingSubscriptionRegistration` for Microsoft.Sql | New subscriptions don't have resource providers registered | `az provider register --namespace Microsoft.Sql` (plus App, Network, OperationalInsights, ManagedIdentity) |
| 2026-11-26 | 2 | `ResourceNotFound` creating the database | Used an example server name instead of the real one | Found the real name with `az sql server list` |
| 2026-11-26 | 2 | Query editor: "database not currently available" | Free serverless database auto-pauses when idle | Retried after ~1 minute while it resumed; the app retries the connection automatically |
| 2026-11-26 | 2 | Seed data failed: `Incorrect syntax near 's'` | The value `'Women's Health'` contains an apostrophe, which ends the SQL text early | Changed to `'Womens Health'` (the SQL way is to double it: `'Women''s Health'`); seed file fixed in the repo |
| 2026-12-16 | 4 | Power BI: "You can't sign in here with a personal account" | Power BI only accepts work/school (Entra) accounts | Created a read-only database user for the organisational account (`db_datareader`) and signed in with it |
| 2026-12-16 | 4 | Power BI / Query editor: "Client with IP address … is not allowed" | Home internet IP changed since the firewall rule was created | Updated the SQL server firewall rule to the new IP; long-term fix is a private endpoint (phase 5) |
| 2026-12-18 | 4 | "You haven't registered for password reset" | Self-service password reset wasn't set up for the admin account | Admin reset from Entra ID → Users → Reset password, then changed it at first sign-in and registered MFA |
| 2026-12-18 | 4 | Dashboard lost after shutting down the VM | Report wasn't saved before power-off | Rebuilt it, saved with Ctrl+S after each visual, and closed the VM with "Save the machine state" |
