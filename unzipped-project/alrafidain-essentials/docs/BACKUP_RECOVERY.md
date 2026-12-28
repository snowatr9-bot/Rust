# Backup and recovery
* Data: stop the application (STOP.bat), then copy the whole `snowfx-data` folder. Restore by putting the folder back while stopped.
* After restoring, open the audit page and verify the audit chain and evidence hashes.
* Code: keep the original zip. MANIFEST_SHA256.txt lists file hashes.
