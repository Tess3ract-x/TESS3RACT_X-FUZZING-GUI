#!/usr/bin/env python3
"""
tesss3ract-x-Vhost v5.0 STANDALONE — single-file authorized WAPT console.
FILE HUNTER PRO intelligence is INLINED below (no pathbank.py needed).

New in v4 (vs v3):
  [NEW]     Wordlist manager — pick several wordlists, merged or sequential runs.
  [NEW]     Settings persistence (~/.tesss3ract/config.json) — last session reloads.
  [FIX]     Smart URLs — default :443/:80 dropped; scheme taken from the pasted URL.
  [NEW]     In-process fuzz engine (Path + Vhost, no ffuf) — adaptive concurrency,
            dedup, baseline filter, req/s + ETA. ffuf mode retained as alternative.
  [PERF]    Retry only stale keep-alive connections (timeouts no longer doubled),
            cached soft-404 baselines, batched UI writes, deduped results table.

New in v3 (vs v2):
  [IMPORT]  FILE HUNTER PRO v5.3.0 intelligence via pathbank.py:
            1000-path bank, 28 secret/content signatures, category + risk model,
            triple soft-404 baseline with token-Jaccard similarity filtering.
  [NEW]     Deep Scan  — internal same-origin path discovery w/o ffuf,
            verdict scoring (CRITICAL/HIGH/MEDIUM/LOW/OPEN/BLOCKED).
  [NEW]     403 Bypass — 22 path-mutation techniques + ACL header probes.
  [NEW]     Wildcard-vhost detection (3-sample similarity baseline).
  [NEW]     DoH DNS (dns.google / cloudflare, A + CNAME) with local fallback.
  [NEW]     Results tab (sortable treeview) + CSV / JSON export.
  [PERF]    Keep-alive connection pool (thread-local) — TLS sessions reused
             instead of one handshake per request; retry-once on stale conn.
   [PERF]    Configurable worker pools, incremental render every N results.

New in v5:
  [FIX]     Target base paths are preserved: https://host/app fuzzes /app/FUZZ.
  [NEW]     Persistent extension defaults for path fuzzing, normalized for both engines.
  [FIX]     Body-aware baselines, result delivery, CSV escaping, Host/SNI handling,
            input validation, bounded concurrency, and path-aware deep/bypass scans.

New in v5.1:
  [FIX]     ffuf -e flag: stripped dots so ffuf receives "php,html" not ".php,.html".
  [FIX]     SIGS regex #1093: "#(0, 3)" was literal chars, now "#{1,3}" matches headings.
  [FIX]     Wordlist paths with spaces: auto-symlink to temp dir before passing to ffuf.
  [FIX]     _scheme_for: common HTTP ports (8080/8000/3000/5000/8888/9000) no longer
            misidentified as HTTPS, preventing failed TLS handshakes.
  [FIX]     In-process ETA: only shown when feed is done (total known), else word count.
  [FIX]     Windows pause: warns that ffuf pause requires in-process engine.
  [FIX]     Spoof header dedup: no duplicate X-Forwarded-For/X-Originating-Ip.
  [FIX]     Deep scan paths: display full path (base_path + relative) in console.
  [FIX]     Merged wordlist temp files: cleaned up after ffuf run.
  [FIX]     ffuf binary check: verifies ffuf exists on PATH before launching.

New in v5.2:
  [FIX]     ffuf gets the ORIGINAL wordlist path, spaces included. The command is
            executed as an argv list — never through a shell — so spaces were never
            actually a problem. The temp-copy indirection is removed (it also broke
            when two wordlists shared a basename: wordlists-master/iis.txt and
            seclists/iis.txt both became tmp/iis.txt, one overwriting the other).
  [FIX]     Path mode no longer sends a redundant "-H Host:" when the target already
            is the hostname — ffuf derives Host from the URL, matching manual runs.
            Host is still pinned when the target is an IP with a Hostnames override,
            and always in vhost mode.
  [NEW]     Console prints the ffuf command shell-quoted, so paths with spaces
            copy-paste cleanly into a terminal (display only).
  [FIX]     Default -mc now includes 302/401/403: 200-299,301,302,307,401,403,405,500.

New in v5.3:
  [FIX]     -w now receives the BARE wordlist path (e.g. -w '/path with spaces/iis.txt').
            FUZZ is ffuf's default keyword, so the explicit ':FUZZ' suffix was
            redundant. It is auto-appended ONLY when the path itself contains a
            colon (e.g. C:/lists/iis.txt), where ffuf would otherwise misread the
            tail of the path as the keyword.

New in v5.4:
  [FIX]     ffuf result display: words are now derived from the result URL (the

            authoritative field). Some ffuf builds (2.1.0-dev) emit internal hex
            ids in the JSON "input" field, which made every result show as
            "322487b4" instead of the real path like "account/login".
  [FIX]     ffuf mode with 'Spoof IP headers' ON sends only X-Forwarded-For
            (matches manual reference runs). Unchecked = no headers at all.
            In-process probes/deep/bypass keep the wider header set.

New in v5.5-live:
  [NEW]     ffuf matches are parsed from stdout and rendered live during fuzzing;
            final JSON import remains as a consistency pass with duplicate output suppressed.
  [FIX]     The existing spoof checkbox now sends an explicit three-header loopback
            profile in authorized labs: X-Forwarded-For, X-Originating-IP, X-Real-IP.

New in v6.0 "neo-ui" — FULL UI OVERHAUL (no engine logic changed, every feature kept):
  [UI]      Complete visual redesign — modern flat dark theme (clam base) with an
            accent system, card-grouped sections, a header bar with an AUTHORIZED-ONLY
            badge, consistent padding/typography, and row-striped tables.
  [UI]      Dark / Light theme toggle (persisted) — ☾/☀ button, live re-style.
  [NEW]     Live telemetry row — real progress bar + stat cards (requests, req/s,
            found, filtered, errors), driven by parsing the existing status feed
            (engine untouched).
  [NEW]     Results toolbar — instant text search + verdict filter dropdown that
            hide/show rows without losing data.
  [NEW]     Right-click result menu — Copy path · Copy as cURL · Open in browser ·
            Copy whole row. Double-click a row for a full detail popup.
  [NEW]     Recent-target dropdown (persisted, last 12) for one-click re-targeting.
  [NEW]     Keyboard shortcuts — F5 Deep Scan, F6 Path Fuzz, F7 Vhost Fuzz,
            Esc Stop, Space Pause/Resume, Ctrl+L clear console, Ctrl+F focus search.
  [NEW]     Hover tooltips on every action button and option.
  [NEW]     Console autoscroll toggle + "Copy console" button.
  [KEEP]    Every v5.5 engine path (ports/certs/probe/map/deep/403-bypass/
            vhost+path fuzz/DNS, in-process & ffuf) is byte-for-byte unchanged.

Run:  python3 tesss3ract-x-Vhost-v6.py   (needs python3-tk on Kali)
Target box accepts:  192.168.1.1  or  https://host.example.com:7443/
Only for targets you are authorized to test.
"""
import concurrent.futures as cf
import csv
import errno
import http.client
import json

import os
import queue
import random
import re
import shlex
import signal
import socket
import ssl
import string
import subprocess
import threading
import time
import tkinter as tk
import urllib.parse
import urllib.request
from tkinter import ttk, filedialog, messagebox, simpledialog

# ------------------------------------------------------- FILE HUNTER PRO v5.3.0 intelligence (inlined)
# 1000 paths + 28 content signatures + 11 categories + 5 risk tiers.
# Generated from pathbank.py by _merge_standalone.py — do not edit by hand.
ALL_PATHS = [
"swagger.json",
"swagger.yaml",
"openapi.json",
"openapi.yaml",
"swagger-ui/",
"api-docs",
"v2/api-docs",
"v3/api-docs",
".git/config",
".git/HEAD",
".git/COMMIT_EDITMSG",
".git/index",
".git/packed-refs",
".git/refs/heads/master",
".git/refs/heads/main",
".gitignore",
".gitmodules",
".env",
".env.local",
".env.production",
".htaccess",
".htpasswd",
"web.config",
"httpd.conf",
"nginx.conf",
"apache2.conf",
"phpinfo.php",
"info.php",
"php.php",
"test.php",
"debug.php",
"config.php",
"config.php.bak",
"config.inc.php",
"configuration.php",
"settings.php",
"sites/default/settings.php",
"wp-config.php",
"wp-config.php.bak",
"wp-config.old",
"artisan",
"composer.json",
"composer.lock",
"package.json",
"package-lock.json",
"yarn.lock",
".npmrc",
"requirements.txt",
"setup.py",
"Pipfile",
"Pipfile.lock",
"manage.py",
"settings.py",
"local_settings.py",
"Gemfile",
"Gemfile.lock",
".bundle/config",
".ssh/config",
"api/config",
"Dockerfile",
"docker-compose.yml",
"docker-compose.yaml",
".dockerignore",
".travis.yml",
".circleci/config.yml",
"config.yml",
"config.yaml",
"Jenkinsfile",
".github/workflows/main.yml",
"kubernetes.yml",
"k8s.yml",
"deployment.yml",
"terraform.tfvars",
"terraform.tfstate",
".terraform/terraform.tfstate",
"credentials.json",
"config/credentials.json",
"service-account.json",
"gcloud.json",
"aws.json",
".aws/credentials",
"id_rsa",
"id_rsa.pub",
"id_ed25519",
"id_ecdsa",
".ssh/id_rsa",
"backup.sql",
"dump.sql",
"backup.sql.gz",
"database.sql",
"db.sql",
"db_backup.sql",
"data.sql",
"www.zip",
"www.tar",
"www.tgz",
"site.zip",
"site.tar",
"site.tgz",
"website.zip",
"website.tar",
"website.tgz",
"html.zip",
"html.tar",
"html.tgz",
"public.zip",
"public.tar",
"public.tgz",
"error.log",
"logs/error.log",
"storage/logs/error.log",
"access.log",
"logs/access.log",
"storage/logs/access.log",
"debug.log",
"logs/debug.log",
"storage/logs/debug.log",
"app.log",
"storage/logs/laravel.log",
"admin/",
"administrator/",
"dashboard/",
"admin/login",
"administrator/login",
"dashboard/login",
"admin/index.php",
"administrator/index.php",
"dashboard/index.php",
"wp-admin/",
"phpmyadmin/",
"pma/",
"db/",
"mysql/",
"adminer.php",
"dbadmin/",
"api/",
"admin/api",
"administrator/api",
"graphql",
"graphql?query={__schema{types{name}}}",
"graphiql",
"playground",
"wp-json/wp/v2/users",
"xmlrpc.php",
"sites/default/files/",
"server-status",
"server-info",
".well-known/security.txt",
".windsurf/rules/security.md",
".devin/rules/security.md",
".well-known/acme-challenge/",
"crossdomain.xml",
"robots.txt",
"sitemap.xml",
"humans.txt",
".DS_Store",
"thumbs.db",
"web.xml",
"applicationContext.xml",
"config.json",
".continue/config.json",
".docker/config.json",
"database.yml",
"database.yaml",
"config/database.yml",
"secrets.yml",
"config/secrets.yml",
"config/secrets.yaml",
"secrets.json",
"config/secrets.json",
"private.key",
"server.key",
"private.pem",
"health",
"api/health",
"actuator/health",
"api/status",
"status",
"api/version",
"api/admin/users",
"api/v1/",
"api/v2/",
"actuator/info",
"actuator/metrics",
"metrics",
"api/metrics",
"docker-compose.override.yml",
"docker-compose.override.yaml",
"webpack.config.js",
"tsconfig.json",
"babel.config.js",
".eslintrc.json",
".prettierrc",
".gitattributes",
".editorconfig",
"my.cnf",
".pgpass",
"redis.conf",
"mongod.conf",
"pom.xml",
"build.gradle",
"go.mod",
"go.sum",
"Cargo.toml",
"Cargo.lock",
".gitlab-ci.yml",
"azure-pipelines.yml",
"bitbucket-pipelines.yml",
"serverless.yml",
"serverless.yaml",
"Vagrantfile",
"terraform.tfstate.backup",
"README.md",
".claude/commands/README.md",
".warp/README.md",
"CHANGELOG.md",
"docs/changelog.md",
"CHANGELOG.mdx",
"LICENSE",
"Makefile",
"Procfile",
"supervisord.conf",
".kube/config",
"database.ini",
".netrc",
"composer.auth.json",
"healthcheck",
"info",
"ping",
"login",
"register",
"forgot",
"otp",
"2fa",
"mfa",
"callback",
"webhook",
"hook",
"export",
"import",
"upload",
"search",
"query",
"filter",
"sort",
"order",
"limit",
"page",
"offset",
"cursor",
"token",
"refresh",
"auth",
"saml",
"oauth",
"openid",
"redirect",
".gitkeep",
".helmignore",
"Chart.yaml",
"values.yaml",
"helm/",
"charts/",
".vault_token",
"vault/",
"docker-compose.prod.yml",
"docker-compose.dev.yml",
"docker-compose.local.yml",
"wp-config-sample.php",
"wp-content/plugins/",
"wp-content/uploads/",
"wp-includes/",
"error",
"404",
"500",
"index.html",
"index.php",
"default.aspx",
"global.asax",
"WebResource.axd",
"elfinder/",
"ckeditor/",
"fckeditor/",
"tinyfilemanager.php",
"filemanager/",
"upload.php",
"connector.php",
".aws/credentials.bak",
".secret",
"secret.txt",
".git-credentials",
".git/config.bak",
".git-rewrite/",
"AGENTS.md",
"agents.md",
"docs/AGENTS.md",
"AGENT.md",
"AI_INSTRUCTIONS.md",
"AI-CONTEXT.md",
"AI_CONTEXT.md",
"LLM.md",
"LLMS.md",
"llms.txt",
"llms-full.txt",
"CLAUDE.md",
"claude.md",
".claude/CLAUDE.md",
"GEMINI.md",
"gemini.md",
".gemini/GEMINI.md",
".github/copilot-instructions.md",
".github/instructions/coding.instructions.md",
".github/instructions/testing.instructions.md",
".github/instructions/security.instructions.md",
".github/instructions/documentation.instructions.md",
".github/prompts/review.prompt.md",
".github/prompts/refactor.prompt.md",
".github/prompts/test.prompt.md",
".cursor/rules/project.mdc",
".cursor/rules/coding.mdc",
".cursor/rules/security.mdc",
".cursor/rules/testing.mdc",
".cursor/rules/documentation.mdc",
".cursor/rules/project.md",
".windsurf/rules/project.md",
".devin/rules/project.md",
".windsurf/rules/coding.md",
".devin/rules/coding.md",
".clinerules/coding.md",
".windsurf/rules/testing.md",
".devin/rules/testing.md",
".clinerules/testing.md",
".clinerules",
".cline/mcp.json",
".aider.conf.yml",
".aider.conf.yaml",
"CONVENTIONS.md",
"conventions.md",
".aider.model.settings.yml",
".continue/config.ts",
"replit.md",
"REPLIT.md",
"WARP.md",
"PROMPT.md",
"prompt.md",
"docs/prompt.md",
"PROMPTS.md",
"prompts.md",
"docs/prompts.md",
"SYSTEM_PROMPT.md",
"system-prompt.md",
"web.config.bak",
"backup.bak",
"backup~",
"site.bak",
"site.old",
"site.orig",
"website.bak",
"website.old",
"website.orig",
"www.bak",
"www.old",
"www.orig",
"public.bak",
"public.old",
"public.orig",
"html.bak",
"html.old",
"html.orig",
"app.zip",
"app.tar",
"app.tgz",
"vercel.json",
"netlify.toml",
"wrangler.toml",
"compose.yml",
"compose.yaml",
"container-compose.yml",
"terraform.tfvars.json",
"terraform.tfstate.d/production/terraform.tfstate",
"terragrunt.hcl",
".terraform.lock.hcl",
"pulumi.yaml",
"Pulumi.yaml",
"Pulumi.dev.yaml",
"Pulumi.prod.yaml",
"samconfig.toml",
"helmfile.yaml",
"kubeconfig",
"kubeconfig.yaml",
"minikube-config.json",
"firebase.json",
".firebaserc",
"amplify/.config/project-config.json",
"vendor/composer/installed.json",
"vendor/composer/autoload_classmap.php",
".devcontainer/docker-compose.yml",
"schema.graphql",
"graphql/schema.graphql",
"api/ready",
"internal/api/ready",
"internal/api/readyz",
"api/live",
"internal/api/live",
"internal/api/livez",
"internal/api/status",
"admin/api/status",
"internal/api/version",
"admin/api/version",
"internal/api/info",
"admin/api/info",
"internal/api/ping",
"admin/api/ping",
"internal/api/config",
"admin/api/config",
"internal/api/settings",
"admin/api/settings",
"internal/api/features",
"admin/api/features",
"internal/api/feature-flags",
"admin/api/feature-flags",
"internal/api/metrics",
"admin/api/metrics",
"internal/api/debug",
"admin/api/debug",
"internal/api/routes",
"admin/api/routes",
"internal/api/endpoints",
"admin/api/endpoints",
"internal/api/docs",
"admin/api/docs",
"internal/api/schema",
"admin/api/schema",
"actuator",
"actuator/health/liveness",
"actuator/health/readiness",
"actuator/configprops",
"actuator/beans",
"actuator/mappings",
"actuator/prometheus",
"actuator/loggers",
"actuator/scheduledtasks",
"actuator/caches",
"docs/admin-guide.md",
"docs/admin-guide.mdx",
"documentation/admin-guide.md",
"admin/config",
"administrator/config",
"dashboard/config",
"admin/settings",
"administrator/settings",
"dashboard/settings",
"admin/status",
"administrator/status",
"dashboard/status",
"AI.md",
"HISTORY.md",
"docs/history.md",
"HISTORY.mdx",
"ROADMAP.md",
"docs/roadmap.md",
"ROADMAP.mdx",
"ARCHITECTURE.md",
"docs/architecture.md",
"ARCHITECTURE.mdx",
".claude/settings.json",
".claude/settings.local.json",
".gemini/settings.json",
"config/application.yml",
"config/application.yaml",
"config/application.properties",
"config/bootstrap.yml",
"config/bootstrap.yaml",
"appsettings.json",
"appsettings.Development.json",
"appsettings.Production.json",
"applicationHost.config",
"application.tar.gz",
"application.tar.bz2",
"application.tar.xz",
"application.copy",
"config.tar.gz",
"config.tar.bz2",
"config.tar.xz",
"config.copy",
"configuration.tar.gz",
"configuration.tar.bz2",
"configuration.tar.xz",
"configuration.copy",
"drizzle.config.ts",
"sequelize.config.js",
"ormconfig.json",
"vite.config.js",
"vite.config.ts",
"next.config.js",
"next.config.mjs",
".svn/entries",
".svn/wc.db",
".svn/format",
".hg/hgrc",
".hg/requires",
".hg/dirstate",
".bzr/branch/branch.conf",
".bzr/checkout/dirstate",
".git/ORIG_HEAD",
".git/FETCH_HEAD",
".git/logs/HEAD",
".git/logs/refs/heads/main",
".git/logs/refs/heads/master",
".git/config.worktree",
".git/info/refs",
".git/info/exclude",
".git/objects/info/packs",
".git/shallow",
".cursorrules",
".cursorignore",
".windsurfrules",
".roomodes",
".aiderignore",
".continueignore",
".replit",
".git/description",
".git/hooks/pre-commit",
".git/hooks/post-commit",
"config/credentials.yml",
"config/credentials.yaml",
"config/master.key",
"config/credentials.yml.enc",
".git/MERGE_MSG",
".git/index.lock",
".git/refs/remotes/origin/master",
".git/refs/remotes/origin/main",
".config/git/ignore",
".git/modules/config",
"public/.htaccess",
"config/.htpasswd",
"config/web.config",
"conf/httpd.conf",
"conf/nginx.conf",
"conf/apache2.conf",
"public/phpinfo.php",
"public/info.php",
"public/php.php",
"public/test.php",
"public/debug.php",
"config/configuration.php",
"wordpress/wp-config.php",
"backups/wp-config.php.bak",
"backups/wp-config.old",
"app/artisan",
"app/composer.json",
"app/composer.lock",
"app/package.json",
"app/package-lock.json",
"app/yarn.lock",
"config/.npmrc",
"requirements-dev.txt",
"app/setup.py",
"app/Pipfile",
"app/Pipfile.lock",
"app/manage.py",
"project/settings.py",
"project/local_settings.py",
"app/Gemfile",
"app/Gemfile.lock",
"docker/Dockerfile",
"config/.dockerignore",
".travis.yaml",
"jenkins/Jenkinsfile",
".github/workflows/main.yaml",
"kubernetes.yaml",
"k8s.yaml",
"deployment.yaml",
"config/terraform.tfvars",
"config/terraform.tfstate",
"config/.terraform/terraform.tfstate",
"app/service-account.json",
"config/gcloud.json",
"app/aws.json",
"config/.aws/credentials",
"home/.ssh/id_rsa",
"home/.ssh/id_rsa.pub",
"home/.ssh/id_ed25519",
"home/.ssh/id_ecdsa",
"backup/.ssh/id_rsa",
"backups/database.sql",
"backups/data.sql",
"logs/app.log",
"logs/laravel.log",
"wordpress/wp-admin/",
"admin/phpmyadmin/",
"admin/pma/",
"admin/db/",
"admin/mysql/",
"admin/adminer.php",
"admin/dbadmin/",
"api/graphiql",
"api/playground",
"wp-json/wp/v3/users",
"app/xmlrpc.php",
"apache/server-status",
"apache/server-info",
"public/crossdomain.xml",
"public/robots.txt",
"public/sitemap.xml",
"public/humans.txt",
"public/.DS_Store",
"public/thumbs.db",
"WEB-INF/web.xml",
"WEB-INF/applicationContext.xml",
"config/private.key",
"app/server.key",
"config/private.pem",
"api/version/",
"internal/api/admin/users",
"management/actuator/info",
"config/webpack.config.js",
"config/tsconfig.json",
"config/babel.config.js",
"app/.eslintrc.json",
"app/.prettierrc",
"app/.gitattributes",
"config/.editorconfig",
"etc/mysql/my.cnf",
"home/.pgpass",
"etc/redis/redis.conf",
"etc/mongod.conf",
"app/pom.xml",
"app/build.gradle",
"app/go.mod",
"app/go.sum",
"app/Cargo.toml",
"app/Cargo.lock",
".gitlab-ci.yaml",
"azure-pipelines.yaml",
"bitbucket-pipelines.yaml",
"vagrant/Vagrantfile",
"backups/terraform.tfstate.backup",
"docs/LICENSE",
"build/Makefile",
"deploy/Procfile",
"etc/supervisord.conf",
"config/.kube/config",
"app/database.ini",
"config/.netrc",
"config/composer.auth.json",
"health-check",
"info/",
"ping/",
"login/",
"register/",
"forgot/",
"otp/",
"2fa/",
"mfa/",
"callback/",
"webhook/",
"hook/",
"export/",
"import/",
"upload/",
"search/",
"query/",
"filter/",
"sort/",
"order/",
"limit/",
"page/",
"offset/",
"cursor/",
"config/token",
"refresh/",
"auth/",
"saml/",
"oauth/",
"openid/",
"redirect/",
"storage/.gitkeep",
"config/.helmignore",
"Chart.yml",
"values.yml",
"deploy/helm/",
"deploy/charts/",
"config/.vault_token",
"admin/vault/",
"wordpress/wp-config-sample.php",
"error/",
"404/",
"500/",
"public/index.html",
"public/index.php",
"public/default.aspx",
"app/global.asax",
"aspnet_client/WebResource.axd",
"filemanager/elfinder/",
"assets/ckeditor/",
"assets/fckeditor/",
"admin/tinyfilemanager.php",
"admin/filemanager/",
"admin/upload.php",
"admin/connector.php",
"config/.aws/credentials.bak",
"config/.secret",
"config/secret.txt",
"config/.git-credentials",
"AGENT.mdx",
"AI_INSTRUCTIONS.mdx",
"AI-CONTEXT.mdx",
"AI_CONTEXT.mdx",
"LLM.mdx",
"docs/llms-full.txt",
".github/copilot-instructions.mdx",
".github/instructions/coding.instructions.mdx",
".github/instructions/testing.instructions.mdx",
".github/instructions/security.instructions.mdx",
".github/instructions/documentation.instructions.mdx",
".github/prompts/review.prompt.mdx",
".github/prompts/refactor.prompt.mdx",
".github/prompts/test.prompt.mdx",
"docs/project.mdc",
"docs/coding.mdc",
"docs/security.mdc",
"docs/testing.mdc",
"docs/documentation.mdc",
"docs/.clinerules",
"docs/mcp.json",
".aider.model.settings.yaml",
"docs/config.ts",
"WARP.mdx",
"SYSTEM_PROMPT.mdx",
"system-prompt.mdx",
"backups/web.config.bak",
"backups/backup.bak",
"backups/backup~",
"config/vercel.json",
"config/netlify.toml",
"config/wrangler.toml",
"container-compose.yaml",
"config/terraform.tfvars.json",
"config/terraform.tfstate.d/production/terraform.tfstate",
"config/terragrunt.hcl",
"config/.terraform.lock.hcl",
"config/samconfig.toml",
"helmfile.yml",
"config/kubeconfig",
"kubeconfig.yml",
"config/minikube-config.json",
"config/firebase.json",
"config/.firebaserc",
"config/amplify/.config/project-config.json",
"config/vendor/composer/installed.json",
"config/vendor/composer/autoload_classmap.php",
".devcontainer/docker-compose.yaml",
"api/schema.graphql",
"api/graphql/schema.graphql",
"management/actuator",
"management/actuator/health/liveness",
"management/actuator/health/readiness",
"management/actuator/configprops",
"management/actuator/beans",
"management/actuator/mappings",
"management/actuator/prometheus",
"management/actuator/loggers",
"management/actuator/scheduledtasks",
"management/actuator/caches",
"AI.mdx",
"deploy/config/application.properties",
"config/applicationHost.config",
"config/application.copy",
"config/config.copy",
"config/configuration.copy",
"config/drizzle.config.ts",
"config/sequelize.config.js",
"config/ormconfig.json",
"config/vite.config.js",
"config/vite.config.ts",
"config/next.config.js",
"config/next.config.mjs",
".svn/text-base/entries.svn-base",
".svn/pristine/wc.db",
".svn/tmp/format",
".hg/hgrc.d/default.rc",
".hg/store/requires",
".hg/store/dirstate",
".bzr/branch/branch.conf.bak",
".bzr/checkout/dirstate.bak",
"app/.cursorrules",
"app/.cursorignore",
"app/.windsurfrules",
"app/.roomodes",
"app/.aiderignore",
"app/.continueignore",
"app/.replit",
"deploy/config/master.key",
"deploy/config/credentials.yml.enc",
"pyproject.toml",
"config/pyproject.toml",
"poetry.lock",
"app/poetry.lock",
"tox.ini",
"config/tox.ini",
"noxfile.py",
"tools/noxfile.py",
".pypirc",
"config/.pypirc",
"nuxt.config.ts",
"nuxt.config.js",
"astro.config.mjs",
"astro.config.ts",
"svelte.config.js",
"svelte.config.cjs",
"angular.json",
"config/angular.json",
"prisma/schema.prisma",
"schema.prisma",
"fly.toml",
".fly/config.yml",
"render.yaml",
".render.yaml",
"railway.json",
"railway.toml",
".github/dependabot.yml",
".github/dependabot.yaml",
"CODEOWNERS",
".github/CODEOWNERS",
"sonar-project.properties",
".sonarcloud.properties",
"sentry.properties",
".sentryclirc",
"datadog.yaml",
"conf.d/datadog.yaml",
"newrelic.yml",
"config/newrelic.yml",
"prometheus.yml",
"config/prometheus.yml",
"grafana.ini",
"conf/grafana.ini",
"consul.hcl",
"config/consul.hcl",
"vault.hcl",
"config/vault.hcl",
"nomad.hcl",
"config/nomad.hcl",
"ansible.cfg",
"config/ansible.cfg",
"inventory.ini",
"ansible/inventory.ini",
"playbook.yml",
"ansible/playbook.yml",
"salt/master",
"etc/salt/master",
"chef/client.rb",
".chef/client.rb",
"puppet.conf",
"etc/puppet/puppet.conf",
"bamboo-specs/bamboo.yml",
"bamboo.yml",
".teamcity/settings.kts",
"teamcity/settings.kts",
"buildkite.yml",
".buildkite/pipeline.yml",
".drone.yml",
"drone.yml",
".woodpecker.yml",
"woodpecker.yml",
"werf.yaml",
".werf.yaml",
"skaffold.yaml",
"deploy/skaffold.yaml",
"Tiltfile",
"deploy/Tiltfile",
"garden.yml",
"garden.yaml",
"okteto.yml",
"okteto.yaml",
"devspace.yaml",
"devspace.yml",
"Earthfile",
"build/Earthfile",
".bazelrc",
"config/.bazelrc",
"WORKSPACE",
"WORKSPACE.bazel",
"MODULE.bazel",
"module.bazel",
"CMakeLists.txt",
"cmake/CMakeLists.txt",
"meson.build",
"build/meson.build",
".buckconfig",
"config/.buckconfig",
"pants.toml",
"config/pants.toml",
"nx.json",
"config/nx.json",
"turbo.json",
"config/turbo.json",
"lerna.json",
"config/lerna.json",
"rush.json",
"common/config/rush/rush.json",
"pnpm-workspace.yaml",
"config/pnpm-workspace.yaml",
"volta.json",
"config/volta.json",
"deno.json",
"deno.jsonc",
"bun.lockb",
"app/bun.lockb",
"_routes.json",
"public/_routes.json",
".vercel/project.json",
"config/.vercel/project.json",
".netlify/state.json",
"config/.netlify/state.json",
"supabase/config.toml",
".supabase/config.toml",
"firebase-admin.json",
"config/firebase-admin.json",
"appwrite.json",
"config/appwrite.json",
"metadata/databases.yaml",
"hasura/metadata/databases.yaml",
"kong.yml",
"config/kong.yml",
"traefik.yml",
"config/traefik.yml",
"Caddyfile",
"config/Caddyfile",
"haproxy.cfg",
"config/haproxy.cfg",
"envoy.yaml",
"config/envoy.yaml",
"istio.yaml",
"deploy/istio.yaml",
"logstash.conf",
"config/logstash.conf",
"filebeat.yml",
"config/filebeat.yml",
"metricbeat.yml",
"config/metricbeat.yml",
"fluent-bit.conf",
"config/fluent-bit.conf",
"otel-collector.yaml",
"config/otel-collector.yaml",
"php-fpm.conf",
"etc/php-fpm.conf",
"uwsgi.ini",
"config/uwsgi.ini",
"gunicorn.conf.py",
"config/gunicorn.conf.py",
"Passengerfile.json",
"config/Passengerfile.json",
"rancher-compose.yml",
"rancher-compose.yaml",
"docker-bake.hcl",
"docker-bake.override.hcl",
"compose-spec.json",
"config/compose-spec.json",
"Chart.lock",
"helm/Chart.lock",
"kustomization.yaml",
"deploy/kustomization.yaml",
"terraform.rc",
".terraformrc",
"packer.pkr.hcl",
"packer.json",
"crossplane.yaml",
"deploy/crossplane.yaml",
"argocd/application.yaml",
"deploy/argocd-application.yaml",
"flux-system/gotk-components.yaml",
"deploy/flux-components.yaml",
"tekton/pipeline.yaml",
"deploy/tekton-pipeline.yaml",
"gitpod.yml",
".gitpod.yml",
"devcontainer.json",
".devcontainer/devcontainer.json",
"codespaces.json",
".devcontainer/codespaces.json",
"moon.yml",
".moon/workspace.yml",
"mise.toml",
".mise.toml",
"asdf.tool-versions",
".tool-versions",
"pre-commit-config.yaml",
".pre-commit-config.yaml",
"commitlint.config.js",
"config/commitlint.config.js",
"eslint.config.js",
"config/eslint.config.js",
"stylelint.config.js",
".stylelintrc.json",
"jest.config.js",
"config/jest.config.js",
"vitest.config.ts",
"config/vitest.config.ts",
"playwright.config.ts"
]

SIGS = [
    dict(id='pem-private', label='Private key material', sev='critical', w=72, re=re.compile('-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----', re.I)),
    dict(id='aws-id', label='AWS access key', sev='critical', w=68, re=re.compile('\\b(?:AKIA|ASIA)[A-Z0-9]{16}\\b', 0)),
    dict(id='aws-secret', label='AWS secret assignment', sev='critical', w=66, re=re.compile('(?:aws_secret_access_key|AWS_SECRET_ACCESS_KEY)\\s*[:=]\\s*["\']?[A-Za-z0-9/+=]{32,}', re.I)),
    dict(id='gcp-sa', label='GCP service account', sev='critical', w=68, re=re.compile('"type"\\s*:\\s*"service_account"[\\s\\S]{0,1200}"private_key"\\s*:', re.I)),
    dict(id='github-token', label='GitHub token', sev='critical', w=66, re=re.compile('\\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,255}\\b|\\bgithub_pat_[A-Za-z0-9_]{40,255}\\b', 0)),
    dict(id='slack-token', label='Slack token', sev='critical', w=64, re=re.compile('\\bxox[baprs]-[A-Za-z0-9-]{10,}\\b', 0)),
    dict(id='stripe-live', label='Stripe live secret', sev='critical', w=66, re=re.compile('\\bsk_live_[A-Za-z0-9]{16,}\\b', 0)),
    dict(id='google-key', label='Google API key', sev='high', w=52, re=re.compile('\\bAIza[0-9A-Za-z_-]{35}\\b', 0)),
    dict(id='sendgrid', label='SendGrid key', sev='critical', w=62, re=re.compile('\\bSG\\.[A-Za-z0-9_-]{16,}\\.[A-Za-z0-9_-]{16,}\\b', 0)),
    dict(id='npm-token', label='npm access token', sev='critical', w=62, re=re.compile('\\bnpm_[A-Za-z0-9]{30,}\\b|_authToken\\s*=\\s*[^\\s]{16,}', re.I)),
    dict(id='jwt', label='JWT-like token', sev='high', w=44, re=re.compile('\\beyJ[A-Za-z0-9_-]{8,}\\.[A-Za-z0-9_-]{8,}\\.[A-Za-z0-9_-]{8,}\\b', 0)),
    dict(id='db-uri', label='Credentialed database URI', sev='critical', w=64, re=re.compile('(?:mongodb(?:\\+srv)?|postgres(?:ql)?|mysql|redis|mssql)://[^\\s:@/]+:[^\\s@/]+@', re.I)),
    dict(id='generic-secret', label='Secret/password assignment', sev='high', w=46, re=re.compile('(?:^|[\\n\\r])\\s*(?:DB_PASSWORD|DATABASE_PASSWORD|SECRET_KEY|APP_KEY|JWT_SECRET|ENCRYPTION_KEY|MASTER_KEY|CLIENT_SECRET|API_SECRET|MAIL_PASSWORD|SMTP_PASSWORD|ROOT_PASSWORD|ADMIN_PASSWORD)\\s*[:=]\\s*["\']?[^\\s"\'<>]{8,}', re.I | re.M)),
    dict(id='oauth-secret', label='OAuth client secret', sev='high', w=48, re=re.compile('["\']?(?:client_secret|clientSecret)["\']?\\s*[:=]\\s*["\'][^"\']{8,}["\']', re.I)),
    dict(id='docker-auth', label='Docker registry auth', sev='high', w=50, re=re.compile('"auths"\\s*:\\s*\\{[\\s\\S]{0,1200}"auth"\\s*:\\s*"[A-Za-z0-9+/=]{12,}"', re.I)),
    dict(id='git-config', label='Exposed Git configuration', sev='high', w=47, re=re.compile('\\[core\\][\\s\\S]{0,500}repositoryformatversion|\\[remote\\s+"origin"\\]', re.I)),
    dict(id='git-head', label='Exposed Git HEAD', sev='high', w=42, re=re.compile('^ref:\\s+refs/(?:heads|remotes)/', re.M)),
    dict(id='sql-dump', label='SQL dump/schema', sev='high', w=45, re=re.compile('(?:-- MySQL dump|PostgreSQL database dump|CREATE TABLE\\s+[`"\\[]|INSERT INTO\\s+[`"\\[])', re.I)),
    dict(id='k8s-secret', label='Kubernetes Secret', sev='critical', w=60, re=re.compile('kind:\\s*Secret[\\s\\S]{0,1000}(?:data|stringData):', re.I)),
    dict(id='phpinfo', label='phpinfo exposure', sev='high', w=48, re=re.compile('<title>phpinfo\\(\\)</title>|PHP Version\\s*</|phpinfo\\(\\)', re.I)),
    dict(id='spring-env', label='Spring environment data', sev='high', w=48, re=re.compile('"propertySources"\\s*:\\s*\\[|"activeProfiles"\\s*:', re.I)),
    dict(id='source-map', label='JavaScript source map', sev='medium', w=34, re=re.compile('"version"\\s*:\\s*3\\s*,\\s*"sources"\\s*:\\s*\\[', re.I)),
    dict(id='openapi', label='OpenAPI/Swagger document', sev='medium', w=30, re=re.compile('["\']openapi["\']\\s*:\\s*["\']3\\.|["\']swagger["\']\\s*:\\s*["\']2\\.', re.I)),
    dict(id='graphql-schema', label='GraphQL schema/introspection', sev='medium', w=30, re=re.compile('"__schema"\\s*:|\\btype\\s+Query\\s*\\{', re.I)),
    dict(id='directory-listing', label='Directory listing', sev='medium', w=28, re=re.compile('<title>Index of /|<h1>Index of /|Directory listing for', re.I)),
    dict(id='stacktrace', label='Stack trace/debug output', sev='medium', w=30, re=re.compile('(?:Traceback \\(most recent call last\\)|Exception in thread|at [\\w.$]+\\([\\w.]+:\\d+\\)|Stack trace:)', re.I)),
    dict(id='ai-instructions', label='AI agent instructions/context', sev='medium', w=27, re=re.compile('(?:^|\\n)#{1,3}\\s*(?:Agent Instructions|Claude Instructions|Gemini Instructions|System Prompt|Repository Instructions|MCP Servers?|Coding Conventions)\\b', re.I)),
    dict(id='internal-architecture', label='Internal architecture details', sev='medium', w=24, re=re.compile('(?:internal (?:service|endpoint|architecture)|production database|private network|service account|deployment topology)', re.I)),
]

CATEGORY_RULES = [
    ('ai', re.compile('(?:^|/)(?:agents?|claude|gemini|ai[_-]?(?:instructions|context)|llms?(?:-full)?|prompt|prompts|system[_-]?prompt|conventions|\\.cursor|\\.windsurf|\\.devin|\\.cline|\\.clinerules|\\.roo|\\.github/(?:copilot-instructions|instructions|prompts)|\\.aider|\\.continue|\\.amazonq|replit|warp)(?:\\.|/|$)', re.I)),
    ('vcs', re.compile('(?:^|/)(?:\\.git|\\.svn|\\.hg|\\.bzr)(?:/|$)', re.I)),
    ('secret', re.compile('(?:\\.env|credential|secret|private|token|\\.npmrc|\\.pypirc|\\.netrc|\\.git-credentials|master\\.key|auth\\.json|\\.aws/credentials)', re.I)),
    ('backup', re.compile('(?:backup|archive|dump|\\.bak$|\\.backup$|\\.old$|\\.orig$|\\.save$|~$|\\.(?:zip|tar|tgz|rar|7z|sql(?:\\.gz)?|sqlite3?|bson)$)', re.I)),
    ('cloud', re.compile('(?:terraform|terragrunt|pulumi|kube|k8s|helm|docker|compose|serverless|samconfig|cloud|firebase|amplify|wrangler|vercel|netlify)', re.I)),
    ('api', re.compile('(?:swagger|openapi|api-docs|graphql|graphiql|playground|redoc|rapidoc|schema\\.graphql|/api(?:/|$))', re.I)),
    ('monitor', re.compile('(?:actuator|metrics|prometheus|healthz?|readyz?|livez?|debug/pprof|server-status|server-info|_cluster|_cat/|phpinfo)', re.I)),
    ('admin', re.compile('(?:admin|administrator|dashboard|manager|management|console|controlpanel|cpanel|panel|portal|phpmyadmin|adminer|grafana|kibana|jenkins|vault|consul|portainer)', re.I)),
    ('log', re.compile('(?:^|/)(?:logs?|storage/logs)(?:/|$)|\\.(?:log|out|hprof)(?:\\.\\d+|\\.gz)?$', re.I)),
    ('docs', re.compile('\\.(?:md|mdx|markdown|rst|txt)$', re.I)),
    ('config', re.compile('(?:config|settings|application\\.|appsettings|web\\.config|nginx|apache|httpd|log4j|logback|tomcat|server\\.xml)', re.I)),
]

PATH_RISK = [
    (38, re.compile('(?:\\.env(?:\\.|$)|\\.git/config|\\.git-credentials|credentials|private(?:\\.|/)|master\\.key|service-account|\\.aws/credentials|\\.npmrc|\\.pypirc|\\.netrc)', re.I)),
    (32, re.compile('(?:\\.git/HEAD|\\.git/logs|wp-config|settings\\.php|config/secrets|database\\.yml|appsettings\\.(?:Production|Development)|terraform\\.tfstate|kubeconfig|\\.kube/config)', re.I)),
    (27, re.compile('(?:backup|dump|database|\\.sql|\\.sqlite|\\.db$|\\.zip$|\\.tar|\\.tgz|\\.rar$|\\.7z$|debug\\.log|heapdump|hprof)', re.I)),
    (20, re.compile('(?:actuator/(?:env|configprops|beans|mappings|heapdump)|debug/pprof|server-status|phpinfo|swagger|openapi|api-docs|graphql|admin|manager|console)', re.I)),
    (12, re.compile('(?:AGENTS\\.md|CLAUDE\\.md|GEMINI\\.md|copilot-instructions|\\.cursor/rules|\\.windsurf/rules|\\.devin/rules|\\.clinerules|CONVENTIONS\\.md|SYSTEM_PROMPT)', re.I)),
]

BANK_OK = True

APP = "TESS3RACT_X FUZZING GUI"
VER = "6.0-neo"

# ------------------------------------------------------- modern UI theme palettes
# Pure-Tkinter theming (clam base). No external deps — Kali-safe.
PALETTES = {
    "dark": {
        "bg":        "#0b0f16",  # app background (deepest)
        "surface":   "#141a24",  # cards / frames (one step up)
        "surface2":  "#1b232f",  # insets (console, tree, fields)
        "elev":      "#1f2835",  # hover / subtle elevation
        "border":    "#222c3a",  # soft, low-contrast hairline
        "fg":        "#e8eef6",  # primary text
        "muted":     "#9aa6b5",  # secondary text
        "accent":    "#5aa2ff",  # primary accent
        "accent_fg": "#07101c",
        "accent_hi": "#7cb8ff",
        "ok":        "#46c871",
        "warn":      "#e0a93a",
        "bad":       "#ff6b61",
        "live":      "#2bdcf0",
        "sel":       "#234a86",
        "stripe":    "#111722",
        "accent_soft": "#17243b",  # active-chip tint (dark)
        "chip":      "#1b232f",    # inactive chip fill
    },
    "light": {
        "bg":        "#eef1f6",
        "surface":   "#ffffff",
        "surface2":  "#f3f6fb",
        "elev":      "#e9eef6",
        "border":    "#e2e7ef",  # very soft
        "fg":        "#1f2328",
        "muted":     "#5c6673",
        "accent":    "#2f6fed",
        "accent_fg": "#ffffff",
        "accent_hi": "#4d84f2",
        "ok":        "#1a9144",
        "warn":      "#9a6700",
        "bad":       "#e5484d",
        "live":      "#0a93a3",
        "sel":       "#cfe3ff",
        "stripe":    "#f5f8fc",
        "accent_soft": "#e7f1ff",  # active-chip tint (light)
        "chip":      "#eef2f7",    # inactive chip fill
    },
}
UI_FONT = "Segoe UI"           # resolved to a real family at runtime
MONO_FONT = "Consolas"

# Authorized-lab-only request profile. Disabled unless the existing
# "Spoof IP headers" checkbox is enabled; it is not an access-control bypass.
LOOPBACK_SPOOF_HEADERS = {
    "X-Forwarded-For": "127.0.0.1",
    "X-Originating-IP": "127.0.0.1",
    "X-Real-IP": "127.0.0.1",
}

ANSI = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")
MISSION_PORTS = [443, 444, 450, 1443, 1965, 2053, 2063, 8096, 8444, 9091,
                 8080, 8081, 80, 8443, 9443, 9090, 8888, 9000]
UA = "tesss3ract-probe/5.0"
DEFAULT_EXTS = ".php,.html,.js,.json,.txt,.xml,.bak,.old,.zip,.sql,.asp,.aspx,.jsp,.env,.log,.conf,.csv"
READ_LIMIT = 300000
NOT_FOUND = ['404 not found', 'page not found', 'resource not found', 'file not found',
             'does not exist', 'could not be found', 'nothing here', 'route not found',
             'cannot be found', 'no such file', 'not_found']
FALSE_PHRASES = ['example.com', 'your_api_key', 'your-secret', 'replace_me', 'changeme',
                 'dummy', 'placeholder', 'sample value', 'example token', 'test token',
                 'documentation example']
VERDICT_COLOR = {'CRITICAL': '#ef4444', 'HIGH': '#f97316', 'MEDIUM': '#f59e0b',
                 'LOW': '#22d3ee', 'OPEN': '#34d399', 'BLOCKED': '#a78bfa'}


def _cmd_quote(cmd):
    """Shell-safe one-line display of an argv list (copy-pasteable in bash).
    Execution always uses the raw list — this is display only."""
    return " ".join(shlex.quote(c) for c in cmd)


def _wlist_arg(path):
    """-w argument for ffuf. 'FUZZ' is ffuf's DEFAULT keyword, so a bare path
    works as-is with -u .../FUZZ. An explicit ':FUZZ' is appended only when the
    path itself contains a colon (e.g. C:\\lists\\iis.txt), where ffuf would
    otherwise misread the path tail as the keyword."""
    return f"{path}:FUZZ" if ":" in path else path


def _config_path():
    home = os.path.join(os.path.expanduser("~"), ".tesss3ract", "config.json")
    try:
        os.makedirs(os.path.dirname(home), exist_ok=True)
        with open(home, "a", encoding="utf-8"):
            pass
        return home
    except OSError:
        return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            ".tesss3ract_config.json")


CONFIG_PATH = _config_path()


class _WordFeed:
    """Streaming, stop-aware wordlist reader with per-list dedup.

    Workers must call next() while holding self.lock. Lists are read lazily in
    the worker thread, so huge wordlists never block the GUI and Stop is
    checked between batches of lines.
    """

    def __init__(self, paths, stop_check):
        self.paths = [p for p in paths if os.path.isfile(p)]
        self.stop_check = stop_check
        self.lock = threading.Lock()
        self.pi = 0
        self.fh = None
        self.pos = 0
        self.seen = set()
        self.dedup_cap = 500000
        self.loaded = 0
        self.done = False
        self.total = None          # upper-bound line count, filled async
        self._start_total_count()

    def _start_total_count(self):
        """Count total lines in the background so ETA works before feed ends."""
        paths = list(self.paths)

        def count():
            total = 0
            for p in paths:
                try:
                    with open(p, "rb") as fh:
                        total += sum(buf.count(b"\n") for buf in iter(
                            lambda: fh.read(1 << 20), b""))
                except OSError:
                    continue
            self.total = total

        threading.Thread(target=count, daemon=True).start()

    def next(self):
        while True:
            if self.fh is None:
                if self.pi >= len(self.paths):
                    self.done = True
                    return None
                try:
                    self.fh = open(self.paths[self.pi], encoding="utf-8",
                                   errors="replace")
                    self.pos = 0
                except OSError:
                    self.pi += 1
                    continue
            line = self.fh.readline()
            if not line:
                self.fh.close()
                self.fh = None
                self.pi += 1
                continue
            self.pos += 1
            if self.pos % 200 == 0 and self.stop_check():
                self.fh.close()
                self.fh = None
                self.pi = len(self.paths)
                self.done = True
                return None
            wd = line.strip()
            if not wd:
                continue
            if len(self.seen) < self.dedup_cap:
                if wd in self.seen:
                    continue
                self.seen.add(wd)
            self.loaded += 1
            return wd

# ------------------------------------------------------- engine
def _normalize_base_path(path):
    """Normalize a target path once so every path scan stays under it."""
    if not path or path == "/":
        return ""
    parts = []
    for part in urllib.parse.unquote(path, errors="replace").split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if parts:
                parts.pop()
            continue
        parts.append(urllib.parse.quote(part, safe="-._~!$&'()*+,;=:@%"))
    return "/" + "/".join(parts) if parts else ""


def normalize_target(s):
    """Return (host, port|None, scheme|None, base_path) from a target URL."""
    s = (s or "").strip()
    if not s:
        raise ValueError("target required")
    if not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", s):
        s = "//" + s
    parsed = urllib.parse.urlsplit(s)
    scheme = parsed.scheme.lower() or None
    if scheme and scheme not in ("http", "https"):
        raise ValueError(f"unsupported scheme: {scheme}")
    try:
        host, port = parsed.hostname, parsed.port
    except ValueError as e:
        raise ValueError(f"invalid target port: {e}")
    if not host:
        raise ValueError("target has no host")
    host = host.rstrip(".")
    if port is not None and not 1 <= port <= 65535:
        raise ValueError(f"port out of range: {port}")
    return host, port, scheme, _normalize_base_path(parsed.path)


def join_base(base_path, relative=""):
    """Join a relative fuzz path without allowing it to escape the base path."""
    relative = urllib.parse.unquote(relative or "").replace("\\", "/").lstrip("/")
    segments = [part for part in relative.split("/")
                if part not in ("", ".", "..")]
    relative = "/".join(segments)
    if not relative:
        return (base_path or "") + "/" if base_path else "/"
    return (base_path or "") + "/" + relative


def hostport_header(host, port, scheme):
    """Return a correct HTTP Host header, including non-default ports."""
    shown = f"[{host}]" if ":" in host and not host.startswith("[") else host
    if port and not ((scheme == "http" and port == 80) or
                     (scheme == "https" and port == 443)):
        return f"{shown}:{port}"
    return shown


def smart_url(scheme, host, port, base_path=""):
    """Format an endpoint URL without redundant default ports."""
    shown = f"[{host}]" if ":" in host and not host.startswith("[") else host
    if not port or (port == 80 and scheme == "http") or \
            (port == 443 and scheme == "https"):
        return f"{scheme}://{shown}{base_path or ''}"
    return f"{scheme}://{shown}:{port}{base_path or ''}"


def ctx_unverified():
    # Intentional for recon: targets carry self-signed/internal certs
    # (equivalent to ffuf -k / curl -k). Never use for auth flows.
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


_tls = threading.local()


def _conn_for(ip, port, scheme, timeout, sni=None):
    """Thread-local keep-alive pool: one cached connection per endpoint."""
    cache = getattr(_tls, "conns", None)
    if cache is None:
        cache = {}
        _tls.conns = cache
    key = (ip, port, scheme, sni or ip)
    conn = cache.get(key)
    if conn is not None:
        return conn
    if scheme == "https":
        raw = socket.create_connection((ip, port), timeout=timeout)
        ss = ctx_unverified().wrap_socket(raw, server_hostname=sni or ip)
        conn = http.client.HTTPSConnection(ip, port, timeout=timeout)
        conn.sock = ss
    else:
        conn = http.client.HTTPConnection(ip, port, timeout=timeout)
    cache[key] = conn
    return conn


def _drop_conn(ip, port, scheme, sni=None):
    cache = getattr(_tls, "conns", None)
    if cache:
        conn = cache.pop((ip, port, scheme, sni or ip), None)
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def _stale_conn_err(e):
    """True only for dead-keep-alive errors — timeouts must NOT be retried."""
    if isinstance(e, (http.client.RemoteDisconnected, ConnectionResetError,
                      BrokenPipeError)):
        return True
    if isinstance(e, OSError) and e.errno in (errno.ECONNRESET, errno.EPIPE,
                                              errno.ECONNABORTED):
        return True
    return False


def do_request(ip, port, scheme, host_header, path="/", method="GET",
               headers=None, timeout=8, read_limit=READ_LIMIT, sni=None):
    """Keep-alive request with one retry only on a stale/dropped connection."""
    for attempt in (1, 2):
        try:
            conn = _conn_for(ip, port, scheme, timeout, sni)
            conn.timeout = timeout
            conn.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
            conn.putheader("Host", host_header or ip)
            conn.putheader("User-Agent", UA)
            conn.putheader("Accept", "*/*")
            for k, v in (headers or {}).items():
                if k.lower() != "host":
                    conn.putheader(k, v)
            conn.endheaders()
            resp = conn.getresponse()
            body = resp.read(read_limit)
            hdrs = {k.lower(): v for k, v in resp.getheaders()}
            if len(body) >= read_limit:
                _drop_conn(ip, port, scheme, sni)
            return resp.status, hdrs, body
        except Exception as e:
            _drop_conn(ip, port, scheme, sni)
            if attempt == 2 or not _stale_conn_err(e):
                raise


def title_of(body):
    m = re.search(rb"<title[^>]*>(.*?)</title>", body, re.I | re.S)
    if m:
        return m.group(1).decode("utf-8", "replace").strip()[:80]
    return ""


def hsize(n):
    """Human-readable size: 73B / 6.5KB / 1.2MB."""
    n = float(n)
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.0f}{u}" if u == "B" else f"{n:.1f}{u}"
        n /= 1024


def tcp_open(ip, port, timeout):
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return port
    except OSError:
        return None


def parse_ports(spec, default=None):
    out, seen = [], set()
    for part in (spec or "").split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, _, b = part.partition("-")
            if not (a.strip().isdigit() and b.strip().isdigit()):
                raise ValueError(f"invalid port range: {part}")
            a, b = int(a), int(b)
            if a > b:
                a, b = b, a
            if a < 1 or b > 65535:
                raise ValueError(f"port out of range: {part}")
            for port in range(a, b + 1):
                if port not in seen:
                    seen.add(port)
                    out.append(port)
        else:
            if not part.isdigit():
                raise ValueError(f"invalid port: {part}")
            port = int(part)
            if not 1 <= port <= 65535:
                raise ValueError(f"port out of range: {part}")
            if port not in seen:
                seen.add(port)
                out.append(port)
        if len(out) > 2000:
            raise ValueError("too many ports (maximum 2000)")
    return out or list(default or MISSION_PORTS)


def openssl_text(pem):
    r = subprocess.run(["openssl", "x509", "-noout", "-text"],
                       input=pem.encode(), capture_output=True, timeout=15)
    return r.stdout.decode(errors="replace")


def cert_info(ip, port, sni, timeout=8):
    try:
        ctx = ctx_unverified()
        s = socket.create_connection((ip, port), timeout=timeout)
        ss = ctx.wrap_socket(s, server_hostname=sni or ip)
        der = ss.getpeercert(binary_form=True)
        ss.close()
        if not der:
            return None
        txt = openssl_text(ssl.DER_cert_to_PEM_cert(der))
        cn = ""
        mm = re.search(r"Subject:.*?CN\s*=\s*([^\n,]+)", txt)
        if mm:
            cn = mm.group(1).strip()
        mm = re.search(r"DNS:([^\n]+)", txt)
        sans = [x.strip() for x in mm.group(1).split(", ") if x.strip()] if mm else []
        mm = re.search(r"Issuer:.*?CN\s*=\s*([^\n,]+)", txt)
        issuer = mm.group(1).strip() if mm else ""
        return cn, sans, issuer
    except Exception:
        return None


def rand_word(k=16):
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=k))


def probe_one(args):
    ip, port, scheme, host, path, timeout, headers = args[:7]
    sni = args[7] if len(args) > 7 else None
    try:
        st, hd, body = do_request(ip, port, scheme, host, path, "GET", headers,
                                  timeout, sni=sni)
        return host, port, path, st, len(body), title_of(body), hd.get("server", ""), body
    except Exception:
        return host, port, path, "ERR", -1, "", "", b""


# ------------------------------------------------------- similarity (FILE HUNTER port)
def normalize_text(s, path=""):
    s = s[:300000]
    if path:
        s = re.sub(re.escape(path), "__PATH__", s, flags=re.I)
    s = re.sub(r"\b[0-9a-f]{8}-[0-9a-f-]{27,}\b", "__UUID__", s, flags=re.I)
    s = re.sub(r"\b\d{10,13}\b", "__TIME__", s)
    s = re.sub(r"\b\d+\b", "#", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def fnv(s):
    h = 2166136261
    for ch in s[:100000]:
        h ^= ord(ch)
        h = (h * 16777619) & 0xFFFFFFFF
    return format(h, "x")


def tokens(norm):
    out, seen = [], set()
    for t in re.split(r"[^a-z0-9_./:-]+", norm):
        if len(t) > 2 and t not in seen:
            seen.add(t)
            out.append(t)
            if len(out) >= 500:
                break
    return seen


def jaccard(a, b):
    if not a and not b:
        return 1.0
    hit = sum(1 for x in a if x in b)
    return hit / (len(a) + len(b) - hit or 1)


_baseline_cache = {}
BASELINE_TTL = 300


def build_baselines(ip, port, scheme, host_header, headers=None, samples=3,
                    base_path=""):
    """FILE HUNTER-style triple random-path soft-404 baseline (cached per endpoint)."""
    hkey = tuple(sorted((headers or {}).items()))
    key = (ip, port, scheme, host_header, hkey, base_path)
    cached = _baseline_cache.get(key)
    if cached and time.time() - cached[0] < BASELINE_TTL:
        return cached[1]
    if len(_baseline_cache) > 64:
        _baseline_cache.clear()
    bases = []
    for _ in range(samples):
        p = f"__t3x_missing_{rand_word(8)}_{int(time.time())}.txt"
        try:
            request_path = join_base(base_path, p)
            st, hd, body = do_request(ip, port, scheme, host_header, request_path,
                                      "GET", headers, 8)
            text = body.decode("utf-8", "replace")
            norm = normalize_text(text, request_path)
            bases.append({"status": st, "len": len(body), "h": fnv(norm),
                          "tok": tokens(norm), "title": title_of(body)})
        except Exception:
            pass
        time.sleep(0.08)
    if len(bases) == samples:
        _baseline_cache[key] = (time.time(), bases)
    return bases


def build_wildcard_baselines(ip, port, scheme, domain, headers=None, samples=3,
                             base_path=""):
    """Baseline from random Host: values (catch-all vhost template)."""
    bases = []
    for _ in range(samples):
        h = f"{rand_word(10)}.{domain}"
        try:
            st, hd, body = do_request(ip, port, scheme,
                                      hostport_header(h, port, scheme),
                                      join_base(base_path),
                                      "GET", headers, 8, sni=domain)
            text = body.decode("utf-8", "replace")
            norm = normalize_text(text)
            bases.append({"status": st, "len": len(body), "h": fnv(norm),
                          "tok": tokens(norm), "title": title_of(body)})
        except Exception:
            pass
        time.sleep(0.05)
    return bases


def wildcard_check(ip, port, scheme, domain, headers=None, base_path=""):
    """True when random Host: values return similar bodies (catch-all vhost)."""
    samples = []
    for _ in range(3):
        random_host = f"{rand_word(10)}.{domain}"
        try:
            st, hd, body = do_request(ip, port, scheme,
                                      hostport_header(random_host, port, scheme),
                                      join_base(base_path), "GET", headers, 8,
                                      sni=domain)
            samples.append((st, normalize_text(body.decode("utf-8", "replace"))))
        except Exception:
            return False
    if len(samples) < 2:
        return False
    same_status = len({s[0] for s in samples}) == 1
    similarities = [jaccard(tokens(a[1]), tokens(b[1]))
                    for i, a in enumerate(samples) for b in samples[i + 1:]]
    return same_status and similarities and min(similarities) >= 0.93


def baseline_match(status, body_text, path, bases, body_len=None):
    """(match, best_sim, why) against the soft-404 baseline set."""
    if not bases:
        return False, 0.0, ""
    norm = normalize_text(body_text, path)
    t = tokens(norm)
    ttl = title_of(body_text.encode("utf-8", "replace"))
    best = 0.0
    for b in bases:
        if status != b["status"]:
            continue
        sim = jaccard(t, b["tok"])
        body_len = body_len if body_len is not None else len(body_text.encode("utf-8", "replace"))
        ratio = abs(body_len - b["len"]) / max(body_len, b["len"], 1)
        best = max(best, sim)
        if fnv(norm) == b["h"]:
            return True, 1.0, "same response as random missing-path baseline"
        if sim >= 0.93 and ratio <= 0.08:
            return True, sim, "same soft-404/deny template as random baseline"
        if status in (401, 403) and sim >= 0.86 and ratio <= 0.16:
            return True, sim, "generic authentication/gateway deny template"
        if status == 200 and ttl and b["title"] and ttl == b["title"] and sim >= 0.82:
            return True, sim, "same 404 title/template"
    return False, best, ""


# ------------------------------------------------------- analysis (FILE HUNTER port)
def category_of(path):
    for name, rx in CATEGORY_RULES:
        if rx.search(path):
            return name
    return "other"


def path_risk(path):
    n = 5
    for v, rx in PATH_RISK:
        if rx.search(path):
            n = max(n, v)
    return n


def analyze_response(path, status, hdrs, body, bases, request_path=None):
    """FILE HUNTER verdict model. Returns dict or None when filtered."""
    text = body.decode("utf-8", "replace")
    match, sim, why = baseline_match(status, text, request_path or path, bases, len(body))
    if match:
        return None, why
    if status in (404, 410):
        return None, "not found"
    low = text.lower()
    if status == 200 and any(x in low[:10000] for x in NOT_FOUND) and sim > 0.55:
        return None, "not-found language"
    sigs = [dict(id=s["id"], label=s["label"], sev=s["sev"], w=s["w"])
            for s in SIGS if s["re"].search(text)]
    penalty = sum(5 for x in FALSE_PHRASES if x in low)
    if re.search(r"(?:example|sample|template|dist)(?:\.|/|$)", path, re.I):
        penalty += 12
    score = path_risk(path)
    if sigs:
        sigs.sort(key=lambda s: -s["w"])
        score += sigs[0]["w"] + min(18, sum(s["w"] * 0.12 for s in sigs[1:]))
    elif status == 200:
        ct = hdrs.get("content-type", "")
        score += 12 if ct and "text/html" not in ct else 5
    if status in (401, 403):
        score = max(score, 32)
    if 300 <= status < 400:
        score -= 8
    ttl = title_of(body)
    if "text/html" in hdrs.get("content-type", "") and not sigs and \
            re.search(r"(login|sign in|home|welcome)", ttl, re.I):
        score -= 12
    if len(body) < 20:
        score -= 15
    score = max(0, min(100, round(score - penalty)))
    verdict, evidence = "OPEN", ("CONTENT-SIGNATURE" if sigs else "HTTP-ONLY")
    if status in (401, 403):
        verdict, evidence = "BLOCKED", "DENY-ONLY · EXISTENCE NOT CONFIRMED"
        if not sigs:
            score = min(score, 25)
    elif score >= 85:
        verdict = "CRITICAL"
    elif score >= 70:
        verdict = "HIGH"
    elif score >= 50:
        verdict = "MEDIUM"
    elif score >= 30:
        verdict = "LOW"
    return dict(path=path, status=status, size=len(body), verdict=verdict,
                score=score, category=category_of(path), sigs=sigs,
                evidence=evidence, title=ttl, similarity=round(sim, 3),
                server=hdrs.get("server", ""), ct=hdrs.get("content-type", "")), ""


# ------------------------------------------------------- 403 bypass bank (403 Hunter port)
BYPASS_PATH = [
    ("Trailing /", lambda d, p: f"{d}/{p}/"),
    ("Double slash", lambda d, p: f"{d}//{p}//"),
    ("/./path/", lambda d, p: f"{d}/./{p}/"),
    ("/;path/", lambda d, p: f"{d}/;{p}/"),
    ("path..;/", lambda d, p: f"{d}/{p}..;/"),
    ("/%2e/path", lambda d, p: f"{d}/%2e/{p}"),
    ("/path/.", lambda d, p: f"{d}/{p}/."),
    ("path%20", lambda d, p: f"{d}/{p}%20"),
    ("path%09", lambda d, p: f"{d}/{p}%09"),
    ("path?", lambda d, p: f"{d}/{p}?"),
    ("path/*", lambda d, p: f"{d}/{p}/*"),
    ("path.html", lambda d, p: f"{d}/{p}.html"),
    ("path.json", lambda d, p: f"{d}/{p}.json"),
    ("path../", lambda d, p: f"{d}/{p}../"),
    ("/x/../path", lambda d, p: f"{d}/x/../{p}"),
    ("/../path", lambda d, p: f"{d}/../{p}"),
    ("/a/b/../../path", lambda d, p: f"{d}/a/b/../../{p}"),
    ("////path", lambda d, p: f"{d}////{p}"),
    ("UPPERCASE", lambda d, p: f"{d}/{p.upper()}"),
    ("Mixed case", lambda d, p: f"{d}/{''.join(c.upper() if i % 2 else c for i, c in enumerate(p))}"),
    ("%2e%2e/", lambda d, p: f"{d}/%2e%2e/{p}"),
    (".json;", lambda d, p: f"{d}/{p}.json;"),
]
BYPASS_HEADERS = [
    {"X-Original-URL": None}, {"X-Rewrite-URL": None},
    {"X-Forwarded-For": "127.0.0.1"}, {"X-Originating-Ip": "127.0.0.1"},
    {"X-Custom-IP-Authorization": "127.0.0.1"}, {"X-Remote-Addr": "127.0.0.1"},
]


# ------------------------------------------------------- DNS (DoH + local)
def doh_query(name, rtype="A", provider="dns.google"):
    url = f"https://{provider}/resolve?name={urllib.parse.quote(name)}&type={rtype}"
    req = urllib.request.Request(url, headers={"Accept": "application/dns-json",
                                               "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=6) as r:  # verified TLS: public API
        data = json.loads(r.read())
    return [(a.get("type"), a.get("data")) for a in data.get("Answer", [])]


def resolve_host(h):
    out = []
    try:
        out += [("local", ip) for _, _, ips in [socket.gethostbyname_ex(h)] for ip in ips]
    except OSError:
        out.append(("local", "NXDOMAIN"))
    for prov in ("dns.google", "cloudflare-dns.com"):
        try:
            for t, d in doh_query(h, "A", prov):
                out.append((f"{prov}/A", d))
            for t, d in doh_query(h, "CNAME", prov):
                out.append((f"{prov}/CNAME", d))
            break
        except Exception:
            continue
    return out


# ------------------------------------------------------- GUI
class MissionGUI:
    def __init__(self, root):
        self.root = root
        root.title(f"{APP} v{VER}")
        root.geometry("1180x840")
        root.minsize(440, 380)
        self.q = queue.Queue()
        self.proc = None
        self.stop_ev = threading.Event()
        self.pause_ev = threading.Event()
        self.pause_ev.set()
        self.busy = False
        self.results = []
        self._result_keys = set()
        self.wordlists = []
        self.wl_active = {}
        self.chips = {}
        self._last_see = [0.0]
        self._tree_capped = False
        # ---- v6 UI state -------------------------------------------------
        self.theme = "dark"
        self.palette = PALETTES[self.theme]
        self.recent_targets = []
        self._tips = []                      # keep tooltip refs alive
        self._all_rows = {}                  # iid -> full result dict (for filtering)
        self._progress_total = 0
        self.style = ttk.Style()
        self.var_autoscroll = tk.BooleanVar(value=True)
        self.var_search = tk.StringVar(value="")
        self.var_vfilter = tk.StringVar(value="ALL")
        self._resolve_fonts()
        self._apply_theme()                  # must run before widgets are built
        self._build()
        self._load_config()
        self._apply_theme()                  # re-apply in case config changed theme
        bank = f"bank {len(ALL_PATHS)} paths / {len(SIGS)} sigs" if BANK_OK else "pathbank MISSING"
        self._out(f"[+] {APP} v{VER} — recon console ready ({bank})", "h")
        self._out("[i] authorized targets only — this console does not bypass access controls.", "dim")
        if os.path.isfile(CONFIG_PATH):
            self._out(f"[+] settings loaded: {CONFIG_PATH}", "dim")
        self._bind_shortcuts()
        self._poll()

    # -------------------------------------------------- v6 theme engine
    def _resolve_fonts(self):
        """Pick a real UI font family that exists on this box, mono for console."""
        import tkinter.font as tkfont
        fams = set(tkfont.families(self.root))
        self.ui_family = next((f for f in (UI_FONT, "Segoe UI", "Helvetica Neue",
                                           "Ubuntu", "Noto Sans", "DejaVu Sans",
                                           "Arial") if f in fams), "TkDefaultFont")
        self.mono_family = next((f for f in (MONO_FONT, "Cascadia Mono", "JetBrains Mono",
                                             "DejaVu Sans Mono", "Menlo", "Courier New")
                                 if f in fams), "TkFixedFont")

    def _apply_theme(self):
        p = self.palette = PALETTES[self.theme]
        st = self.style
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        self.root.configure(bg=p["bg"])
        f = self.ui_family
        base = (f, 9)
        st.configure(".", background=p["bg"], foreground=p["fg"],
                     fieldbackground=p["surface2"], bordercolor=p["border"],
                     font=base, focuscolor=p["accent"])
        st.configure("TFrame", background=p["bg"])
        st.configure("Card.TFrame", background=p["surface"])
        st.configure("Inset.TFrame", background=p["surface2"])
        st.configure("Header.TFrame", background=p["surface"])
        st.configure("TLabel", background=p["bg"], foreground=p["fg"], font=base)
        st.configure("Card.TLabel", background=p["surface"], foreground=p["fg"], font=base)
        st.configure("Muted.TLabel", background=p["bg"], foreground=p["muted"],
                     font=(f, 8))
        st.configure("CardMuted.TLabel", background=p["surface"], foreground=p["muted"],
                     font=(f, 8))
        st.configure("Title.TLabel", background=p["surface"], foreground=p["fg"],
                     font=(f, 14, "bold"))
        st.configure("Sub.TLabel", background=p["surface"], foreground=p["muted"],
                     font=(f, 8))
        st.configure("StatNum.TLabel", background=p["surface"], foreground=p["accent"],
                     font=(f, 14, "bold"))
        st.configure("StatCap.TLabel", background=p["surface"], foreground=p["muted"],
                     font=(f, 8))
        # Badge (authorized-only)
        st.configure("Badge.TLabel", background=p["surface2"], foreground=p["warn"],
                     font=(f, 8, "bold"), padding=(8, 3))
        # Buttons (flat, borderless — distinguished by fill, not outline) ---
        st.configure("TButton", background=p["surface2"], foreground=p["fg"],
                     bordercolor=p["surface2"], lightcolor=p["surface2"],
                     darkcolor=p["surface2"], focusthickness=0,
                     focuscolor=p["surface2"], padding=(11, 6),
                     font=(f, 9, "bold"), relief="flat", anchor="center")
        st.map("TButton",
               background=[("pressed", p["elev"]), ("active", p["elev"]),
                           ("disabled", p["surface"])],
               lightcolor=[("active", p["elev"]), ("pressed", p["elev"])],
               darkcolor=[("active", p["elev"]), ("pressed", p["elev"])],
               foreground=[("disabled", p["muted"])])
        st.configure("Accent.TButton", background=p["accent"], foreground=p["accent_fg"],
                     bordercolor=p["accent"], lightcolor=p["accent"], darkcolor=p["accent"])
        st.map("Accent.TButton",
               background=[("pressed", p["accent_hi"]), ("active", p["accent_hi"]),
                           ("disabled", p["surface2"])],
               lightcolor=[("active", p["accent_hi"])], darkcolor=[("active", p["accent_hi"])],
               foreground=[("disabled", p["muted"])])
        st.configure("Danger.TButton", background=p["bad"], foreground="#ffffff",
                     bordercolor=p["bad"], lightcolor=p["bad"], darkcolor=p["bad"])
        st.map("Danger.TButton",
               background=[("active", "#ff8a82"), ("disabled", p["surface2"])],
               lightcolor=[("active", "#ff8a82")], darkcolor=[("active", "#ff8a82")],
               foreground=[("disabled", p["muted"])])
        # Ghost = secondary, but still clearly a button (filled, no harsh edge)
        st.configure("Ghost.TButton", background=p["elev"], foreground=p["fg"],
                     bordercolor=p["elev"], lightcolor=p["elev"], darkcolor=p["elev"],
                     focusthickness=0, padding=(9, 5), font=(f, 9), relief="flat")
        st.map("Ghost.TButton",
               background=[("active", p["border"]), ("disabled", p["surface"])],
               lightcolor=[("active", p["border"])], darkcolor=[("active", p["border"])],
               foreground=[("active", p["fg"]), ("disabled", p["muted"])])
        st.configure("Chip.TButton", padding=(6, 3), font=(f, 9))
        # Entries / combos (flat fill, accent underline on focus) -----------
        for cls in ("TEntry", "TCombobox"):
            st.configure(cls, fieldbackground=p["surface2"], foreground=p["fg"],
                         bordercolor=p["border"], lightcolor=p["border"],
                         darkcolor=p["border"], insertcolor=p["fg"],
                         arrowcolor=p["muted"], padding=6, relief="flat")
            st.map(cls,
                   bordercolor=[("focus", p["accent"])],
                   lightcolor=[("focus", p["accent"])],
                   darkcolor=[("focus", p["accent"])],
                   fieldbackground=[("readonly", p["surface2"])],
                   foreground=[("readonly", p["fg"])])
        st.configure("TCheckbutton", background=p["surface"], foreground=p["fg"],
                     font=base, focuscolor=p["surface"], indicatorrelief="flat")
        st.map("TCheckbutton", background=[("active", p["surface"])],
               indicatorcolor=[("selected", p["accent"]), ("!selected", p["elev"])],
               foreground=[("active", p["fg"])])
        st.configure("Card.TCheckbutton", background=p["surface"], foreground=p["fg"],
                     focuscolor=p["surface"], indicatorrelief="flat")
        st.map("Card.TCheckbutton", background=[("active", p["surface"])],
               indicatorcolor=[("selected", p["accent"]), ("!selected", p["elev"])],
               foreground=[("active", p["fg"])])
        # LabelFrame (NO visible box — a titled section, elevated by fill) ---
        st.configure("TLabelframe", background=p["surface"], borderwidth=0,
                     bordercolor=p["surface"], lightcolor=p["surface"],
                     darkcolor=p["surface"], relief="flat", padding=10)
        st.configure("TLabelframe.Label", background=p["surface"],
                     foreground=p["accent"], font=(f, 9, "bold"))
        # Notebook -------------------------------------------------------
        st.configure("TNotebook", background=p["bg"], borderwidth=0,
                     bordercolor=p["bg"], tabmargins=(0, 4, 0, 0))
        st.configure("TNotebook.Tab", background=p["bg"], foreground=p["muted"],
                     padding=(18, 8), font=(f, 9, "bold"), borderwidth=0)
        st.map("TNotebook.Tab",
               background=[("selected", p["surface2"])],
               foreground=[("selected", p["accent"])],
               expand=[("selected", (0, 0, 0, 0))])
        # Treeview (borderless) ------------------------------------------
        st.configure("Treeview", background=p["surface2"], fieldbackground=p["surface2"],
                     foreground=p["fg"], borderwidth=0, relief="flat", rowheight=23,
                     font=(self.mono_family, 9))
        st.configure("Treeview.Heading", background=p["surface"], foreground=p["muted"],
                     font=(f, 9, "bold"), relief="flat", borderwidth=0, padding=6)
        st.map("Treeview.Heading", background=[("active", p["elev"])])
        st.map("Treeview", background=[("selected", p["sel"])],
               foreground=[("selected", "#ffffff")])
        # Progress / scrollbar / status ---------------------------------
        st.configure("TProgressbar", background=p["accent"], troughcolor=p["surface2"],
                     bordercolor=p["surface2"], lightcolor=p["accent"],
                     darkcolor=p["accent"])
        st.configure("TScrollbar", background=p["surface2"], troughcolor=p["bg"],
                     bordercolor=p["bg"], arrowcolor=p["muted"])
        st.configure("Status.TLabel", background=p["surface"], foreground=p["muted"],
                     font=(self.mono_family, 9), padding=(10, 5))
        # Paned sash — thick, visible, grippable so the console divider is easy to drag
        st.configure("TPanedwindow", background=p["bg"])
        st.configure("Sash", sashthickness=12, gripcount=24,
                     background=p["elev"], bordercolor=p["accent"],
                     lightcolor=p["border"], darkcolor=p["border"], handlesize=10)
        # Re-skin already-built non-ttk widgets (so a theme LOAD, not just a
        # live toggle, recolors the console and the wordlist chip strip).
        if getattr(self, "txt", None) is not None:
            self._skin_text_widgets()
        if getattr(self, "chipwrap", None) is not None:
            try:
                self.chipwrap.configure(bg=p["surface"])
                for path, chip in getattr(self, "chips", {}).items():
                    self._paint_chip(chip, self.wl_active.get(path, True))
            except tk.TclError:
                pass

    def _draw_logo(self):
        """Simple geometric hex mark in the header (pure canvas)."""
        c, p = self._logo, self.palette
        c.delete("all")
        c.configure(bg=p["surface"])
        pts = [17, 3, 30, 10, 30, 24, 17, 31, 4, 24, 4, 10]
        c.create_polygon(pts, fill=p["accent"], outline=p["accent_hi"])
        c.create_text(17, 17, text="t3", fill=p["accent_fg"],
                      font=(self.ui_family, 10, "bold"))

    def _skin_text_widgets(self):
        """Color the console Text + its tags for the current palette."""
        p = self.palette
        self.txt.configure(bg=p["surface2"], fg=p["fg"], insertbackground=p["fg"],
                           selectbackground=p["sel"], highlightthickness=0)
        for tag, col, bold in (("h", p["accent"], True), ("ok", p["ok"], False),
                               ("warn", p["warn"], False), ("bad", p["bad"], False),
                               ("dim", p["muted"], False), ("live", p["live"], True)):
            self.txt.tag_configure(
                tag, foreground=col,
                font=(self.mono_family, 10, "bold" if bold else "normal"))

    def _stat_card(self, parent, col, caption, value, color=None):
        """One telemetry tile (borderless, elevation-filled); returns the number label."""
        p = self.palette
        card = tk.Frame(parent, bg=p["elev"], highlightthickness=0, bd=0)
        card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 6, 0))
        parent.columnconfigure(col, weight=1, uniform="stat")
        num = tk.Label(card, text=value, bg=p["elev"], fg=color or p["accent"],
                       font=(self.ui_family, 14, "bold"), anchor="w")
        num.pack(fill="x", padx=11, pady=(7, 0))
        cap = tk.Label(card, text=caption, bg=p["elev"], fg=p["muted"],
                       font=(self.ui_family, 7, "bold"), anchor="w")
        cap.pack(fill="x", padx=11, pady=(0, 7))
        num._caption = cap
        num._card = card
        return num

    def _restyle_stat_cards(self):
        p = self.palette
        for num in (self.stat_req, self.stat_rate, self.stat_found,
                    self.stat_filtered, self.stat_err):
            num._card.configure(bg=p["elev"])
            num.configure(bg=p["elev"])
            num._caption.configure(bg=p["elev"], fg=p["muted"])
        self.stat_req.configure(fg=p["accent"])
        self.stat_rate.configure(fg=p["accent"])
        self.stat_found.configure(fg=p["ok"])
        self.stat_filtered.configure(fg=p["muted"])
        self.stat_err.configure(fg=p["bad"])

    def _tip(self, widget, text):
        """Lightweight hover tooltip."""
        tip = {"win": None}

        def show(_e=None):
            if tip["win"] or not text:
                return
            x = widget.winfo_rootx() + 12
            y = widget.winfo_rooty() + widget.winfo_height() + 6
            win = tk.Toplevel(widget)
            win.wm_overrideredirect(True)
            win.wm_geometry(f"+{x}+{y}")
            p = self.palette
            lbl = tk.Label(win, text=text, bg=p["surface"], fg=p["fg"],
                           font=(self.ui_family, 8), padx=8, pady=4,
                           highlightbackground=p["accent"], highlightthickness=1,
                           justify="left", wraplength=360)
            lbl.pack()
            tip["win"] = win

        def hide(_e=None):
            if tip["win"]:
                tip["win"].destroy()
                tip["win"] = None

        widget.bind("<Enter>", show)
        widget.bind("<Leave>", hide)
        widget.bind("<ButtonPress>", hide)
        self._tips.append(tip)

    def _toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self._apply_theme()
        self._draw_logo()
        self._restyle_stat_cards()
        self.chipwrap.configure(bg=self.palette["surface"])
        self.btn_theme.config(text="☀  Light" if self.theme == "dark" else "☾  Dark")
        self.tree.tag_configure("stripe", background=self.palette["stripe"])
        self._wl_refresh()
        self._save_config()

    def _bind_shortcuts(self):
        b = self.root.bind
        b("<F5>", lambda e: (not self.busy) and self._deep())
        b("<F6>", lambda e: (not self.busy) and self._path())
        b("<F7>", lambda e: (not self.busy) and self._vhost())
        b("<Escape>", lambda e: self.busy and self._stop())
        b("<space>", self._space_pause)
        b("<Control-l>", lambda e: self._clear())
        b("<Control-L>", lambda e: self._clear())
        b("<Control-f>", lambda e: self.ent_search.focus_set())
        b("<Control-F>", lambda e: self.ent_search.focus_set())

    def _space_pause(self, e):
        # don't hijack space while typing in an entry/combobox/text
        w = self.root.focus_get()
        if isinstance(w, (tk.Entry, ttk.Entry, ttk.Combobox, tk.Text)):
            return
        if self.busy:
            self._toggle_pause()

    def _copy_console(self):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.txt.get("1.0", "end"))
            self._setstatus("console copied to clipboard")
        except tk.TclError:
            pass

    # -------------------------------------------------- results filter + menu
    def _apply_result_filter(self):
        q = self.var_search.get().strip().lower()
        vf = self.var_vfilter.get()
        shown = 0
        for iid, r in self._all_rows.items():
            info = r.get("title") or r.get("info") or ""
            if r.get("sigs"):
                info += " " + " ".join(s["label"] for s in r["sigs"])
            hay = " ".join(str(r.get(k, "")) for k in
                           ("verdict", "status", "endpoint", "path")) + " " + info
            ok = (not q or q in hay.lower()) and (vf == "ALL" or r.get("verdict") == vf)
            try:
                if ok:
                    self.tree.reattach(iid, "", "end")
                    shown += 1
                else:
                    self.tree.detach(iid)
            except tk.TclError:
                pass
        self._restripe()
        total = len(self._all_rows)
        extra = "" if shown == total else f" (showing {shown}/{total})"
        cap = " · table capped at 2000 — export CSV for full list" if self._tree_capped else ""
        self.lbl_rcount.config(text=f"{total} results{extra}{cap}")

    def _restripe(self):
        for i, iid in enumerate(self.tree.get_children("")):
            r = self._all_rows.get(iid, {})
            base = (r.get("verdict", ""),) if VERDICT_COLOR.get(r.get("verdict", "")) else ()
            self.tree.item(iid, tags=base + (("stripe",) if i % 2 else ()))

    def _build_row_menu(self):
        p = self.palette
        self.menu = tk.Menu(self.root, tearoff=0, bg=p["surface"], fg=p["fg"],
                            activebackground=p["accent"], activeforeground=p["accent_fg"],
                            bd=0)
        self.menu.add_command(label="Copy path", command=self._ctx_copy_path)
        self.menu.add_command(label="Copy URL", command=self._ctx_copy_url)
        self.menu.add_command(label="Copy as cURL", command=self._ctx_copy_curl)
        self.menu.add_separator()
        self.menu.add_command(label="Open in browser", command=self._ctx_open_browser)
        self.menu.add_command(label="Show details…", command=lambda: self._row_detail(None))
        self.menu.add_separator()
        self.menu.add_command(label="Copy whole row", command=self._ctx_copy_row)

    def _row_menu(self, event):
        iid = self.tree.identify_row(event.y)
        if iid:
            self.tree.selection_set(iid)
            try:
                self.menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.menu.grab_release()

    def _selected_row(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self._all_rows.get(sel[0])

    def _row_url(self, r):
        ep = (r.get("endpoint") or "").rstrip("/")
        path = r.get("path") or ""
        if path.startswith("Host:"):
            return ep
        return ep + "/" + path.lstrip("/")

    def _ctx_copy_path(self):
        r = self._selected_row()
        if r:
            self._to_clip(r.get("path", ""))

    def _ctx_copy_url(self):
        r = self._selected_row()
        if r:
            self._to_clip(self._row_url(r))

    def _ctx_copy_curl(self):
        r = self._selected_row()
        if not r:
            return
        url = self._row_url(r)
        parts = ["curl", "-sk", "-i"]
        if r.get("path", "").startswith("Host:"):
            parts += ["-H", shlex.quote(r["path"])]
        if self.var_spoof.get():
            for k, v in LOOPBACK_SPOOF_HEADERS.items():
                parts += ["-H", shlex.quote(f"{k}: {v}")]
        parts.append(shlex.quote(url))
        self._to_clip(" ".join(parts))

    def _ctx_open_browser(self):
        r = self._selected_row()
        if not r:
            return
        import webbrowser
        try:
            webbrowser.open(self._row_url(r))
            self._setstatus("opened in browser")
        except Exception as e:
            self._setstatus(f"could not open browser: {e}")

    def _ctx_copy_row(self):
        r = self._selected_row()
        if r:
            self._to_clip(json.dumps(r, default=str, indent=2))

    def _to_clip(self, text):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self._setstatus("copied to clipboard")
        except tk.TclError:
            pass

    def _row_detail(self, _event):
        r = self._selected_row()
        if not r:
            return
        p = self.palette
        win = tk.Toplevel(self.root)
        win.title("Result detail")
        win.configure(bg=p["bg"])
        win.geometry("640x460")
        head = tk.Label(win, text=r.get("verdict", "") + "  ·  " + str(r.get("path", "")),
                        bg=p["bg"], fg=VERDICT_COLOR.get(r.get("verdict", ""), p["fg"]),
                        font=(self.ui_family, 12, "bold"), anchor="w", justify="left",
                        wraplength=600)
        head.pack(fill="x", padx=14, pady=(12, 6))
        body = tk.Text(win, wrap="word", bg=p["surface2"], fg=p["fg"], bd=0,
                       padx=12, pady=10, font=(self.mono_family, 10),
                       insertbackground=p["fg"])
        body.pack(fill="both", expand=True, padx=14, pady=(0, 6))
        lines = [
            f"URL        : {self._row_url(r)}",
            f"Endpoint   : {r.get('endpoint','')}",
            f"Path       : {r.get('path','')}",
            f"Status     : {r.get('status','')}",
            f"Size       : {r.get('size','')} ({hsize(r.get('size') or 0)})",
            f"Verdict    : {r.get('verdict','')}   score={r.get('score','')}",
            f"Category   : {r.get('category','')}",
            f"Evidence   : {r.get('evidence','')}",
            f"Server     : {r.get('server','')}",
            f"Content-Type: {r.get('ct','')}",
            f"Similarity : {r.get('similarity','')}",
            f"Title      : {r.get('title','')}",
            f"Info       : {r.get('info','')}",
        ]
        if r.get("sigs"):
            lines.append("")
            lines.append("Signatures :")
            for s in r["sigs"]:
                lines.append(f"   · [{s.get('sev','')}] {s.get('label','')}")
        body.insert("1.0", "\n".join(lines))
        body.configure(state="disabled")
        barf = tk.Frame(win, bg=p["bg"])
        barf.pack(fill="x", padx=14, pady=(0, 12))
        ttk.Button(barf, text="Copy as cURL", style="Ghost.TButton",
                   command=self._ctx_copy_curl).pack(side="left")
        ttk.Button(barf, text="Open in browser", style="Ghost.TButton",
                   command=self._ctx_open_browser).pack(side="left", padx=6)
        ttk.Button(barf, text="Close", style="Accent.TButton",
                   command=win.destroy).pack(side="right")

    def _remember_target(self):
        t = self.var_ip.get().strip()
        if not t:
            return
        if t in self.recent_targets:
            self.recent_targets.remove(t)
        self.recent_targets.insert(0, t)
        self.recent_targets = self.recent_targets[:12]
        if getattr(self, "cmb_target", None) is not None:
            self.cmb_target.config(values=self.recent_targets)

    def _bind_wheel(self, canvas):
        """Mouse-wheel scrolling for the controls canvas while the pointer is over it."""
        def _scroll(e):
            if getattr(e, "num", 0) == 5 or getattr(e, "delta", 0) < 0:
                canvas.yview_scroll(1, "units")
            elif getattr(e, "num", 0) == 4 or getattr(e, "delta", 0) > 0:
                canvas.yview_scroll(-1, "units")
        canvas.bind("<Enter>", lambda e: (canvas.bind_all("<MouseWheel>", _scroll),
                                          canvas.bind_all("<Button-4>", _scroll),
                                          canvas.bind_all("<Button-5>", _scroll)))
        canvas.bind("<Leave>", lambda e: (canvas.unbind_all("<MouseWheel>"),
                                          canvas.unbind_all("<Button-4>"),
                                          canvas.unbind_all("<Button-5>")))

    def _reflow_actions(self, event=None):
        """Wrap the action buttons into as many columns as fit — nothing ever clips."""
        wrap = getattr(self, "actwrap", None)
        if wrap is None:
            return
        w = wrap.winfo_width()
        if w < 40:
            return
        btns = self._action_order
        cols = max(1, min(len(btns), w // 138))
        if cols == getattr(self, "_act_cols", None):
            return
        self._act_cols = cols
        for c in range(40):
            wrap.columnconfigure(c, weight=0, uniform="")
        for i, b in enumerate(btns):
            b.grid(row=i // cols, column=i % cols, sticky="ew", padx=3, pady=3)
        for c in range(cols):
            wrap.columnconfigure(c, weight=1, uniform="act")

    def _build(self):
        p = self.palette
        pad = {"padx": 5, "pady": 4}

        # ============================================================ HEADER (fixed)
        header = ttk.Frame(self.root, style="Header.TFrame")
        header.pack(fill="x", side="top")
        hb = ttk.Frame(header, style="Header.TFrame")
        hb.pack(fill="x", padx=18, pady=9)
        self._logo = tk.Canvas(hb, width=32, height=32, highlightthickness=0,
                               bd=0, bg=p["surface"])
        self._logo.pack(side="left", padx=(0, 11))
        self._draw_logo()
        tbox = ttk.Frame(hb, style="Header.TFrame")
        tbox.pack(side="left")
        ttk.Label(tbox, text=APP, style="Title.TLabel").pack(anchor="w")
        self.lbl_sub = ttk.Label(
            tbox, text=f"v{VER}  ·  authorized WAPT recon & fuzzing console",
            style="Sub.TLabel")
        self.lbl_sub.pack(anchor="w")
        ttk.Label(tbox, text="Inspired by @GODFATHERORWA", style="Sub.TLabel").pack(anchor="w")
        self.btn_theme = ttk.Button(hb, text="☀  Light", style="Ghost.TButton",
                                    width=9, command=self._toggle_theme)
        self.btn_theme.pack(side="right")
        self._tip(self.btn_theme, "Toggle dark / light theme")
        self.badge = ttk.Label(hb, text="● AUTHORIZED TARGETS ONLY", style="Badge.TLabel")
        self.badge.pack(side="right", padx=10)

        # ============================================================ STATUS BAR (fixed)
        self.status = ttk.Label(self.root, text="idle", anchor="w", style="Status.TLabel")
        self.status.pack(fill="x", side="bottom")

        # ============================================================ SPLIT (controls | output)
        split = ttk.Panedwindow(self.root, orient="vertical")
        split.pack(fill="both", expand=True)
        self.split = split
        self._sash_user = False

        # ---- controls pane: scrollable so nothing is ever cut off when small ----
        ctrl_host = ttk.Frame(split)
        cv = tk.Canvas(ctrl_host, highlightthickness=0, bd=0, bg=p["bg"], height=260)
        cvsb = ttk.Scrollbar(ctrl_host, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=cvsb.set)
        cvsb.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)
        self._ctrl_canvas = cv
        inner = ttk.Frame(cv)
        self._ctrl_inner = inner
        iwin = cv.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
        cv.bind("<Configure>", lambda e: cv.itemconfigure(iwin, width=e.width))
        self._bind_wheel(cv)
        split.add(ctrl_host, weight=2)
        # Any interaction with the sash hands control to the user (stop auto-balancing).
        # These only fire when the pointer is over the sash itself — clicks inside a
        # pane go to that pane's widgets, not here.
        for ev in ("<Button-1>", "<B1-Motion>", "<ButtonRelease-1>"):
            split.bind(ev, lambda e: setattr(self, "_sash_user", True), add="+")

        body = ttk.Frame(inner)
        body.pack(fill="both", expand=True, padx=14, pady=(12, 8))

        # ------------------------------------------------ TARGET
        tcard = ttk.Labelframe(body, text="TARGET")
        tcard.pack(fill="x", pady=(0, 10))
        tcard.columnconfigure(1, weight=3)
        tcard.columnconfigure(3, weight=4)
        ttk.Label(tcard, text="Target", style="Card.TLabel").grid(row=0, column=0, sticky="w", **pad)
        self.var_ip = tk.StringVar(value="")
        self.cmb_target = ttk.Combobox(tcard, textvariable=self.var_ip, values=[])
        self.cmb_target.grid(row=0, column=1, columnspan=3, sticky="ew", **pad)
        self._tip(self.cmb_target, "IP, host, or https://host:port/base-path  (recent targets in the dropdown)")
        ttk.Label(tcard, text="Scheme", style="Card.TLabel").grid(row=0, column=4, sticky="e", **pad)
        self.var_scheme = tk.StringVar(value="https")
        ttk.Combobox(tcard, textvariable=self.var_scheme, values=("https", "http"),
                     width=8, state="readonly").grid(row=0, column=5, sticky="w", **pad)
        ttk.Label(tcard, text="Scan ports", style="Card.TLabel").grid(row=1, column=0, sticky="w", **pad)
        self.var_ports = tk.StringVar(value="443,7443,444,450,1443,1965,2053,2063,8096,8444,9091,8081")
        ttk.Entry(tcard, textvariable=self.var_ports).grid(row=1, column=1, sticky="ew", **pad)
        ttk.Label(tcard, text="Hostnames", style="Card.TLabel").grid(row=1, column=2, sticky="e", **pad)
        self.var_hosts = tk.StringVar(value="")
        ttk.Entry(tcard, textvariable=self.var_hosts).grid(row=1, column=3, columnspan=3, sticky="ew", **pad)

        # ------------------------------------------------ WORDLISTS
        wlf = ttk.Labelframe(body, text="WORDLISTS")
        wlf.pack(fill="x", pady=(0, 10))
        wlbar = ttk.Frame(wlf, style="Card.TFrame")
        wlbar.pack(fill="x", pady=(0, 4))
        self.lbl_wl = ttk.Label(wlbar, text="0 list(s)", style="Card.TLabel")
        self.lbl_wl.pack(side="left", padx=(2, 10))
        b1 = ttk.Button(wlbar, text="+ Add…", style="Ghost.TButton", command=self._wl_add)
        b1.pack(side="left", padx=3)
        b2 = ttk.Button(wlbar, text="Path…", style="Ghost.TButton", command=self._wl_add_path)
        b2.pack(side="left", padx=3)
        b3 = ttk.Button(wlbar, text="Clear", style="Ghost.TButton", command=self._wl_clear)
        b3.pack(side="left", padx=3)
        ttk.Label(wlbar, text="click a chip to toggle · ✕ removes",
                  style="CardMuted.TLabel").pack(side="right", padx=4)
        self._tip(b1, "Add one or more wordlist files")
        self._tip(b2, "Add a wordlist by typing its path")
        self.chipwrap = tk.Frame(wlf, bg=p["surface"])
        self.chipwrap.pack(fill="x", pady=2)
        self.chipwrap.pack_propagate(False)
        self.chipwrap.bind("<Configure>", lambda e: self._layout_chips())

        # ------------------------------------------------ OPTIONS
        fuzz = ttk.Labelframe(body, text="FUZZ / SCAN OPTIONS   ·   empty fields are not sent")
        fuzz.pack(fill="x", pady=(0, 10))
        for c in (1, 3):
            fuzz.columnconfigure(c, weight=1)
        self.var_ext_enabled = tk.BooleanVar(value=False)
        ttk.Checkbutton(fuzz, text="Extensions (-e)", style="Card.TCheckbutton",
                        variable=self.var_ext_enabled).grid(row=0, column=0, sticky="w", **pad)
        self.var_ext = tk.StringVar(value=DEFAULT_EXTS)
        ttk.Entry(fuzz, textvariable=self.var_ext).grid(row=0, column=1, columnspan=3, sticky="ew", **pad)
        ttk.Label(fuzz, text="Timeout", style="Card.TLabel").grid(row=0, column=4, sticky="e", **pad)
        self.var_to = tk.StringVar(value="")
        ttk.Entry(fuzz, textvariable=self.var_to, width=8).grid(row=0, column=5, sticky="w", **pad)
        ttk.Label(fuzz, text="Match (-mc)", style="Card.TLabel").grid(row=1, column=0, sticky="w", **pad)
        self.var_mc = tk.StringVar(value="200-299,301,302,307,401,403,405,500")
        ttk.Entry(fuzz, textvariable=self.var_mc).grid(row=1, column=1, sticky="ew", **pad)
        ttk.Label(fuzz, text="Extra -H", style="Card.TLabel").grid(row=1, column=2, sticky="e", **pad)
        self.var_hdr = tk.StringVar(value="")
        ttk.Entry(fuzz, textvariable=self.var_hdr).grid(row=1, column=3, sticky="ew", **pad)
        ttk.Label(fuzz, text="Threads", style="Card.TLabel").grid(row=1, column=4, sticky="e", **pad)
        self.var_th = tk.StringVar(value="40")
        ttk.Entry(fuzz, textvariable=self.var_th, width=8).grid(row=1, column=5, sticky="w", **pad)
        ttk.Label(fuzz, text="Filter -fc", style="Card.TLabel").grid(row=2, column=0, sticky="w", **pad)
        self.var_fc = tk.StringVar(value="")
        ttk.Entry(fuzz, textvariable=self.var_fc).grid(row=2, column=1, sticky="ew", **pad)
        ttk.Label(fuzz, text="Filter -fs", style="Card.TLabel").grid(row=2, column=2, sticky="e", **pad)
        self.var_fs = tk.StringVar(value="")
        ttk.Entry(fuzz, textvariable=self.var_fs).grid(row=2, column=3, sticky="ew", **pad)
        self.btn_auto = ttk.Button(fuzz, text="Auto-Filter", style="Ghost.TButton",
                                   command=self._autofilter)
        self.btn_auto.grid(row=2, column=4, columnspan=2, sticky="ew", **pad)
        self._tip(self.btn_auto, "Probe 3 random missing paths and set -fs to the soft-404 size")
        ttk.Label(fuzz, text="Deep mode", style="Card.TLabel").grid(row=3, column=0, sticky="w", **pad)
        self.var_dmode = tk.StringVar(value="SMART 500")
        ttk.Combobox(fuzz, textvariable=self.var_dmode,
                     values=("QUICK 250", "SMART 500", "FULL 1000"),
                     state="readonly").grid(row=3, column=1, sticky="ew", **pad)
        ttk.Label(fuzz, text="Path (403)", style="Card.TLabel").grid(row=3, column=2, sticky="e", **pad)
        self.var_bpath = tk.StringVar(value="admin")
        ttk.Entry(fuzz, textvariable=self.var_bpath).grid(row=3, column=3, sticky="ew", **pad)
        ttk.Button(fuzz, text="Save Settings", style="Ghost.TButton",
                   command=self._save_config).grid(row=3, column=4, columnspan=2, sticky="ew", **pad)
        # toggles row (wrap naturally via a sub-frame of chips)
        toggles = ttk.Frame(fuzz, style="Card.TFrame")
        toggles.grid(row=4, column=0, columnspan=6, sticky="w", padx=4, pady=(6, 2))
        self.var_inproc = tk.BooleanVar(value=True)
        ttk.Checkbutton(toggles, text="In-process engine (no ffuf)", style="Card.TCheckbutton",
                        variable=self.var_inproc).pack(side="left", padx=(0, 16))
        self.var_rec = tk.BooleanVar(value=False)
        ttk.Checkbutton(toggles, text="Recursion", style="Card.TCheckbutton",
                        variable=self.var_rec).pack(side="left", padx=(0, 16))
        self.var_spoof = tk.BooleanVar(value=False)
        ttk.Checkbutton(toggles, text="Spoof IP headers (3)", style="Card.TCheckbutton",
                        variable=self.var_spoof).pack(side="left", padx=(0, 16))
        self.var_seq = tk.BooleanVar(value=False)
        ttk.Checkbutton(toggles, text="Wordlists sequentially", style="Card.TCheckbutton",
                        variable=self.var_seq).pack(side="left")

        # ------------------------------------------------ ACTIONS (reflow grid)
        self.actwrap = ttk.Frame(body)
        self.actwrap.pack(fill="x", pady=(0, 10))
        self.action_btns = []
        primary = {"Deep Scan", "Path Fuzz", "Vhost Fuzz"}
        tips = {
            "Scan Ports": "TCP-connect scan of the ports field",
            "Certs": "Pull TLS cert CN/SAN/issuer from open ports",
            "Probe": "Baseline-filtered liveness probe of each hostname",
            "Full Map": "Port scan → cert SAN harvest → vhost probe, chained",
            "Deep Scan": "Path discovery against the 1000-path bank with verdict scoring (F5)",
            "403 Bypass": "22 path mutations + ACL header probes on the Path (403) field",
            "Vhost Fuzz": "Brute virtual hosts from the wordlists (F7)",
            "Path Fuzz": "Brute paths from the wordlists (F6)",
            "DNS": "Resolve hostnames via local + DoH (Google / Cloudflare)",
        }
        for txt, cb in [("Scan Ports", self._scan), ("Certs", self._certs),
                        ("Probe", self._probe), ("Full Map", self._map),
                        ("Deep Scan", self._deep), ("403 Bypass", self._bypass),
                        ("Vhost Fuzz", self._vhost), ("Path Fuzz", self._path),
                        ("DNS", self._dns)]:
            style = "Accent.TButton" if txt in primary else "TButton"
            b = ttk.Button(self.actwrap, text=txt, command=cb, style=style)
            self._tip(b, tips.get(txt, txt))
            self.action_btns.append(b)
        self.btn_pause = ttk.Button(self.actwrap, text="❚❚ Pause", command=self._toggle_pause)
        self.btn_stop = ttk.Button(self.actwrap, text="■ Stop", style="Danger.TButton",
                                   command=self._stop)
        self.btn_pause.state(["disabled"])
        self.btn_stop.state(["disabled"])
        self._tip(self.btn_stop, "Stop the running job (Esc)")
        self._tip(self.btn_pause, "Pause / resume (Space)")
        self._action_order = self.action_btns + [self.btn_pause, self.btn_stop]
        self.actwrap.bind("<Configure>", self._reflow_actions)

        # ------------------------------------------------ TELEMETRY
        telem = ttk.Labelframe(body, text="LIVE")
        telem.pack(fill="x", pady=(0, 4))
        self.progress = ttk.Progressbar(telem, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(0, 10))
        cards = ttk.Frame(telem, style="Card.TFrame")
        cards.pack(fill="x")
        self.stat_req = self._stat_card(cards, 0, "REQUESTS", "0")
        self.stat_rate = self._stat_card(cards, 1, "REQ / S", "0")
        self.stat_found = self._stat_card(cards, 2, "FOUND", "0", p["ok"])
        self.stat_filtered = self._stat_card(cards, 3, "FILTERED", "0", p["muted"])
        self.stat_err = self._stat_card(cards, 4, "ERRORS", "0", p["bad"])

        # ---- output pane: notebook (always has its own scrollbars) ----
        out = ttk.Frame(split)
        split.add(out, weight=3)
        nb = ttk.Notebook(out)
        nb.pack(fill="both", expand=True, padx=14, pady=(4, 8))
        tab_console = ttk.Frame(nb)
        tab_results = ttk.Frame(nb)
        nb.add(tab_console, text="  Console  ")
        nb.add(tab_results, text="  Results  ")

        ctool = ttk.Frame(tab_console)
        ctool.pack(fill="x", pady=(8, 4), padx=2)
        ttk.Checkbutton(ctool, text="Autoscroll", variable=self.var_autoscroll
                        ).pack(side="left", padx=4)
        ttk.Button(ctool, text="Copy", style="Ghost.TButton",
                   command=self._copy_console).pack(side="right", padx=3)
        ttk.Button(ctool, text="Clear", style="Ghost.TButton",
                   command=self._clear).pack(side="right", padx=3)
        ttk.Button(ctool, text="Save Log", style="Ghost.TButton",
                   command=self._save).pack(side="right", padx=3)
        cwrap = ttk.Frame(tab_console)
        cwrap.pack(fill="both", expand=True)
        self.txt = tk.Text(cwrap, wrap="word", bd=0, relief="flat",
                           padx=12, pady=10, font=(self.mono_family, 10))
        self.txt.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(cwrap, command=self.txt.yview)
        sb.pack(side="right", fill="y")
        self.txt.configure(yscrollcommand=sb.set)
        self._skin_text_widgets()

        rbar = ttk.Frame(tab_results)
        rbar.pack(fill="x", pady=(8, 4), padx=2)
        ttk.Label(rbar, text="Search").pack(side="left", padx=(4, 4))
        self.ent_search = ttk.Entry(rbar, textvariable=self.var_search, width=22)
        self.ent_search.pack(side="left")
        self.var_search.trace_add("write", lambda *a: self._apply_result_filter())
        ttk.Label(rbar, text="Verdict").pack(side="left", padx=(12, 4))
        ttk.Combobox(rbar, textvariable=self.var_vfilter, width=10, state="readonly",
                     values=("ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW", "OPEN", "BLOCKED")
                     ).pack(side="left")
        self.var_vfilter.trace_add("write", lambda *a: self._apply_result_filter())
        self.lbl_rcount = ttk.Label(rbar, text="0 results", style="Muted.TLabel")
        self.lbl_rcount.pack(side="right", padx=10)
        ttk.Button(rbar, text="JSON", style="Ghost.TButton",
                   command=self._export_json).pack(side="right", padx=3)
        ttk.Button(rbar, text="CSV", style="Ghost.TButton",
                   command=self._export_csv).pack(side="right", padx=3)
        ttk.Button(rbar, text="Clear", style="Ghost.TButton",
                   command=self._clear_results).pack(side="right", padx=3)
        twrap = ttk.Frame(tab_results)
        twrap.pack(fill="both", expand=True)
        cols = ("time", "verdict", "score", "status", "size", "endpoint", "path", "info")
        self.tree = ttk.Treeview(twrap, columns=cols, show="headings", height=12)
        for c, w, anc in (("time", 64, "w"), ("verdict", 84, "w"), ("score", 48, "e"),
                          ("status", 52, "e"), ("size", 74, "e"), ("endpoint", 200, "w"),
                          ("path", 260, "w"), ("info", 360, "w")):
            self.tree.heading(c, text=c.upper(),
                              command=lambda cc=c: self._sort_tree(cc))
            self.tree.column(c, width=w, anchor=anc)
        tsb = ttk.Scrollbar(twrap, command=self.tree.yview)
        txb = ttk.Scrollbar(twrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=tsb.set, xscrollcommand=txb.set)
        tsb.pack(side="right", fill="y")
        txb.pack(side="bottom", fill="x")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.tag_configure("stripe", background=p["stripe"])
        self.tree.bind("<Double-1>", self._row_detail)
        self.tree.bind("<Button-3>", self._row_menu)
        self.tree.bind("<Button-2>", self._row_menu)   # macOS
        self._build_row_menu()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.btn_theme.config(text="☀  Light" if self.theme == "dark" else "☾  Dark")
        self.root.bind("<Configure>", self._on_root_configure)
        self.root.after(80, self._reflow_actions)
        self.root.after(120, self._balance_split)

    def _on_root_configure(self, event):
        if event.widget is self.root:
            self._balance_split()

    def _balance_split(self, _e=None):
        """Set a sensible DEFAULT divider position: the controls take what they
        need, but never more than ~52% of the height, so the Console/Results pane
        gets a generous bottom half. The controls scroll inside their share.
        Once the user drags the divider this stops touching it entirely."""
        if getattr(self, "_sash_user", False):
            return
        try:
            total = self.split.winfo_height()
            if total < 80:
                return
            content = self._ctrl_inner.winfo_reqheight() + 6
            cap = int(total * 0.52)                 # console keeps ~48%+
            want = min(content, cap)
            want = max(150, min(want, total - 150))  # output never below 150px
            self.split.sashpos(0, want)
        except Exception:
            pass

    # -------------------------------------------------- helpers
    # -------------------------------------------------- wordlists (checkbox chips — click to activate/deactivate, ✕ removes)
    def _wl_paths(self):
        return list(self.wordlists)

    def _wl_count_text(self):
        n = sum(1 for p in self.wordlists if self.wl_active.get(p, True))
        return f"{len(self.wordlists)} list(s), {n} active"

    def _wl_refresh(self):
        for chip in list(self.chips.values()):
            try:
                chip.destroy()
            except tk.TclError:
                pass
        self.chips = {}
        try:
            self.chipwrap.configure(bg=self.palette["surface"])
        except tk.TclError:
            pass
        for p in self.wordlists:
            self.chips[p] = self._make_chip(p)
        self.lbl_wl.config(text=self._wl_count_text())
        self._layout_chips()

    def _paint_chip(self, chip, active, hover=False):
        """Fill-based pill styling — no borders. Active = accent tint + dot."""
        p = self.palette
        if active:
            bg = p["sel"] if hover else p["accent_soft"]
            fg, dotc = p["fg"], p["accent"]
        else:
            bg = p["elev"] if hover else p["chip"]
            fg, dotc = p["muted"], p["muted"]
        try:
            chip.configure(bg=bg)
            chip.wl_dot.configure(bg=bg, fg=dotc)
            chip.wl_chk.configure(bg=bg, fg=fg,
                                  font=(self.ui_family, 8, "bold" if active else "normal"))
            chip.wl_close.configure(bg=bg,
                                    fg=p["bad"] if hover else p["muted"])
        except tk.TclError:
            pass

    def _make_chip(self, path):
        p = self.palette
        base = os.path.basename(path) or path
        stem = os.path.splitext(base)[0] or base
        disp = stem if len(stem) <= 22 else stem[:20] + "…"
        active = self.wl_active.get(path, True)
        chip = tk.Frame(self.chipwrap, highlightthickness=0, bd=0, cursor="hand2")
        dot = tk.Label(chip, text="●", font=(self.ui_family, 7), cursor="hand2")
        dot.pack(side="left", padx=(9, 5), pady=4)
        name = tk.Label(chip, text=disp, font=(self.ui_family, 8), cursor="hand2")
        name.pack(side="left", pady=4)
        close = tk.Label(chip, text="✕", font=(self.ui_family, 8), cursor="hand2")
        close.pack(side="left", padx=(7, 9), pady=4)
        chip.wl_chk = name                 # kept name for the async word-count update
        chip.wl_dot = dot
        chip.wl_close = close
        chip.wl_var = tk.BooleanVar(value=active)
        chip._stem = stem
        for w in (chip, dot, name):
            w.bind("<Button-1>", lambda e, pth=path: self._wl_toggle(pth))
        close.bind("<Button-1>", lambda e, pth=path: self._wl_remove(pth))

        def enter(_e, pth=path, c=chip):
            self.lbl_wl.config(text=f"{self._wl_count_text()} — {pth}")
            self._paint_chip(c, self.wl_active.get(pth, True), hover=True)

        def leave(_e, pth=path, c=chip):
            self.lbl_wl.config(text=self._wl_count_text())
            self._paint_chip(c, self.wl_active.get(pth, True), hover=False)

        for w in (chip, dot, name, close):
            w.bind("<Enter>", enter)
            w.bind("<Leave>", leave)
        self._paint_chip(chip, active)
        self._count_words(path, chip)
        return chip

    def _wl_toggle(self, path, chip=None):
        on = not self.wl_active.get(path, True)
        self.wl_active[path] = on
        chip = chip or self.chips.get(path)
        if chip is not None:
            chip.wl_var.set(on)
            self._paint_chip(chip, on, hover=True)
        self.lbl_wl.config(text=self._wl_count_text())
        self._save_config()

    def _layout_chips(self):
        w = self.chipwrap.winfo_width()
        if w < 60:
            return
        x, y, row_h, gap = 2, 2, 0, 6
        for chip in self.chips.values():
            chip.update_idletasks()
            cw, ch = chip.winfo_reqwidth(), chip.winfo_reqheight()
            if x + cw > w - 4 and x > 2:
                x, y, row_h = 2, y + row_h + gap, 0
            chip.place(x=x, y=y)
            x += cw + gap
            row_h = max(row_h, ch)
        self.chipwrap.configure(height=y + row_h + 4)

    def _count_words(self, path, chip):
        def run():
            n = "?"
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    n = sum(1 for _ in fh)
            except OSError:
                n = "?"
            self.q.put(("CHIPCNT:", (path, n)))
        threading.Thread(target=run, daemon=True).start()

    def _wl_add(self):
        files = filedialog.askopenfilenames(title="Add wordlist(s)")
        added = 0
        for f in files:
            if f and f not in self.wordlists:
                self.wordlists.append(f)
                self.wl_active.setdefault(f, True)
                added += 1
        if added:
            self._wl_refresh()
            self._save_config()

    def _wl_add_path(self):
        p = simpledialog.askstring("Add path", "Wordlist path:", parent=self.root)
        if p and p.strip():
            p = p.strip().replace("\\", "/")
            if p not in self.wordlists:
                self.wordlists.append(p)
                self.wl_active.setdefault(p, True)
                self._wl_refresh()
                self._save_config()

    def _wl_remove(self, path):
        if path in self.wordlists:
            self.wordlists.remove(path)
        self.wl_active.pop(path, None)
        self._wl_refresh()
        self._save_config()

    def _wl_clear(self):
        if not self.wordlists:
            return
        self.wordlists = []
        self.wl_active = {}
        self._wl_refresh()
        self._save_config()

    def _selected_wordlists(self):
        return [p for p in self.wordlists if self.wl_active.get(p, True)]

    # -------------------------------------------------- settings persistence
    def _collect_config(self):
        return {
            "target": self.var_ip.get(), "ports": self.var_ports.get(),
            "hosts": self.var_hosts.get(), "wordlists": self._wl_paths(),
            "wl_active": dict(self.wl_active),
            "threads": self.var_th.get(), "ext": self.var_ext.get(),
            "ext_enabled": bool(self.var_ext_enabled.get()),
            "timeout": self.var_to.get(), "mc": self.var_mc.get(),
            "fc": self.var_fc.get(), "fs": self.var_fs.get(),
            "header": self.var_hdr.get(), "scheme": self.var_scheme.get(),
            "recursion": bool(self.var_rec.get()), "spoof": bool(self.var_spoof.get()),
            "deep_mode": self.var_dmode.get(), "path403": self.var_bpath.get(),
            "inproc": bool(self.var_inproc.get()),
            "sequential": bool(self.var_seq.get()),
            "geometry": self.root.geometry(),
            "theme": self.theme,
            "recent_targets": list(self.recent_targets),
            "autoscroll": bool(self.var_autoscroll.get()),
        }

    def _save_config(self):
        self._remember_target()
        try:
            os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
            tmp = CONFIG_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(self._collect_config(), fh, indent=1)
            os.replace(tmp, CONFIG_PATH)
            self._setstatus(f"settings saved -> {CONFIG_PATH}")
        except Exception as e:
            self._setstatus(f"settings NOT saved: {e}")

    def _load_config(self):
        try:
            with open(CONFIG_PATH, encoding="utf-8") as fh:
                c = json.load(fh)
        except Exception:
            return

        def sv(var, key, default=""):
            value = c.get(key, default)
            if key == "ext" and not str(value).strip():
                value = default
            var.set(value)
        sv(self.var_ip, "target")
        sv(self.var_ports, "ports")
        sv(self.var_hosts, "hosts")
        sv(self.var_th, "threads", "40")
        sv(self.var_ext, "ext", DEFAULT_EXTS)
        self.var_ext_enabled.set(bool(c.get("ext_enabled", False)))
        sv(self.var_to, "timeout")
        sv(self.var_mc, "mc", "200-299,301,302,307,401,403,405,500")
        sv(self.var_fc, "fc")
        sv(self.var_fs, "fs")
        sv(self.var_hdr, "header")
        sv(self.var_scheme, "scheme", "https")
        sv(self.var_dmode, "deep_mode", "SMART 500")
        sv(self.var_bpath, "path403", "admin")
        self.var_rec.set(bool(c.get("recursion", False)))
        self.var_spoof.set(bool(c.get("spoof", False)))
        self.var_inproc.set(bool(c.get("inproc", True)))
        self.var_seq.set(bool(c.get("sequential", False)))
        self.wordlists = [w.strip() for w in c.get("wordlists", [])
                          if isinstance(w, str) and w.strip()]
        self.wl_active = {str(k): bool(v) for k, v in c.get("wl_active", {}).items()
                          if str(k) in self.wordlists}
        # v6: theme, recent targets, autoscroll
        th = c.get("theme")
        if th in PALETTES:
            self.theme = th
        self.recent_targets = [t for t in c.get("recent_targets", [])
                               if isinstance(t, str) and t.strip()][:12]
        if getattr(self, "cmb_target", None) is not None:
            self.cmb_target.config(values=self.recent_targets)
        if "autoscroll" in c:
            self.var_autoscroll.set(bool(c.get("autoscroll", True)))
        geo = c.get("geometry")
        if geo:
            try:
                m = re.match(r"^(\d+)x(\d+)", str(geo))
                if m and int(m.group(1)) >= 400 and int(m.group(2)) >= 300:
                    self.root.geometry(geo)
            except tk.TclError:
                pass
        self._wl_refresh()

    def _out(self, text, tag=None):
        self.q.put((text, tag))

    def _clear(self):
        self.txt.delete("1.0", "end")

    def _save(self):
        f = filedialog.asksaveasfilename(defaultextension=".txt",
                                         initialfile="tesss3ract_results.txt")
        if f:
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(self.txt.get("1.0", "end"))
            self._setstatus(f"saved -> {f}")

    def _setstatus(self, s):
        self.status.config(text=f"[{time.strftime('%H:%M:%S')}] {s}")

    def _statusq(self, s):
        self.q.put(("STATUS:" + s, None))

    def _result(self, r):
        self.q.put(("RESULT", r))

    def _poll(self):
        lines = []
        try:
            while True:
                item, tag = self.q.get_nowait()
                if isinstance(item, str) and item.startswith("STATUS:"):
                    self.status.config(text=item[7:])
                    self._update_telemetry(item[7:])
                    continue
                if isinstance(item, str) and item.startswith("CHIPCNT:"):
                    path, n = tag
                    chip = self.chips.get(path)
                    if chip is not None and getattr(chip, "wl_chk", None):
                        base = os.path.basename(path) or path
                        stem = os.path.splitext(base)[0] or base
                        disp = stem if len(stem) <= 20 else stem[:18] + "…"
                        chip.wl_chk.config(text=f"{disp} ({n})")
                        self._layout_chips()
                    continue
                if item == "RESULT":
                    self._add_result(tag)
                    continue
                if item == "WORK_DONE":
                    self._set_busy(False)
                    self._setstatus("done")
                    continue
                if item == "SETVAR":
                    name, value = tag
                    var = getattr(self, "var_" + name, None)
                    if var is not None:
                        var.set(value)
                    continue
                if isinstance(item, dict):
                    self._add_result(item)
                    continue
                lines.append((item, tag or ()))
        except queue.Empty:
            pass
        if lines:
            for item, tag in lines:
                self.txt.insert("end", item + "\n", tag)
            now = time.time()
            if self.var_autoscroll.get() and now - self._last_see[0] >= 0.25:
                self.txt.see("end")
                self._last_see[0] = now
        self.root.after(100, self._poll)

    def _update_telemetry(self, text):
        """Update the progress bar + stat cards from the engine's status line.
        Reads only; the engine is unchanged (it already emits these numbers)."""
        def grab(*patterns):
            for pat in patterns:
                m = re.search(pat, text)
                if m:
                    return m
            return None
        rate = grab(r"(\d+(?:\.\d+)?)\s*req/s")
        if rate:
            self.stat_rate.config(text=str(int(float(rate.group(1)))))
        found = grab(r"found\s+(\d+)", r"live=(\d+)", r"live\s+(\d+)",
                     r"match\s+#(\d+)")
        if found:
            self.stat_found.config(text=found.group(1))
        filt = grab(r"filtered\s+(\d+)")
        if filt:
            self.stat_filtered.config(text=filt.group(1))
        errs = grab(r"errors?\s+(\d+)", r"err=(\d+)")
        if errs:
            self.stat_err.config(text=errs.group(1))
        prog = grab(r"scan\s+(\d+)/(\d+)", r"\[(\d+)/(\d+)\]",
                    r"(\d+)/(\d+)\s*·\s*ETA", r"fuzz\s+(\d+)\s+req")
        if prog:
            if prog.lastindex and prog.lastindex >= 2:
                done, total = int(prog.group(1)), int(prog.group(2))
                self.stat_req.config(text=str(done))
                if total > 0:
                    if str(self.progress.cget("mode")) == "indeterminate":
                        try:
                            self.progress.stop()
                        except tk.TclError:
                            pass
                    self.progress.config(mode="determinate", maximum=total, value=done)
            else:
                self.stat_req.config(text=prog.group(1))

    def _add_result(self, r):
        key = (r.get("endpoint", ""), r.get("path", ""), r.get("status", ""), r.get("size", ""),
               r.get("verdict", ""))
        if key in self._result_keys:
            return  # identical row already shown — no pile-up
        self._result_keys.add(key)
        self.results.append(r)
        info = r.get("title") or r.get("info") or ""
        if r.get("sigs"):
            info = ", ".join(s["label"] for s in r["sigs"]) + (" | " + info if info else "")
        n = len(self.results)
        if n <= 2000:
            iid = self.tree.insert("", 0, values=(
                time.strftime("%H:%M:%S"), r.get("verdict", ""), r.get("score", ""),
                r.get("status", ""), r.get("size", ""), r.get("endpoint", ""),
                r.get("path", ""), info[:300]))
            self._all_rows[iid] = r
            c = VERDICT_COLOR.get(r.get("verdict", ""))
            if c:
                self.tree.item(iid, tags=(r["verdict"],))
                self.tree.tag_configure(r["verdict"], foreground=c)
            # honor an active search / verdict filter for live rows
            if self._row_hidden_by_filter(r):
                try:
                    self.tree.detach(iid)
                except tk.TclError:
                    pass
        else:
            self._tree_capped = True
        if self._tree_capped:
            self.lbl_rcount.config(text=f"{n} results (table capped at 2000 — export CSV for full list)")
        else:
            self.lbl_rcount.config(text=f"{n} results")

    def _row_hidden_by_filter(self, r):
        q = self.var_search.get().strip().lower()
        vf = self.var_vfilter.get()
        if not q and vf == "ALL":
            return False
        info = r.get("title") or r.get("info") or ""
        if r.get("sigs"):
            info += " " + " ".join(s["label"] for s in r["sigs"])
        hay = " ".join(str(r.get(k, "")) for k in
                       ("verdict", "status", "endpoint", "path")) + " " + info
        if q and q not in hay.lower():
            return True
        if vf != "ALL" and r.get("verdict") != vf:
            return True
        return False

    def _sort_tree(self, col):
        idx = {"time": 0, "verdict": 1, "score": 2, "status": 3, "size": 4,
               "endpoint": 5, "path": 6, "info": 7}[col]
        items = [(self.tree.set(i, col), i) for i in self.tree.get_children("")]
        try:
            items.sort(key=lambda t: float(t[0]))
        except ValueError:
            items.sort(key=lambda t: t[0])
        for pos, (_, iid) in enumerate(items):
            self.tree.move(iid, "", pos)
        self._restripe()

    def _clear_results(self):
        self.results = []
        self._result_keys = set()
        self._all_rows = {}
        self._tree_capped = False
        for i in self.tree.get_children(""):
            self.tree.delete(i)
        self.lbl_rcount.config(text="0 results")

    def _export_csv(self):
        if not self.results:
            messagebox.showinfo(APP, "no results to export")
            return
        f = filedialog.asksaveasfilename(defaultextension=".csv",
                                         initialfile="tesss3ract_results.csv")
        if not f:
            return
        with open(f, "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(["verdict", "score", "status", "size", "endpoint",
                             "path", "category", "evidence", "signatures", "title"])
            for r in self.results:
                row = [r.get("verdict", ""), r.get("score", ""), r.get("status", ""),
                       r.get("size", ""), r.get("endpoint", ""), r.get("path", ""),
                       r.get("category", ""), r.get("evidence", ""),
                       "|".join(s["label"] for s in r.get("sigs", [])),
                       r.get("title") or ""]
                writer.writerow(row)
        self._setstatus(f"csv -> {f}")

    def _export_json(self):
        if not self.results:
            messagebox.showinfo(APP, "no results to export")
            return
        f = filedialog.asksaveasfilename(defaultextension=".json",
                                         initialfile="tesss3ract_results.json")
        if not f:
            return
        with open(f, "w", encoding="utf-8") as fh:
            json.dump({"tool": APP, "version": VER, "time": time.strftime("%c"),
                       "results": self.results}, fh, indent=2, default=str)
        self._setstatus(f"json -> {f}")

    def _set_busy(self, busy):
        self.busy = busy
        for b in self.action_btns:
            b.state(["disabled"] if busy else ["!disabled"])
        self.btn_pause.state(["!disabled"] if busy else ["disabled"])
        self.btn_stop.state(["!disabled"] if busy else ["disabled"])
        if busy:
            # fresh telemetry for this run
            for lbl in (self.stat_req, self.stat_rate, self.stat_found,
                        self.stat_filtered, self.stat_err):
                lbl.config(text="0")
            self.progress.config(mode="indeterminate", maximum=100)
            try:
                self.progress.start(16)
            except tk.TclError:
                pass
        else:
            self.btn_pause.config(text="❚❚ Pause")
            self.pause_ev.set()
            try:
                self.progress.stop()
            except tk.TclError:
                pass
            self.progress.config(mode="determinate", value=0)

    def _run(self, fn, status="working..."):
        self.stop_ev.clear()
        self.pause_ev.set()
        self._set_busy(True)
        self._setstatus(status)
        threading.Thread(target=self._worker, args=(fn,), daemon=True).start()

    def _worker(self, fn):
        try:
            fn()
        except Exception as e:
            self._out(f"[!] {type(e).__name__}: {e}", "bad")
        finally:
            self.proc = None
            self.q.put(("WORK_DONE", None))

    def _cont(self):
        while not self.pause_ev.is_set():
            if self.stop_ev.is_set():
                return False
            time.sleep(0.1)
        return not self.stop_ev.is_set()

    # -------------------------------------------------- pause / stop
    def _toggle_pause(self):
        if not self.busy:
            return
        if self.pause_ev.is_set():
            self.pause_ev.clear()
            self.btn_pause.config(text="Resume")
            self._setstatus("paused (in-process engine paused; ffuf pause requires SIGSTOP — not available on Windows)")
            if self.proc and getattr(signal, "SIGSTOP", None):
                try:
                    os.kill(self.proc.pid, signal.SIGSTOP)
                except OSError:
                    pass
        else:
            self.pause_ev.set()
            self.btn_pause.config(text="Pause")
            self._setstatus("resumed")
            if self.proc and getattr(signal, "SIGCONT", None):
                try:
                    os.kill(self.proc.pid, signal.SIGCONT)
                except OSError:
                    pass

    def _stop(self):
        self.stop_ev.set()
        self.pause_ev.set()
        self._setstatus("stop requested")
        if self.proc:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=5)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass

    def _on_close(self):
        self._save_config()
        if self.proc:
            try:
                self.proc.terminate()
            except Exception:
                pass
        self.root.destroy()

    def _target(self):
        s = self.var_ip.get().strip()
        if not s:
            raise ValueError("target required")
        host, port, scheme, base_path = normalize_target(s)
        endpoint = (f"{scheme}://" if scheme else "") + host + (f":{port}" if port else "")
        self._out(f"[*] target {endpoint}  base={base_path or '/'}", "h")
        return host, port, scheme, base_path

    def _scheme(self, tscheme):
        scheme = (tscheme or self.var_scheme.get().strip() or "https").lower()
        return scheme if scheme in ("http", "https") else "https"

    def _port_for(self, scheme, tport):
        return tport or (80 if scheme == "http" else 443)

    def _hosts(self):
        return [h.strip() for h in self.var_hosts.get().split(",") if h.strip()]

    def _spoof_headers(self):
        """Return the explicit three-header loopback lab profile when enabled."""
        if self.var_spoof.get():
            return dict(LOOPBACK_SPOOF_HEADERS)
        return {}

    def _fuzz_headers(self):
        headers = self._spoof_headers()
        raw = self.var_hdr.get().strip()
        if raw and ":" in raw:
            name, value = raw.split(":", 1)
            name, value = name.strip(), value.strip()
            if name and value and name.lower() != "host":
                headers[name] = value
        return headers

    def _scheme_for(self, port):
        if port in (80, 8080, 8000, 8888, 3000, 5000, 9000):
            return "http"
        return "https"

    @staticmethod
    def _parse_extensions(spec):
        out = []
        for ext in (spec or "").split(","):
            ext = ext.strip().lstrip(".")
            if not ext:
                continue
            if not re.fullmatch(r"[A-Za-z0-9]{1,12}", ext):
                raise ValueError(f"invalid extension: {ext!r}")
            ext = "." + ext.lower()
            if ext not in out:
                out.append(ext)
        return out

    def _threads(self, default=40, maximum=120):
        try:
            return max(1, min(maximum, int(self.var_th.get().strip() or default)))
        except ValueError:
            return default

    def _timeout(self, default=6.0):
        try:
            return max(1.0, min(60.0, float(self.var_to.get().strip() or default)))
        except ValueError:
            return default

    def _ports(self):
        try:
            return parse_ports(self.var_ports.get())
        except ValueError as e:
            messagebox.showwarning(APP, str(e))
            return None

    def _open_ports(self, ip, ports, timeout=3):
        with cf.ThreadPoolExecutor(max_workers=100) as ex:
            futs = {ex.submit(tcp_open, ip, p, timeout): p for p in ports}
            opened = []
            for fu in cf.as_completed(futs):
                if not self._cont():
                    break
                if fu.result():
                    opened.append(fu.result())
        return sorted(opened)

    def _ffuf_opts(self, mode):
        extra = []
        SPOOF_NAMES = {name.lower() for name in LOOPBACK_SPOOF_HEADERS}
        SPOOF_NAMES.update({"x-custom-ip-authorization", "x-remote-addr", "x-client-ip"})

        if mode == "path" and self.var_ext_enabled.get():
            exts = self._parse_extensions(self.var_ext.get())
            if exts:
                extra += ["-e", ",".join(ext.lstrip(".") for ext in exts)]
        if self.var_to.get().strip():
            extra += ["-timeout", str(int(round(self._timeout())))]
        if self.var_fc.get().strip():
            extra += ["-fc", self.var_fc.get().strip()]
        if self.var_fs.get().strip():
            extra += ["-fs", self.var_fs.get().strip()]
        if self.var_hdr.get().strip():
            hdr_raw = self.var_hdr.get().strip()
            hdr_name = hdr_raw.split(":", 1)[0].strip().lower()
            if self.var_spoof.get() and hdr_name in SPOOF_NAMES:
                pass  # skip — spoof headers are added separately below
            else:
                extra += ["-H", hdr_raw]
        if mode == "path" and self.var_rec.get():
            extra += ["-recursion", "-recursion-depth", "2"]
        th = str(self._threads())
        scheme = self.var_scheme.get().strip() or "https"
        mc = self.var_mc.get().strip() or "200-299,301,302,307,401,403,405,500"
        if not self._parse_codes(mc):
            mc = "200-299,301,302,307,401,403,405,500"
        return extra, th, scheme, mc

    def _autofilter(self):
        host, tport, tscheme, base_path = self._target()
        scheme = self._scheme(tscheme)
        port = self._port_for(scheme, tport)
        hdrs = self._spoof_headers()
        host_header = hostport_header(host, port, scheme)

        def go():
            statuses, sizes = [], []
            for _ in range(3):
                request_path = join_base(base_path, "__t3x_missing_" + rand_word(10) + ".txt")
                try:
                    st, hd, body = do_request(host, port, scheme, host_header,
                                              request_path, "GET", hdrs, 8)
                except Exception as e:
                    self._out(f"[-] baseline probe failed: {e} (filter not set)", "warn")
                    return
                statuses.append(st)
                sizes.append(len(body))
                time.sleep(0.08)
            spread = max(sizes) - min(sizes)
            if len(set(statuses)) == 1 and spread <= max(64, int(max(sizes) * 0.05)):
                fs = ",".join(str(size) for size in sorted(set(sizes)))
                self.q.put(("SETVAR", ("fs", fs)))
                self._out(f"[+] soft-404 baseline status={statuses[0]} sizes={sizes} -> -fs {fs}; status not filtered", "ok")
            else:
                self._out(f"[!] unstable baseline statuses={statuses} sizes={sizes}; no filter set", "warn")

        self._run(go, "building baseline...")

    # -------------------------------------------------- actions
    def _scan(self):
        host, tport, _, _ = self._target()
        ports = self._ports()
        if ports is None:
            return
        if tport and tport not in ports:
            ports.append(tport)

        def go():
            opened = self._open_ports(host, ports)
            if not self._cont():
                self._out("[-] stopped by user", "warn")
                return
            self._out(f"[+] open ({len(opened)}/{len(ports)}): {', '.join(map(str, opened)) or 'none'}", "ok")

        self._run(go, "scanning...")

    def _certs(self):
        host, tport, _, _ = self._target()
        ports = [tport] if tport else self._ports()
        if ports is None:
            return

        def go():
            opened = self._open_ports(host, ports) if not tport else [tport]
            if not opened:
                self._out("[-] no open ports on target", "warn")
                return
            self._out(f"[+] certs on {host} ({len(opened)} port(s))", "h")
            with cf.ThreadPoolExecutor(max_workers=30) as ex:
                futs = {ex.submit(cert_info, host, p, None, 8): p for p in opened}
                for fu in cf.as_completed(futs):
                    if not self._cont():
                        self._out("[-] stopped by user", "warn")
                        break
                    p = futs[fu]
                    info = fu.result()
                    if info:
                        cn, sans, issuer = info
                        self._out(f"  {p:5} CN={cn}", "ok")
                        for s in sans:
                            self._out(f"          SAN: {s}", "dim")
                        self._out(f"          issuer: {issuer}", "dim")
                    else:
                        self._out(f"  {p:5} no cert / not TLS", "warn")

        self._run(go, "reading certs...")

    def _probe(self):
        host, tport, tscheme, base_path = self._target()
        hosts = self._hosts() or [host]
        ports = [tport] if tport else self._ports()
        if ports is None:
            return
        hdrs = self._spoof_headers()

        def go():
            opened = self._open_ports(host, ports)
            if not opened:
                self._out("[-] no open ports — nothing to probe", "warn")
                return
            self._out(f"[+] probe {host} — {len(opened)} open port(s)", "h")
            nlive = 0
            for p in opened:
                if not self._cont():
                    self._out("[-] stopped by user", "warn")
                    break
                scheme = self._scheme(tscheme) if tscheme else self._scheme_for(p)
                target_header = hostport_header(host, p, scheme)
                bases = build_baselines(host, p, scheme, target_header, hdrs,
                                        base_path=base_path)
                if wildcard_check(host, p, scheme, host, hdrs, base_path):
                    self._out(f"  port {p}  WILDCARD vhost detected — similarity filter active", "warn")
                request_path = join_base(base_path)
                jobs = [(host, p, scheme, hostport_header(h, p, scheme),
                         request_path, 8, hdrs, h) for h in hosts]
                errs = 0
                with cf.ThreadPoolExecutor(max_workers=self._threads(30)) as ex:
                    for h, po, path, st, size, title, server, body in ex.map(probe_one, jobs):
                        if st == "ERR":
                            errs += 1
                            continue
                        body_text = body.decode("utf-8", "replace")
                        match, _, _ = baseline_match(st, body_text, path, bases, size)
                        live = not match if bases else st not in (404, 410)
                        if live:
                            nlive += 1
                        tag = "live" if live else ("ok" if st == 200 else "warn")
                        self._out(f"    [{st}]{'  LIVE' if live else ''} {size:>8}B {server:12} {h}  {title}", tag)
                if errs == len(hosts):
                    self._out("    [-] no response", "warn")
            self._out(f"[+] probe done — {nlive} non-baseline route(s)", "ok")

        self._run(go, "probing...")

    def _map(self):
        host, tport, tscheme, base_path = self._target()
        ports = self._ports()
        if ports is None:
            return
        if tport and tport not in ports:
            ports.append(tport)
        extra_hosts = self._hosts()
        hdrs = self._spoof_headers()

        def go():
            self._out("[+] phase 1 — port scan", "h")
            opened = self._open_ports(host, ports)
            if not self._cont():
                self._out("[-] stopped by user", "warn")
                return
            self._out(f"[+] open: {', '.join(map(str, opened)) or 'none'}", "ok")
            if not opened:
                return
            hostnames = set(extra_hosts)
            for p in opened:
                info = cert_info(host, p, None, 8)
                if info:
                    cn, sans, issuer = info
                    hostnames.add(cn)
                    hostnames.update(sans)
                    self._out(f"  {p:5} CN={cn} SANs={len(sans)}", "dim")
            hostnames = sorted(hostnames) or [host]
            self._out(f"[+] phase 2 — vhost probe ({len(hostnames)} hosts x {len(opened)} ports)", "h")
            nlive = 0
            for p in opened:
                if not self._cont():
                    self._out("[-] stopped by user", "warn")
                    break
                scheme = self._scheme(tscheme) if tscheme else self._scheme_for(p)
                target_header = hostport_header(host, p, scheme)
                bases = build_baselines(host, p, scheme, target_header, hdrs,
                                        base_path=base_path)
                if not bases:
                    continue
                request_path = join_base(base_path)
                jobs = [(host, p, scheme, hostport_header(h, p, scheme),
                         request_path, 8, hdrs, h) for h in hostnames]
                with cf.ThreadPoolExecutor(max_workers=self._threads(30)) as ex:
                    for h, po, path, st, size, title, server, body in ex.map(probe_one, jobs):
                        if st == "ERR":
                            continue
                        match, _, _ = baseline_match(
                            st, body.decode("utf-8", "replace"), path, bases, size)
                        if not match:
                            nlive += 1
                            tag = "live" if st == 200 else "warn"
                            self._out(f"  LIVE {po:5} [{st}] {size:>8}B {h}  {title}", tag)
            self._out(f"[+] live routes: {nlive}", "ok")

        self._run(go, "full map...")

    def _deep(self):
        if not BANK_OK:
            messagebox.showwarning(APP, "path bank failed to load — file is corrupted")
            return
        host, tport, tscheme, base_path = self._target()
        scheme = self._scheme(tscheme)
        port = self._port_for(scheme, tport)
        limit = {"QUICK 250": 250, "SMART 500": 500, "FULL 1000": 1000}.get(
            self.var_dmode.get(), 500)
        th = self._threads(20, 100)
        hdrs = self._spoof_headers()
        target_header = hostport_header(host, port, scheme)

        def go():
            ep = smart_url(scheme, host, port, base_path)
            self._out(f"[+] DEEP SCAN {ep} — {limit} paths, {th} workers, keep-alive pool", "h")
            self._out("[+] building 3 soft-404 baselines...", "dim")
            bases = build_baselines(host, port, scheme, target_header, hdrs,
                                    base_path=base_path)
            if not bases:
                self._out("[-] no baseline reachable — aborting deep scan", "bad")
                return
            self._out(f"[+] baseline status={bases[0]['status']} len={bases[0]['len']}B", "dim")
            if wildcard_check(host, port, scheme, host, hdrs, base_path):
                self._out("[!] wildcard catch-all detected — relying on similarity filter", "warn")
            paths = ALL_PATHS[:limit]
            found = filtered = errors = done = 0
            blocked, server_err = [], []
            t0 = time.time()
            with cf.ThreadPoolExecutor(max_workers=th) as ex:
                futs = {ex.submit(do_request, host, port, scheme, target_header,
                                  join_base(base_path, p), "GET", hdrs, 9,
                                  sni=host): p for p in paths}
                for fu in cf.as_completed(futs):
                    if not self._cont():
                        self._out("[-] stopped by user", "warn")
                        try:
                            ex.shutdown(wait=False, cancel_futures=True)
                        except TypeError:
                            ex.shutdown(wait=False)
                        break
                    p = futs[fu]
                    done += 1
                    try:
                        st, hd, body = fu.result()
                        request_path = join_base(base_path, p)
                        r, why = analyze_response(p, st, hd, body, bases,
                                                  request_path=request_path)
                        if r is None:
                            filtered += 1
                        else:
                            found += 1
                            r["endpoint"] = ep
                            r["path"] = request_path
                            self._result(r)
                            v = r["verdict"]
                            if v == "BLOCKED":
                                blocked.append(request_path)       # summarized once at end
                            elif st >= 500 and r["size"] < 256:
                                server_err.append("/" + p)    # tiny 5xx = noise
                            else:
                                tag = "bad" if v in ("CRITICAL", "HIGH") else \
                                      ("warn" if v == "MEDIUM" else "ok")
                                sig = ", ".join(s["label"] for s in r["sigs"])
                                self._out(f"  {v:<8} {request_path:<32} {st}  {hsize(r['size']):>7}"
                                          + (f"  [{sig}]" if sig else ""), tag)
                    except Exception:
                        errors += 1
                    if done % 25 == 0:
                        el = time.time() - t0
                        self._statusq(f"deep scan {done}/{len(paths)} · {done / max(el, .1):.0f} req/s · "
                                      f"found {found} · filtered {filtered} · errors {errors}")
            if blocked:
                self._out(f"[=] BLOCKED x{len(blocked)} — 401/403 behind auth (existence not confirmed): "
                          + ", ".join(blocked[:12]) + (", ..." if len(blocked) > 12 else ""), "dim")
            if server_err:
                self._out(f"[=] noise x{len(server_err)} — 5xx with tiny/empty body: "
                          + ", ".join(server_err[:12]) + (", ..." if len(server_err) > 12 else ""), "dim")
            self._out(f"[+] deep scan done — {done} tested, {found} findings "
                      f"({len(blocked)} blocked, {len(server_err)} noise), "
                      f"{filtered} soft-404 filtered, {errors} errors ({time.time() - t0:.1f}s)", "ok")

        self._run(go, "deep scanning...")

    def _bypass(self):
        host, tport, tscheme, base_path = self._target()
        scheme = self._scheme(tscheme)
        port = self._port_for(scheme, tport)
        bp = self.var_bpath.get().strip().strip("/")
        if not bp:
            messagebox.showwarning(APP, "set the 'Path (403)' field first")
            return
        hdrs = self._spoof_headers()
        target_header = hostport_header(host, port, scheme)
        protected_path = join_base(base_path, bp)

        def go():
            ep = smart_url(scheme, host, port, base_path)
            self._out(f"[+] 403 BYPASS {ep}/{bp} — {len(BYPASS_PATH)} path + "
                      f"{len(BYPASS_HEADERS)} header techniques", "h")
            try:
                st0, hd0, body0 = do_request(host, port, scheme, target_header,
                                             protected_path, "GET", hdrs, 8,
                                             sni=host)
            except Exception as e:
                self._out(f"[-] baseline request failed: {e}", "bad")
                return
            self._out(f"[+] baseline: HTTP {st0} {len(body0)}B", "dim")
            if st0 not in (401, 403):
                self._out(f"[!] path not blocked (HTTP {st0}) — bypass not needed", "warn")
                return
            base_norm = normalize_text(body0.decode("utf-8", "replace"), protected_path)
            hits = 0
            for name, fn in BYPASS_PATH:
                if not self._cont():
                    break
                path = fn(base_path, bp)
                try:
                    st, hd, body = do_request(host, port, scheme, target_header, path,
                                              "GET", hdrs, 8, sni=host)
                    candidate_norm = normalize_text(body.decode("utf-8", "replace"), path)
                    body_changed = candidate_norm != base_norm
                    if st not in (401, 403, 404) and st != st0 and body_changed:
                        hits += 1
                        self._out(f"  [RESPONSE CHANGE] {name:18} {path}  -> HTTP {st} {len(body)}B", "live")
                        self._result(dict(verdict="OPEN", score=60, status=st, size=len(body),
                                          endpoint=ep, path=path,
                                          info=f"403-bypass:{name}; body-diff verified",
                                          sigs=[], title=title_of(body)))
                except Exception:
                    pass
            for extra in BYPASS_HEADERS:
                if not self._cont():
                    break
                h = dict(hdrs)
                for k, v in extra.items():
                    h[k] = v if v is not None else protected_path
                try:
                    st, hd, body = do_request(host, port, scheme, target_header,
                                              protected_path, "GET", h, 8, sni=host)
                    candidate_norm = normalize_text(body.decode("utf-8", "replace"), protected_path)
                    body_changed = candidate_norm != base_norm
                    if st not in (401, 403, 404) and st != st0 and body_changed:
                        hits += 1
                        self._out(f"  [RESPONSE CHANGE] header {list(extra)[0]:18} -> HTTP {st} {len(body)}B", "live")
                        self._result(dict(verdict="OPEN", score=60, status=st, size=len(body),
                                          endpoint=ep, path=protected_path,
                                          info=f"403-bypass:{list(extra)[0]}; body-diff verified",
                                          sigs=[], title=title_of(body)))
                except Exception:
                    pass
            self._out(f"[+] 403 bypass done — {hits} technique(s) changed the response", "ok")

        self._run(go, "bypassing 403...")

    def _ffuf(self, mode):
        host, tport, tscheme, base_path = self._target()
        scheme = self._scheme(tscheme)
        port = self._port_for(scheme, tport)
        fhost = self._hosts()
        fhost = fhost[0] if fhost else host
        wl = self._selected_wordlists()
        if not wl:
            messagebox.showwarning(APP, "activate at least one wordlist (or add one)")
            return
        missing = [w for w in wl if not os.path.isfile(w)]
        if missing:
            messagebox.showwarning(APP, "wordlist not found:\n" + "\n".join(missing))
            return
        if self.var_inproc.get():
            if self.var_ext_enabled.get():
                try:
                    self._parse_extensions(self.var_ext.get())
                except ValueError as e:
                    messagebox.showwarning(APP, str(e))
                    return
            self._fuzz_inprocess(mode, host, port, scheme, fhost, wl, base_path)
            return
        try:
            extra, th, _, mc = self._ffuf_opts(mode)
        except ValueError as e:
            messagebox.showwarning(APP, str(e))
            return
        if self.var_spoof.get():
            # Authorized-lab-only profile; disabled when the checkbox is off.
            for name, value in self._spoof_headers().items():
                extra += ["-H", f"{name}: {value}"]

        outdir = os.path.join(os.path.expanduser("~"), "tesss3ract-x-Vhost", "results")
        os.makedirs(outdir, exist_ok=True)
        self._ffuf_run(mode, host, port, scheme, fhost, wl, extra, th, mc,
                       outdir, base_path)

    def _ffuf_word_from_url(self, url, mode, fhost, base_path):
        """Derive the user-facing fuzz word from ffuf's authoritative URL."""
        raw = urllib.parse.unquote(url or "")
        parsed = urllib.parse.urlsplit(raw)
        if mode == "path":
            url_path = parsed.path or raw
            base = (base_path or "").rstrip("/")
            if base and url_path.startswith(base + "/"):
                return url_path[len(base) + 1:]
            return url_path.lstrip("/") or url_path
        hostname = parsed.hostname or raw
        seed = (fhost or "").split(":", 1)[0]
        suffix = "." + seed if seed else ""
        if suffix and hostname.lower().endswith(suffix.lower()):
            return hostname[:-len(suffix)]
        return hostname

    def _ffuf_emit_live(self, mode, endpoint, fhost, base_path, status, size,
                        url, live_keys=None):
        """Render one ffuf match immediately and enqueue it for the Results tab."""
        try:
            status, size = int(status), int(size)
        except (TypeError, ValueError):
            return None
        word = self._ffuf_word_from_url(url, mode, fhost, base_path)
        if not word:
            return None
        key = (status, size, word)
        if live_keys is not None:
            if key in live_keys:
                return key
            live_keys.add(key)
        tag = "ok" if 200 <= status < 300 else ("warn" if 300 <= status < 400 else "bad")
        self._out(f"  [LIVE {status}] {size:>7}B  {word}", tag)
        self._result(dict(verdict="OPEN", score=40, status=status, size=size,
                          endpoint=endpoint,
                          path=word if mode == "path" else f"Host: {word}.{fhost}",
                          info=f"ffuf-{mode}", sigs=[], title=""))
        return key



    def _ffuf_run(self, mode, host, port, scheme, fhost, wl, extra, th, mc,
                  outdir, base_path):

        base_url = smart_url(scheme, host, port, base_path)
        ts = time.strftime("%Y%m%d-%H%M%S")
        sequential = bool(self.var_seq.get())
        safe_host = re.sub(r"[^A-Za-z0-9._-]+", "_", host)
        path_host = hostport_header(fhost, port, scheme)
        vhost_prefix = hostport_header(f"FUZZ.{fhost}", port, scheme)

        def go():
            # --- ffuf binary check ---
            try:
                subprocess.run(["ffuf", "-V"], capture_output=True, timeout=5)
            except FileNotFoundError:
                self._out("[!] ffuf not found on PATH — install it or use the in-process engine", "bad")
                return
            except Exception:
                pass  # ffuf exists but may have version issues — continue

            if mode == "vhost" and wildcard_check(host, port, scheme, fhost,
                                                   base_path=base_path):
                self._out("[!] WILDCARD vhost detected — ffuf results need -fs filter!", "warn")
            if self.var_spoof.get():
                names = ", ".join(self._spoof_headers())
                self._out("[i] authorized-lab spoof profile ON — sending "
                          f"{names}; uncheck it to send no headers", "dim")

            self._out(f"[+] ffuf {mode} {base_url}/  host={fhost}", "h")
            merged_path = None
            try:
                if sequential:
                    lists = [_wlist_arg(w) for w in wl]
                elif len(wl) == 1:
                    lists = [_wlist_arg(wl[0])]
                else:
                    merged_path = os.path.join(outdir, f"merged_{mode}_{safe_host}_{port}_{ts}.txt")
                    seen = set()
                    with open(merged_path, "w", encoding="utf-8") as out:
                        for wordlist in wl:
                            with open(wordlist, encoding="utf-8", errors="replace") as fh:
                                for line in fh:
                                    word = line.strip()
                                    if word and word not in seen:
                                        seen.add(word)
                                        out.write(word + "\n")
                    lists = [_wlist_arg(merged_path)]
                total_found = 0
                for li, warg in enumerate(lists):
                    if self.stop_ev.is_set():
                        break
                    jfile = os.path.join(outdir, f"{mode}_{safe_host}_{port}_{ts}_{li}.json")
                    cmd = ["ffuf", "-u", base_url + ("/FUZZ" if mode == "path" else "/"),
                           "-w", warg, "-mc", mc, "-t", th, "-k", "-o", jfile,
                           "-of", "json"]
                    if mode == "vhost":
                        # vhost brute: the Host header itself carries the FUZZ keyword
                        cmd += ["-H", f"Host: {vhost_prefix}"]
                        cmd += ["-sni", fhost]
                    elif fhost != host:
                        # target is an IP (or differs from the Hostnames field) — pin Host
                        cmd += ["-H", f"Host: {path_host}"]
                    # else: hostname target — ffuf already derives Host from the URL
                    cmd += extra
                    self._out("$ " + _cmd_quote(cmd), "dim")
                    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                            stderr=subprocess.STDOUT, text=True, bufsize=1)
                    self.proc = proc
                    found = 0
                    live_keys = set()
                    last_prog = [0.0]
                    for line in proc.stdout:

                        if self.stop_ev.is_set():
                            try:
                                proc.terminate()
                            except Exception:
                                pass
                            break
                        line = ANSI.sub("", line).rstrip()
                        # ffuf prints normal matches before the JSON file is closed.
                        # Parse those lines immediately so the console and Results
                        # tab update during the run instead of only at the end.
                        hit = re.search(
                            r"(?P<word>.*?)\s*\[Status:\s*(?P<status>\d+)\s*,\s*Size:\s*(?P<size>\d+)",
                            line,
                        )
                        if hit:
                            word = hit.group("word").strip().lstrip("| ")
                            if mode == "path":
                                live_url = base_url.rstrip("/") + "/" + word.lstrip("/")
                            else:
                                vhost = word if "." in word else f"{word}.{fhost}"
                                live_url = smart_url(scheme, vhost, port, base_path)
                            before = len(live_keys)
                            self._ffuf_emit_live(
                                mode, base_url, fhost, base_path,
                                hit.group("status"), hit.group("size"),
                                live_url, live_keys,
                            )
                            found = len(live_keys)
                            if len(live_keys) > before:
                                self._statusq(
                                    f"{mode} fuzz live match #{found}: {word} "
                                    f"[{hit.group('status')}]"
                                )
                            continue
                        if "Progress:" in line:

                            pm = re.search(r"\[?(\d+)/(\d+)\]?", line)
                            pr = re.search(r"(\d+)\s*req/", line)
                            pe = re.search(r"Errors:\s*(\d+)", line)
                            pos = pm.group(1) if pm else "?"
                            total = pm.group(2) if pm else "?"
                            rate = pr.group(1) if pr else "?"
                            errs = pe.group(1) if pe else "0"
                            if time.time() - last_prog[0] >= 0.3:
                                last_prog[0] = time.time()
                                self._statusq(
                                    f"fuzzing [{pos}/{total}] {rate} req/s "
                                    f"err={errs} live={found}  (Stop/Pause to control)"
                                )

                            continue
                    proc.wait()
                    if proc.returncode not in (0, None):
                        self._out(f"[!] ffuf exited with status {proc.returncode}", "warn")
                    if self.stop_ev.is_set():
                        self._out("[-] stopped by user", "warn")
                        return
                    found = self._dump_json_results(
                        jfile, mode, base_url, fhost, base_path, live_keys
                    )

                    total_found += found
                    self._out(f"[+] run {li + 1}/{len(lists)} done — {found} result(s), "
                              f"json: {jfile}", "ok")
                self._out(f"[+] fuzz done — {total_found} result(s) total", "ok")
            finally:
                if merged_path:
                    try:
                        os.unlink(merged_path)
                    except OSError:
                        pass

        self._run(go, "fuzzing...")

    @staticmethod
    def _parse_codes(spec):
        out = set()
        for part in (spec or "").split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part:
                a, _, b = part.partition("-")
                try:
                    a, b = int(a), int(b)
                    if a > b:
                        a, b = b, a
                    if a < 100 or b > 599:
                        continue
                    out.update(range(a, b + 1))
                except ValueError:
                    pass
            else:
                try:
                    code = int(part)
                    if 100 <= code <= 599:
                        out.add(code)
                except ValueError:
                    pass
        return out

    @staticmethod
    def _parse_sizes(spec):
        out = set()
        for part in (spec or "").split(","):
            part = part.strip()
            if part.isdigit():
                out.add(int(part))
        return out

    def _fuzz_inprocess(self, mode, host, port, scheme, fhost, wls, base_path):
        """In-process fuzzer: streaming wordlists (no GUI freeze), keep-alive
        engine, baseline filter, adaptive throttle, instant Stop."""
        mc = self._parse_codes(self.var_mc.get())
        if not mc:
            mc = set(range(200, 300)) | {301, 302, 307, 401, 403, 405, 500}
        fc = self._parse_codes(self.var_fc.get())
        fs = self._parse_sizes(self.var_fs.get())
        exts = (self._parse_extensions(self.var_ext.get())
                if self.var_ext_enabled.get() else [])
        base_hdrs = self._fuzz_headers()
        base_url = smart_url(scheme, host, port, base_path)
        to = self._timeout()
        nw = self._threads(40, 120)
        sequential = bool(self.var_seq.get())
        target_header = hostport_header(host, port, scheme)

        def go():
            feed = _WordFeed(wls, self.stop_ev.is_set)
            bases = build_baselines(host, port, scheme, target_header, base_hdrs,
                                    base_path=base_path)
            wc_bases = []
            if mode == "vhost":
                if wildcard_check(host, port, scheme, fhost, base_hdrs,
                                  base_path):
                    self._out("[!] wildcard vhost detected — similarity filter active", "warn")
                    wc_bases = build_wildcard_baselines(host, port, scheme, fhost,
                                                        base_hdrs, base_path=base_path)
            self._out(f"[+] {mode.upper()} FUZZ {base_url}/  from {len(wls)} list(s) "
                      f"— in-process engine (Stop works instantly)", "h")
            stats = {"done": 0, "found": 0, "dropped": 0, "errs": 0}
            t0 = time.time()
            stop = threading.Event()
            throttle = {"on": False, "level": 0.0}
            lock = threading.Lock()
            last = [0, 0]

            def accept(st, size, body_text, request_path):
                if st not in mc or st in fc or size in fs:
                    return False
                if mode == "path" and bases and \
                        baseline_match(st, body_text, request_path, bases, size)[0]:
                    return False
                if mode == "vhost" and wc_bases and \
                        baseline_match(st, body_text, request_path, wc_bases, size)[0]:
                    return False
                return True

            def work():
                while True:
                    if self.stop_ev.is_set():
                        stop.set()
                        return
                    while not self.pause_ev.is_set():
                        if self.stop_ev.is_set():
                            stop.set()
                            return
                        time.sleep(0.1)
                    if throttle["on"]:
                        time.sleep(throttle["level"])
                    with feed.lock:
                        wd = feed.next()
                    if wd is None:
                        return
                    if mode == "path":
                        variants = [(wd, join_base(base_path, wd))] + \
                                   [(wd + ext, join_base(base_path, wd + ext))
                                    for ext in exts if not wd.endswith(ext)]
                    else:
                        variants = [(wd, join_base(base_path))]
                    for label, path in variants:
                        if self.stop_ev.is_set():
                            stop.set()
                            return
                        request_host = hostport_header(fhost, port, scheme)
                        sni = host
                        if mode == "vhost":
                            request_host = hostport_header(f"{wd}.{fhost}", port, scheme)
                            sni = fhost
                        try:
                            st, hd, body = do_request(host, port, scheme,
                                                      request_host, path, "GET",
                                                      base_hdrs, to, sni=sni)
                            with lock:
                                stats["done"] += 1
                                if accept(st, len(body), body.decode("utf-8", "replace"), path):
                                    stats["found"] += 1
                                    if stats["found"] <= 250:
                                        tag = "ok" if 200 <= st < 300 else \
                                              ("warn" if 300 <= st < 400 else "bad")
                                        ttl = title_of(body)
                                        self._out(f"  [{st}] {len(body):>7}B  {label}"
                                                  + (f"  {ttl}" if ttl else ""), tag)
                                    elif stats["found"] == 251:
                                        self._out("  … further matches shown in "
                                                  "Results tab only", "dim")
                                    self._result(dict(verdict="OPEN", score=40, status=st,
                                                      size=len(body), endpoint=base_url,
                                                      path=label if mode == "path"
                                                      else f"Host: {label}.{fhost}",
                                                      info=f"fuzz-{mode}", sigs=[],
                                                      title=title_of(body)))
                                else:
                                    stats["dropped"] += 1
                                if stats["done"] % 25 == 0:
                                    el = time.time() - t0
                                    rate = stats["done"] / max(el, 0.1)
                                    if feed.done:
                                        expected = feed.loaded * (1 + len(exts)) if mode == "path" else feed.loaded
                                    elif feed.total is not None:
                                        expected = feed.total * (1 + len(exts)) if mode == "path" else feed.total
                                    else:
                                        expected = None
                                    if expected:
                                        eta = max(0, expected - stats["done"]) / max(rate, 0.1)
                                        prog = f"{stats['done']}/{expected} · ETA {eta:.0f}s"
                                    else:
                                        prog = f"{feed.loaded} words loaded (counting…)"
                                    self._statusq(f"{mode} fuzz {stats['done']} req · "
                                                  f"{rate:.0f} req/s · {prog} · "
                                                  f"found {stats['found']} · "
                                                  f"filtered {stats['dropped']}")
                        except Exception:
                            with lock:
                                stats["errs"] += 1
                                stats["done"] += 1

            threads = []
            for _ in range(nw):
                t = threading.Thread(target=work, daemon=True)
                t.start()
                threads.append(t)

            def monitor():
                while not stop.is_set():
                    time.sleep(1.0)
                    with lock:
                        d = stats["done"] - last[0]
                        e = stats["errs"] - last[1]
                        last[0] = stats["done"]
                        last[1] = stats["errs"]
                    rate = d
                    if rate >= 8 and e / max(d, 1) > 0.25:
                        throttle["on"] = True
                        throttle["level"] = min(throttle["level"] + 0.03, 0.25)
                    elif rate >= 20 and e / max(d, 1) < 0.05:
                        throttle["on"] = False
                        throttle["level"] = max(throttle["level"] - 0.03, 0.0)
            threading.Thread(target=monitor, daemon=True).start()
            while any(t.is_alive() for t in threads):
                time.sleep(0.2)
            stop.set()
            el = time.time() - t0
            self._out(f"[+] {mode} fuzz done — {stats['done']} requests in {el:.1f}s "
                      f"({stats['done'] / max(el, 0.1):.0f} req/s) — "
                      f"{feed.loaded} unique words, {stats['found']} found, "
                      f"{stats['dropped']} filtered, {stats['errs']} errors", "ok")

        self._run(go, f"fuzzing {mode}...")

    def _dump_json_results(self, jfile, mode="path", endpoint="", fhost="",
                           base_path="", live_keys=None):
        n = 0
        try:
            with open(jfile, encoding="utf-8") as fh:
                data = json.load(fh)
            for r in data.get("results", []):
                st = r.get("status")
                size = r.get("length")
                if st is None or size is None:
                    continue
                st = int(st)
                # The URL is authoritative across ffuf builds; use the same
                # normalizer as the live parser so final and live views agree.
                word = self._ffuf_word_from_url(
                    r.get("url", ""), mode, fhost, base_path
                )
                if not word:
                    word = os.path.basename(r.get("url", "").rstrip("/"))
                key = (st, int(size), word)
                if live_keys is None or key not in live_keys:
                    tag = "ok" if 200 <= st < 300 else ("warn" if 300 <= st < 400 else "bad")
                    self._out(f"  [{st}] {size:>7}B  {word}", tag)
                self._result(dict(verdict="OPEN", score=40, status=st,
                                  size=size, endpoint=endpoint,
                                  path=word if mode == "path" else f"Host: {word}.{fhost}",
                                  info=f"ffuf-{mode}", sigs=[], title=""))
                n += 1
        except (OSError, ValueError) as e:
            self._out(f"[!] unable to read ffuf results {jfile}: {e}", "warn")
        return n

    def _vhost(self):
        self._ffuf("vhost")

    def _path(self):
        self._ffuf("path")

    def _dns(self):
        host, tport, _, _ = self._target()
        hosts = self._hosts() or [host]

        def go():
            with cf.ThreadPoolExecutor(max_workers=20) as ex:
                futs = {ex.submit(resolve_host, h): h for h in hosts}
                for fu in cf.as_completed(futs):
                    if not self._cont():
                        self._out("[-] stopped by user", "warn")
                        break
                    h = futs[fu]
                    rows = fu.result()
                    if not rows:
                        self._out(f"{h} => NXDOMAIN", "warn")
                        continue
                    self._out(f"{h}:", "h")
                    for src, val in rows:
                        self._out(f"    {src:20} {val}", "ok" if val != "NXDOMAIN" else "warn")

        self._run(go, "resolving...")


def main():
    root = tk.Tk()
    MissionGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
