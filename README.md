sa-graylog
===========

[![CI](https://github.com/softasap/sa-graylog/actions/workflows/ci.yml/badge.svg)](https://github.com/softasap/sa-graylog/actions/workflows/ci.yml)

Ansible role that installs the Graylog server (`graylog-server`) from the
official graylog.org repository. The role is intentionally **minimal**:
install the server package and write the two REQUIRED `server.conf`
properties (`password_secret` + `root_password_sha2`). The backing
datastore is provisioned **externally** — see [Datastore](#datastore).

Basic:

```
  roles:
    - {
        role: "sa-graylog",
        graylog_api_domain: "graylog.example.com",
        graylog_secret: Srq1IiuBwXrTwiw78dJBeLvWd4CbHYCOoO0NL4i74QWOImZqvbUzaD5PisTcP2aJ,
        graylog_admin_password_sha256: daa35e4f1a0e43def76e13a948cbda05be2569901fa0c6d5d6342fb2bdc85028 #admin!
      }
```

Advanced:

```
  roles:
    - {
        role: "sa-graylog",
        graylog_api_domain: "graylog.example.com",
        option_install_java: false,
        option_nginx_frontend: false,
        graylog_secret: Srq1IiuBwXrTwiw78dJBeLvWd4CbHYCOoO0NL4i74QWOImZqvbUzaD5PisTcP2aJ,
        graylog_admin_password_sha256: daa35e4f1a0e43def76e13a948cbda05be2569901fa0c6d5d6342fb2bdc85028 #admin!
      }
```

> **Security note:** `graylog_secret` and `graylog_admin_password_sha256`
> above are the legacy published defaults. `graylog_secret` must be a
> unique >= 64-char value (generate with `pwgen -N 1 -s 96`) and the admin
> password hash must be your own (`echo -n '<pw>' | sha256sum`). Override
> both in production.

Version
-------

The role tracks the official graylog.org repository via `graylog_version`
(default **7.2** — the current upstream major, latest point release
resolved from the repo at install time; 7.2.3 at the time of writing).
The legacy role pinned Graylog **3.1** (Java 8 + Elasticsearch 6.x OSS);
both are discontinued and this port bumped to **7.2** / Java 21.

Datastore (external)
--------------------

Graylog's backing datastore changed across majors and is **not** installed
by this role:

* **MongoDB** — still REQUIRED by Graylog 6/7 as the metadata/config store
  (compat matrix: 5.0.7+ for Graylog 6.x, 7.x for Graylog 7.x). Provision
  with `softasap.sa-mongo` or externally.
* **Message/index store** — Graylog 5+ dropped self-managed Elasticsearch
  6.x OSS (what the legacy `option_install_elastic_search` installed) in
  favor of **Graylog Data Node** (`graylog-datanode`, an OpenSearch-based
  managed store) or self-managed **OpenSearch**. Install `graylog-datanode`
  (or OpenSearch) alongside the server.

Because the datastore is external, the role does **not** start
`graylog-server` — it only enables the unit. Start it once MongoDB + Data
Node are reachable:

```
sudo systemctl start graylog-server
sudo systemctl --type=service --state=active | grep graylog
```

Role variables
--------------

| Variable | Default | Notes |
|---|---|---|
| `graylog_version` | `"7.2"` | Repo component + `graylog-<ver>-repository_latest.{deb,rpm}` |
| `graylog_api_domain` | `SET` | Public hostname (used by the optional nginx frontend) |
| `graylog_plugin_path` | `/usr/share/graylog-server/plugin` | Extra plugin drop dir |
| `graylog_secret` | (legacy default) | `password_secret`, >= 64 chars — override |
| `graylog_admin_password_sha256` | (legacy "admin!") | `root_password_sha2` — override |
| `graylog_properties` | `password_secret` + `root_password_sha2` | Extra `server.conf` lines to patch |
| `graylog_nginx_properties` | `http_external_uri` | Applied only when `option_nginx_frontend` |
| `graylog_plugins` | `[]` | Extra non-bundled plugins `{name,url}` |
| `option_install_java` | `false` | Install a system JRE (Java 21). Graylog 6/7 bundle their own JVM, so this is usually unneeded |
| `option_nginx_frontend` | `false` | Reverse-proxy the web UI (:80 -> :9000) via nginx |
| `graylog_java_package` | family-mapped | JRE package when `option_install_java` |

Removed in this port (documented deltas)
----------------------------------------

* `option_install_elastic_search` / `tasks_elastic_search.yml` — Elasticsearch
  6.x OSS is EOL and unsupported by Graylog >= 5. The message store is now
  Data Node / OpenSearch (see [Datastore](#datastore)).
* `java_version: 8` — Graylog 6/7 require Java 21; the role no longer
  installs a JVM by default (the package bundles one).
* `graylog_plugins` default dropped the Graylog 2.x-era
  `graylog-plugin-mongodb-profiler` jar.
* `web_endpoint_uri` (nginx property) renamed to `http_external_uri`.

Requirements
------------

* Debian/Ubuntu (jammy/noble, bookworm/trixie) or RHEL-family (EL 9).
  Graylog ships official DEB/RPM packages only — Alpine (musl) is
  unsupported. `uuid-runtime` is pulled in automatically by the package.
* Ansible >= 2.18.

## Migration notes

### From 2.2.0

- `option_install_elastic_search` — removed. Graylog 5+ dropped self-managed Elasticsearch 6.x; deploy a Graylog Data Node or OpenSearch instead.
