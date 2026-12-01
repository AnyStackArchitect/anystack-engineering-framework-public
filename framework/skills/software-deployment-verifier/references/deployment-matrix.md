# Deployment verification matrix

Use applicable rows.

| Area | Proof |
| --- | --- |
| Artifact identity | version + SHA/tree + checksum/digest |
| Clean install | documented steps on clean environment |
| Prerequisites | missing dependency test / prerequisite detection |
| Startup | service stays running, correct exit on fatal error |
| Ports | intended listeners only |
| Browser/API | primary deployed flows |
| Restart | state and service survive restart |
| Upgrade | prior supported version -> candidate |
| Backup | artifact created from correct state |
| Restore | clean restore and data/config verification |
| Container | build, run, push digest, pull, rerun smoke |
| Static site | live deployed content and links verified |
| Security controls | no undocumented disabling of SELinux/firewall/TLS |
| Docs | commands match the artifact actually tested |
