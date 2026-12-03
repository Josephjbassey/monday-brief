# Running InterSystems Supply Chain Orchestrator CE + SCO Workbench: 4 Practical Gotchas

While setting up the **Holiday Rush Supply Chain** challenge (`containers.intersystems.com/intersystems/supplychainorchestrator-community:2026.1-1.7.3` + `webgateway:2026.1` + `sco-workbench`), we hit four small gotchas that can save other builders time:

## 1. `./external` Bind-Mount Ownership (`51773:51773`)
`docker-compose.yml` mounts `./external:/external` with `ISC_DATA_DIRECTORY=/external/dur`. Make sure `./external` is writable by UID/GID `51773` (`irisowner`) before starting the container.

## 2. `HTTP 401` on Port `52773` / Expired Passwords
If Atelier or the Management Portal returns `401` on first boot, unexpire passwords in `%SYS` and verify `SuperUser` matches `SCO_USER` in `sco-workbench/.env`:

```objectscript
do ##class(Security.Users).UnExpireUserPasswords("*")
```

## 3. `webgateway` Starting Before `sco` Is Healthy
On a cold start or restart, if `webgateway` starts while `sco` is still `health: starting`, Apache may fail to bind to `LOCAL` (`Error Code: 11` in `CSP.log`). Once `sco` reports `(healthy)`, restarting `webgateway` brings port `52773` right up:

```bash
docker restart webgateway
```

## 4. Loading CrunchCo CSVs into `SC_Data`
`setup.sh` starts SCO and Workbench, but does not load `dataset/*.csv`. SCO Workbench includes an official loader (`POST /api/sample-data/load`) that resolves `INFORMATION_SCHEMA.TABLES` and `INFORMATION_SCHEMA.COLUMNS`, orders files by foreign keys, and skips duplicate `uid`s.

Note that several CrunchCo CSV headers (such as `id` / `bomid`, `LocationId`, `UoM`, `State`, `Zip`) differ from `SC_Data` column names (`uid`, `siteLocationId`, `quantityUom`, `stateProvince`, `postalCode`), which Workbench surfaces in `ignoredHeaders`.
