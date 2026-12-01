# Agent 007 Screenshot Sleuth Review Checklist

Use this checklist for full artifact reviews or when the artifact is destined for public content.

## Screenshot Inspection

Check all visible areas:

- Browser URL bar, tabs, bookmarks, profile avatar, extensions, and download shelf.
- App header, tenant selector, org selector, account name, license banner, and subscription ID.
- Left and right navigation panes, recent object lists, filters, breadcrumbs, and search fields.
- Tables, column headers, hidden side panels, hover cards, popovers, and modal dialogs.
- Shell prompt, current path, Git branch, command history, username, hostname, and terminal title.
- Taskbar, menu bar, notifications, chat popups, calendar reminders, clock, and tray icons.
- Watermarks, customer logos, case IDs, ticket numbers, asset tags, QR codes, and barcodes.
- Background windows, reflected values, screen sharing controls, and browser autofill suggestions.

## Technical Sensitive Data

Redact or generalize:

- Passwords, tokens, API keys, private keys, certificate material, cookies, auth headers.
- Public IPs, VPN endpoints, routable DNS names, admin portals, callback URLs.
- Tenant IDs, org IDs, cloud subscription IDs, account numbers, support case IDs.
- Serial numbers, license keys, hardware IDs, node IDs, disk WWNs, IQNs, NQNs, UUIDs.
- Hostnames, VM names, repository names, datastore names, job names, share names.
- Usernames, emails, phone numbers, calendar details, internal team names, customer names.
- Network diagrams showing complete topology, firewall policy, management networks, or trust boundaries.

## Logs and CLI Output

Review for:

- Commands that reveal credentials or tokens in arguments.
- Environment variables, config blocks, kubeconfigs, cloud credentials, SSH keys.
- URLs with tokens in query strings.
- Internal domains, IPs, service names, usernames, repository paths, share paths.
- Error lines that include object IDs, tenant IDs, database IDs, or customer names.
- Stack traces with filesystem paths, source repo paths, or internal package names.

## Diagrams and Network Maps

Check for:

- Real customer or site names.
- Exact WAN links, public IPs, peer IPs, VPN names, BGP ASNs when customer-specific.
- Firewall zones, security controls, jump host locations, management VLANs.
- Backup immutability, repository, credential, and key-management details.
- Excessive topology detail not needed for the audience.

## PDFs and Reports

Check:

- Cover page, footer, watermark, metadata, author name, customer name, and file path.
- Embedded images that contain unredacted screenshots.
- Appendices with raw exports or diagnostic bundles.
- Tables that contain asset names, serial numbers, or user information.
- Comments, tracked changes, hidden text, and document properties when editing source files is possible.

## Evidence Quality Questions

For every artifact, answer:

1. What exact claim does this prove?
2. Is the artifact direct evidence or only supporting context?
3. Does it show cause, effect, timeline, validation, or only a symptom?
4. What is missing if someone challenges the conclusion?
5. Can the same point be shown with less sensitive detail?
6. Should this be in the main body, appendix, or discarded?
