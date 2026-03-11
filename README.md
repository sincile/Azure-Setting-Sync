# Scripts

## sync_env_to_local_json

Syncs variables from a `.env` file into the `Values` block of an Azure Functions `local.settings.json` file.

### Usage

```bash
uv run scripts/sync_env_to_local_json.py [OPTIONS]
```

### Options

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--env` | | `.env` | Path to the `.env` file to read from |
| `--local` | | `local.settings.json` | Path to the Azure local settings file |
| `--create-on-fail` | | `false` | Creates `local.settings.json` with default values if it does not exist |
| `--overwrite` | `-o` | `false` | Overwrites keys that already exist in `local.settings.json` |

### Behaviour

- By default, only keys **not already present** in `local.settings.json` are added.
- With `--overwrite` / `-o`, existing keys are updated with values from the `.env` file.
- If `local.settings.json` is not found and `--create-on-fail` is not set, the script aborts.
- If `local.settings.json` is not found and `--create-on-fail` is set, a default file is created with:
  ```json
  {
    "IsEncrypted": false,
    "Values": {
      "FUNCTIONS_WORKER_RUNTIME": "python",
      "AzureWebJobsStorage": "UseDevelopmentStorage:true"
    }
  }
  ```

### Examples

Sync `.env` into `local.settings.json`, skipping existing keys:
```bash
uv run scripts/sync_env_to_local_json.py
```

Sync and overwrite existing keys:
```bash
uv run scripts/sync_env_to_local_json.py -o
```

Use a different env file and settings file:
```bash
uv run scripts/sync_env_to_local_json.py --env .env.production --local local.settings.prod.json
```

Create the settings file if it doesn't exist, then sync:
```bash
uv run scripts/sync_env_to_local_json.py --create-on-fail
```
