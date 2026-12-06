# CHANGELOG

## Next

- chore:
  - add strict mypy config and fix type errors
- fix:
  - generate mail confs when only mail servers configured
  - isolate _values per instance in nginx conf generators
  - skip ssl block when ssl cert domain is empty
- refactor:
  - remove dead expression in GenerateOneConfAbc.label
  - fix misspelled module and symbol names (tempalte/HttpDeafult/prepair/UNKNOW)
  - raise explicit exceptions instead of bare raise
- build:
  - migrate fabfile.py to standalone deploy.py
  - use JSON form for Dockerfile CMD to clear JSONArgsRecommended warning
- ci:
  - bump GitHub Actions to node24-native majors
  - add push and PR CI with lint and type-check jobs
- depends:
  - add requirements.d/deploy.txt and drop fabric from dev.txt

## 4.3.0 - 20261120

- chore: change cron:update to every day
- depends: update dataclass-wizard to 1.0

## 4.2.0 - 20260222

- refactor: move dnsrobocert into cron task
- refactor: move logrotate into cron task
- refactor: use jinja2 template replace string.Template

## 4.1.0 - 20260221

- use cron task replace plush worker

## 4.0.2 - 20260217

- new version format
