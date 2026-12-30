# Lead CSV radius filter

Validate coordinates, flag duplicate locations and select nearby business records.

## Input and scope

Use UTF-8 CSV with lat and lon in decimal degrees. Set lat, lon and radius-km to change the center and inclusive radius (defaults 0, 0 and 10 km). Haversine uses a 6371 km sphere. The log lists matching record numbers starting at 2. Outside records are skipped. Invalid rows and duplicate numeric points anywhere fail validation.

```csv
name,lat,lon
North,0,0.01
South,0,-1
```

## Workflow

Set path to one file in the checkout. The errors output counts findings. Exit code 0 means success, 1 means findings or unreadable input. Requires Bash and Python 3.10+ on the runner. No packages or network access required for validation.

```yaml
name: Validate
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: blureshot/lead-csv-radius-action@v1
        id: audit
        with:
          path: data/input.csv
          lat: "0"
          lon: "0"
          radius-km: "10"
```

## Local check

```sh
python3 check.py tests/sample.csv
python3 -m unittest discover -s tests -v
```

## Reference

[EasyMapLeads](https://easymapleads.com/) | [Usage guide](https://blureshot.github.io/lead-csv-radius-action/)

MIT license. See [LICENSE](LICENSE).
